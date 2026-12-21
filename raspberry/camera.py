#!/usr/bin/env python3
"""
Camera + Pickleball NCNN web viewer cho Raspberry Pi.
Chay: python3 camera.py
Xem: http://<IP_CUA_PI>:8000/

Cac endpoint (Flutter app dung cung may chay nay):
  /stream.mjpg  - multipart MJPEG, khung moi moi, tu dong dong neu camera treo
  /stats        - JSON so bong, FPS
  /auto         - GET trang thai tu dong; POST {"on": true} chuyen sang
                  dk2_5.py (chay tu dong), {"on": false} giu camera.py

Ngoai HTTP, service con day vi tri ngang cua qua bong sang ESP32 qua UART de
chay che do tu dong:
  BALL <offset>  - offset trong [-1.0, 1.0], am = bong lech trai, duong = lech phai
  BALL none      - khong thay bong
ESP32 bo qua cac dong nay tru khi che do tu dong duoc bat tu app.
"""

import json
import logging
import os
import socketserver
import time
from http import server
from threading import Condition, Event, Lock, Thread

import cv2
import numpy as np
from picamera2 import Picamera2

try:
    import ncnn
except ImportError as exc:
    raise ImportError("Can cai dat goi ncnn de chay model pickleball") from exc

from auto_mode import AutoModeController


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
CAM_SIZE = (640, 480)
# Camera tren robot duoc lap nguoc chieu, nen khung hinh bi lat 180 do. Xoay
# ngay sau khi chup de ca web lan app Flutter (dung chung /stream.mjpg) deu
# thay dung chieu, va box/so do ve sau do cung khong bi nguoc.
CAMERA_ROTATE_180 = True
HTTP_PORT = 8000
JPEG_QUALITY = 80
# Ball tracking overlays. The frame spans -90 deg (left edge) to +90 deg (right
# edge), so straight ahead is 0 deg. The two bars delimit the +/-5 deg centre
# band the auto driver aims at, and the ball centre is marked with its angle, so
# the alignment can be checked in the stream and in the Flutter app.
BALL_ALIGN_MIN_DEG = -5.0
BALL_ALIGN_MAX_DEG = 5.0
# Distance guide burned into the stream: one dashed line across the frame that
# arcs gently upwards, so the picture is split into a far zone (top) and a
# near zone (bottom). It sits a little below the middle of the frame.
DISTANCE_LINES = (0.58,)
# How far the middle of the line bends away from DISTANCE_LINES, as a fraction
# of the frame height. Positive sags downwards, negative arcs upwards; the two
# ends always stay at DISTANCE_LINES and 0 draws a straight line again.
DISTANCE_CURVE_RATIO = -0.05
# Duong net dut chia 2 vung mau xanh la (ca so 1/2.1 ve cung mau).
DISTANCE_LINE_COLOR = (0, 255, 0)
# Duong net dut thu hai nam o nua tren man hinh, chia vung 2 thanh 2.1 (gan,
# ngay tren duong chinh) va 2.2 (xa, phia tren duong nay). Mau xanh nuoc: vi
# cv2.imencode doc RGB888 nhu BGR, tuple (255, 170, 0) hien ra RGB (0, 170, 255).
DISTANCE_FAR_LINE = 0.29
DISTANCE_FAR_LINE_COLOR = (255, 170, 0)
# Ball box colours per half of the picture. Zone 1 is the near half (below the
# dashed line) and zone 2 the far half (above it): zone 1 uses a green box with
# yellow text, zone 2 a yellow box with red text.
#
# The frame comes out of picamera2 as RGB888 but cv2.imencode() reads it as BGR,
# so the red and blue channels are swapped on the way to the JPEG. Yellow is
# therefore (0, 255, 255) here and would only show up cyan as (255, 255, 0).
ZONE1_BOX_COLOR = (0, 255, 0)
ZONE1_TEXT_COLOR = (0, 255, 255)
ZONE2_BOX_COLOR = (0, 255, 255)
ZONE2_TEXT_COLOR = (0, 0, 255)
# ESP32 UART link. The Pi's GPIO14/15 UART usually shows up as /dev/serial0 once
# the serial port is enabled. Override with ROBOT_UART_PORT if wired differently.
UART_PORT = os.environ.get('ROBOT_UART_PORT', '/dev/serial0')
UART_BAUDRATE = 115200
# How long /stream.mjpg waits for a new camera frame before hanging up. Without
# this a client whose camera worker died blocks on the Condition forever and only
# ever sees a frozen picture; closing the response lets it reconnect instead.
STREAM_STALL_TIMEOUT_S = 8.0

PICKLEBALL_THRESHOLD = 0.5
PICKLEBALL_NMS_THRESHOLD = 0.45
PICKLEBALL_INPUT_SIZE = 640
NCNN_MODEL_DIR = os.path.join(BASE_DIR, 'pickleball_Yolo11n_ncnn_model')
NCNN_PARAM_PATH = os.path.join(NCNN_MODEL_DIR, 'model.ncnn.param')
NCNN_BIN_PATH = os.path.join(NCNN_MODEL_DIR, 'model.ncnn.bin')

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
)

PAGE = """\
<!doctype html>
<html lang="vi">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Pi Vision - Camera AI</title>
<style>
html, body { margin: 0; padding: 0; width: 100%; height: 100%; overflow: hidden; background: #000; }
.camera { display: block; width: 100vw; height: 100vh; object-fit: contain; background: #000; }
</style>
</head>
<body>
<img class="camera" src="stream.mjpg" width="640" height="480" alt="Camera AI stream">
</body>
</html>
"""


class EspBallLink:
    """Day vi tri ngang cua qua bong sang ESP32 qua UART.

    ESP32 chi dung cac dong nay khi che do tu dong duoc bat tu app; o che do
    thu cong no bo qua. Neu khong mo duoc cong UART (chua bat serial, hoac
    khong co pyserial) thi tat ca chi la canh bao - phan camera/LIDAR van chay.
    """

    def __init__(self, port=UART_PORT, baudrate=UART_BAUDRATE):
        self._serial = None
        try:
            import serial  # pyserial, co the chua duoc cai
            self._serial = serial.Serial(
                port, baudrate, timeout=0, write_timeout=1
            )
            logging.info('UART ESP32: %s @ %d (pyserial)', port, baudrate)
        except ImportError:
            try:
                self._serial = open(port, 'wb', buffering=0)
                logging.info('UART ESP32: %s (raw file)', port)
            except OSError as exc:
                logging.warning('Khong mo duoc UART %s: %s', port, exc)
        except OSError as exc:
            logging.warning('Khong mo duoc UART %s: %s', port, exc)

    def send_ball(self, offset):
        """offset: None khi khong co bong, nguoc lai la [-1.0, 1.0]."""
        if self._serial is None:
            return
        line = 'BALL none\n' if offset is None else f'BALL {offset:.3f}\n'
        try:
            self._serial.write(line.encode('ascii'))
        except Exception as exc:  # cong UART rut ra giua chung
            logging.warning('Loi gui UART: %s', exc)

    def close(self):
        if self._serial is None:
            return
        try:
            self._serial.close()
        except Exception:
            pass
        self._serial = None


class StreamingOutput:
    """Latest JPEG plus the numbers belonging to it.

    The picture only carries the pickleball count; FPS is not burned into the
    frame (the Flutter app does not show it either). /stats still serves the
    pickleball count and FPS as JSON for compatibility.
    """

    def __init__(self):
        self.frame = None
        self.pickleball_count = 0
        self.fps = 0.0
        self.sequence = 0
        self.updated_at = 0.0
        self.condition = Condition()


output = StreamingOutput()


def draw_detection(frame, box, text, box_color, text_color):
    """Draw one ball: box in box_color, label text in text_color."""
    frame_height, frame_width = frame.shape[:2]
    x1, y1, x2, y2 = box
    x1 = max(0, min(int(x1), frame_width - 1))
    y1 = max(0, min(int(y1), frame_height - 1))
    x2 = max(0, min(int(x2), frame_width - 1))
    y2 = max(0, min(int(y2), frame_height - 1))
    if x2 <= x1 or y2 <= y1:
        return
    cv2.rectangle(frame, (x1, y1), (x2, y2), box_color, 2)
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.55
    thickness = 2
    (text_width, text_height), baseline = cv2.getTextSize(
        text, font, font_scale, thickness
    )
    text_x = max(0, min(x1, frame_width - text_width - 8))
    text_y = max(text_height + 8, y1)
    cv2.rectangle(
        frame,
        (text_x, text_y - text_height - 6),
        (text_x + text_width + 8, text_y + baseline),
        box_color,
        -1,
    )
    # Text sits on the box colour, so each zone keeps its own contrast pair.
    cv2.putText(
        frame,
        text,
        (text_x + 4, text_y - 4),
        font,
        font_scale,
        text_color,
        thickness,
        cv2.LINE_AA,
    )


def distance_divider_y(x, frame_width, frame_height, ratio=DISTANCE_LINES[0]):
    """Y of the curved zone divider at column x.

    The line stays at frame_height * ratio at both edges and bends by
    DISTANCE_CURVE_RATIO * frame_height in the middle (negative = upwards), so
    zone 1 (near) is everything below the curve and zone 2 (far) everything
    above it.
    """
    base = frame_height * ratio
    if frame_width <= 1:
        return base
    t = max(0.0, min(float(x) / (frame_width - 1), 1.0))
    sag = frame_height * DISTANCE_CURVE_RATIO
    return base + sag * 4.0 * t * (1.0 - t)


def draw_distance_scale(frame):
    """Draw the dashed dividers that split the frame into zones.

    Each line is a gentle upward arc: the two edges sit at the same height and
    the middle rises by |DISTANCE_CURVE_RATIO| * frame height. The main line
    (DISTANCE_LINES) separates the far zone 2 (above) from the near zone 1
    (below). A second line in the upper half (DISTANCE_FAR_LINE) splits zone 2
    into 2.1 (just above the main line) and 2.2 (above the second line). The
    zone numbers are kept for the driving logic only and are not drawn on
    screen.
    """
    frame_height, frame_width = frame.shape[:2]
    # (ratio, colour)
    dividers = [
        (DISTANCE_LINES[0], DISTANCE_LINE_COLOR),
        (DISTANCE_FAR_LINE, DISTANCE_FAR_LINE_COLOR),
    ]
    for ratio, color in dividers:
        for x in range(0, frame_width, 28):
            x2 = min(x + 14, frame_width - 1)
            cv2.line(
                frame,
                (x, int(round(distance_divider_y(x, frame_width, frame_height, ratio)))),
                (x2, int(round(distance_divider_y(x2, frame_width, frame_height, ratio)))),
                color,
                1,
                cv2.LINE_AA,
            )


def ball_angle_deg(centre_x, frame_width):
    """Map a pixel column to the on-screen -90..+90 deg scale (0 = straight)."""
    if frame_width <= 0:
        return 0.0
    angle = (centre_x / frame_width - 0.5) * 180.0
    return max(-90.0, min(90.0, angle))


def ball_in_center_band(angle):
    return BALL_ALIGN_MIN_DEG <= angle <= BALL_ALIGN_MAX_DEG


def draw_alignment_guide(frame, target_angle=None):
    """Draw the two guide bars that delimit the +/-5 deg centre band."""
    frame_height, frame_width = frame.shape[:2]
    # The signed angle runs -90..+90 across the frame, so shift it back by 90 to
    # turn it into a 0..180 pixel position.
    x_min = int(round(frame_width * (BALL_ALIGN_MIN_DEG + 90.0) / 180.0))
    x_max = int(round(frame_width * (BALL_ALIGN_MAX_DEG + 90.0) / 180.0))
    x_min = max(0, min(x_min, frame_width - 1))
    x_max = max(0, min(x_max, frame_width - 1))
    aligned = target_angle is not None and ball_in_center_band(target_angle)
    color = (0, 255, 0) if aligned else (0, 0, 255)
    overlay = frame.copy()
    cv2.rectangle(overlay, (x_min, 0), (x_max, frame_height - 1), color, -1)
    cv2.addWeighted(overlay, 0.08, frame, 0.92, 0, frame)
    cv2.line(frame, (x_min, 0), (x_min, frame_height - 1), color, 1, cv2.LINE_AA)
    cv2.line(frame, (x_max, 0), (x_max, frame_height - 1), color, 1, cv2.LINE_AA)


def draw_ball_center(frame, centre_x, centre_y, angle):
    """Mark the ball centre and print its angle in degrees (-90..+90)."""
    frame_height, frame_width = frame.shape[:2]
    cx = max(0, min(int(round(centre_x)), frame_width - 1))
    cy = max(0, min(int(round(centre_y)), frame_height - 1))
    color = (0, 255, 0) if ball_in_center_band(angle) else (0, 0, 255)
    cv2.circle(frame, (cx, cy), 4, color, -1)
    cv2.line(frame, (cx - 12, cy), (cx + 12, cy), color, 1)
    cv2.line(frame, (cx, cy - 12), (cx, cy + 12), color, 1)
    text = f'{round(angle)}°'
    font = cv2.FONT_HERSHEY_SIMPLEX
    (text_width, _), _ = cv2.getTextSize(text, font, 0.45, 1)
    text_x = cx + 14
    if text_x + text_width >= frame_width:
        text_x = cx - 14 - text_width
    cv2.putText(
        frame,
        text,
        (max(0, text_x), max(14, cy - 10)),
        font,
        0.45,
        color,
        1,
        cv2.LINE_AA,
    )


def draw_stats(frame, pickleball_count, command_text=None):
    # Chi ve so luong bong (va lenh dang lam neu co) truc tiep tren hinh, khong
    # to nen. Khong ve FPS len khung hinh.
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, f'Bong: {pickleball_count}', (24, 38), font, 0.58, (94, 231, 247), 2, cv2.LINE_AA)
    if command_text:
        cv2.putText(frame, command_text, (24, 72), font, 0.52, (94, 231, 247), 2, cv2.LINE_AA)


class NCNNPickleballDetector:
    def __init__(self, param_path, bin_path):
        for path in (param_path, bin_path):
            if not os.path.isfile(path):
                raise FileNotFoundError(path)
        self.net = ncnn.Net()
        if self.net.load_param(param_path) != 0:
            raise RuntimeError(f'Khong tai duoc file NCNN: {param_path}')
        if self.net.load_model(bin_path) != 0:
            raise RuntimeError(f'Khong tai duoc file NCNN: {bin_path}')

    @staticmethod
    def _prepare_frame(frame):
        frame_height, frame_width = frame.shape[:2]
        scale = min(PICKLEBALL_INPUT_SIZE / frame_width, PICKLEBALL_INPUT_SIZE / frame_height)
        resized_width = max(1, int(round(frame_width * scale)))
        resized_height = max(1, int(round(frame_height * scale)))
        resized = cv2.resize(
            frame,
            (resized_width, resized_height),
            interpolation=cv2.INTER_LINEAR,
        )
        canvas = np.full(
            (PICKLEBALL_INPUT_SIZE, PICKLEBALL_INPUT_SIZE, 3),
            114,
            dtype=np.uint8,
        )
        pad_x = (PICKLEBALL_INPUT_SIZE - resized_width) // 2
        pad_y = (PICKLEBALL_INPUT_SIZE - resized_height) // 2
        canvas[pad_y:pad_y + resized_height, pad_x:pad_x + resized_width] = resized
        rgb = cv2.cvtColor(canvas, cv2.COLOR_BGR2RGB)
        chw = np.ascontiguousarray(rgb.transpose(2, 0, 1)).astype(np.float32) / 255.0
        return chw, scale, pad_x, pad_y

    def detect(self, frame):
        input_data, scale, pad_x, pad_y = self._prepare_frame(frame)
        try:
            with self.net.create_extractor() as extractor:
                extractor.input('in0', ncnn.Mat(input_data).clone())
                _, output_data = extractor.extract('out0')
            output_data = np.array(output_data, copy=True)
        except Exception as exc:
            raise RuntimeError('Khong chay duoc inference NCNN') from exc

        if output_data.ndim == 3 and output_data.shape[0] == 1:
            output_data = output_data[0]
        if output_data.ndim != 2:
            raise RuntimeError(f'Dinh dang output NCNN khong mong doi: {output_data.shape}')
        if output_data.shape[0] == 5:
            predictions = output_data.T
        elif output_data.shape[1] == 5:
            predictions = output_data
        else:
            raise RuntimeError(f'Output NCNN khong co 5 kenh: {output_data.shape}')

        frame_height, frame_width = frame.shape[:2]
        boxes = []
        scores = []
        for prediction in predictions:
            if len(prediction) < 5:
                continue
            score = float(prediction[4])
            if not np.isfinite(score) or score < PICKLEBALL_THRESHOLD:
                continue
            center_x, center_y, width, height = map(float, prediction[:4])
            if not np.isfinite([center_x, center_y, width, height]).all():
                continue
            x1 = (center_x - width / 2 - pad_x) / scale
            y1 = (center_y - height / 2 - pad_y) / scale
            x2 = (center_x + width / 2 - pad_x) / scale
            y2 = (center_y + height / 2 - pad_y) / scale
            x1 = max(0, min(int(round(x1)), frame_width - 1))
            y1 = max(0, min(int(round(y1)), frame_height - 1))
            x2 = max(0, min(int(round(x2)), frame_width - 1))
            y2 = max(0, min(int(round(y2)), frame_height - 1))
            if x2 <= x1 or y2 <= y1:
                continue
            boxes.append([x1, y1, x2 - x1, y2 - y1])
            scores.append(score)

        if not boxes:
            return []
        indices = cv2.dnn.NMSBoxes(
            boxes,
            scores,
            PICKLEBALL_THRESHOLD,
            PICKLEBALL_NMS_THRESHOLD,
        )
        indices = np.asarray(indices).reshape(-1)
        detections = []
        for index in indices:
            index = int(index)
            x, y, width, height = boxes[index]
            detections.append((x, y, x + width, y + height, scores[index]))
        return detections


def camera_worker(pickleball_detector, esp_link, stop_event):
    # Plain camera only: the IMX500 network used for person detection is no
    # longer loaded, so the sensor is opened as an ordinary camera (camera 0).
    picam2 = Picamera2()
    config = picam2.create_video_configuration(
        main={'size': CAM_SIZE, 'format': 'RGB888'},
        buffer_count=12,
    )
    picam2.start(config)
    logging.info('Camera san sang - Pickleball NCNN: ON')

    fps = 0.0
    frame_count = 0
    fps_start_time = time.time()

    while not stop_event.is_set():
        request = None
        try:
            request = picam2.capture_request()
            frame = request.make_array('main')
            frame_height, frame_width = frame.shape[:2]
            if CAMERA_ROTATE_180:
                frame = cv2.rotate(frame, cv2.ROTATE_180)
            draw_distance_scale(frame)
            pickleball_count = 0

            try:
                detections = pickleball_detector.detect(frame)
            except Exception as exc:
                logging.warning('Loi nhan dien pickleball NCNN: %s', exc)
                detections = []

            # Chon bong tu tin nhat de gui vi tri ngang sang ESP32 qua UART.
            best = None
            if detections:
                best = max(detections, key=lambda detection: detection[4])

            # Danh so bong tu gan den xa: camera chuc xuong nen y lon (duoi khung
            # hinh) la gan (so 1), con y nho (tren khung hinh) la xa.
            numbered = sorted(
                detections,
                key=lambda detection: (detection[1] + detection[3]) / 2.0,
                reverse=True,
            )

            # Chi qua bong so 1 (gan nhat) duoc danh dau tam, nen tren khung hinh
            # luon co dung mot tam. Hai vach doc lay goc cua chinh qua bong do:
            # -90 do = mep trai, 0 do = chinh dien, +90 do = mep phai.
            nearest_angle = None
            if numbered:
                nearest = numbered[0]
                nearest_angle = ball_angle_deg(
                    (nearest[0] + nearest[2]) / 2.0, frame_width
                )
            draw_alignment_guide(frame, nearest_angle)

            # Vach chia khung hinh thanh 2 vung: duoi duong cong la vung 1
            # (gan), tren duong cong la vung 2 (xa). Duong cong vong len o giua
            # nen vung cua moi qua bong duoc xet theo cot x cua tam bong.
            for rank, (x1, y1, x2, y2, confidence) in enumerate(numbered, start=1):
                pickleball_count += 1
                centre_x = (x1 + x2) / 2.0
                centre_y = (y1 + y2) / 2.0
                divider_y = distance_divider_y(centre_x, frame_width, frame_height)
                if centre_y >= divider_y:
                    box_color, text_color = ZONE1_BOX_COLOR, ZONE1_TEXT_COLOR
                else:
                    box_color, text_color = ZONE2_BOX_COLOR, ZONE2_TEXT_COLOR
                # Nhan gon: "1. (88,6%)" - dau phay thap phan kieu Viet Nam.
                score_text = f'{confidence * 100:.1f}'.replace('.', ',')
                draw_detection(
                    frame,
                    (x1, y1, x2, y2),
                    f'{rank}. ({score_text}%)',
                    box_color,
                    text_color,
                )
                if rank == 1:
                    draw_ball_center(
                        frame,
                        (x1 + x2) / 2.0,
                        centre_y,
                        nearest_angle,
                    )

            # Vi tri ngang cua qua bong so voi tam khung hinh, gui cho ESP32.
            # Am = lech trai, duong = lech phai; None = khong thay bong. Dung
            # lai bong tu tin nhat da chon o tren.
            ball_offset = None
            if best is not None:
                centre_x = (best[0] + best[2]) / 2
                half_width = CAM_SIZE[0] / 2
                ball_offset = (centre_x - half_width) / half_width
                ball_offset = max(-1.0, min(1.0, ball_offset))
            esp_link.send_ball(ball_offset)

            frame_count += 1
            elapsed = time.time() - fps_start_time
            if elapsed >= 1.0:
                fps = frame_count / elapsed
                frame_count = 0
                fps_start_time = time.time()

            draw_stats(frame, pickleball_count)

            ok, jpeg = cv2.imencode(
                '.jpg',
                frame,
                [int(cv2.IMWRITE_JPEG_QUALITY), JPEG_QUALITY],
            )
            if ok:
                with output.condition:
                    output.frame = jpeg.tobytes()
                    output.pickleball_count = pickleball_count
                    output.fps = fps
                    output.sequence += 1
                    output.updated_at = time.time()
                    output.condition.notify_all()
        except Exception as exc:
            if stop_event.is_set():
                break
            logging.warning('Loi xu ly camera: %s', exc)
            stop_event.wait(1.0)
        finally:
            if request is not None:
                request.release()

    try:
        picam2.stop()
    except Exception:
        pass
    try:
        picam2.close()
    except Exception:
        pass



class StreamingHandler(server.BaseHTTPRequestHandler):
    auto_mode = None
    http_server = None

    def do_GET(self):
        if self.path == '/':
            content = PAGE.encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'text/html; charset=utf-8')
            self.send_header('Content-Length', str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        elif self.path == '/stream.mjpg':
            self.send_response(200)
            self.send_header('Age', '0')
            self.send_header('Cache-Control', 'no-cache, private')
            self.send_header('Pragma', 'no-cache')
            self.send_header('Content-Type', 'multipart/x-mixed-replace; boundary=FRAME')
            self.end_headers()
            last_sequence = -1
            try:
                while True:
                    with output.condition:
                        # Wait for a *new* frame, not just a wake-up: repeating
                        # the previous JPEG would turn a dead camera into a
                        # silently frozen picture.
                        while output.sequence == last_sequence:
                            if not output.condition.wait(timeout=STREAM_STALL_TIMEOUT_S):
                                raise TimeoutError(
                                    'camera khong tao khung moi trong %.0fs'
                                    % STREAM_STALL_TIMEOUT_S
                                )
                        last_sequence = output.sequence
                        frame = output.frame
                    if frame is None:
                        continue
                    self.wfile.write(b'--FRAME\r\n')
                    self.send_header('Content-Type', 'image/jpeg')
                    self.send_header('Content-Length', str(len(frame)))
                    self.end_headers()
                    self.wfile.write(frame)
                    self.wfile.write(b'\r\n')
            except TimeoutError as exc:
                logging.warning('Dong stream camera: %s', exc)
            except Exception as exc:
                logging.warning('Client camera ngat: %s', exc)
        elif self.path == '/auto':
            self.auto_mode.handle_get(self)
        elif self.path == '/stats':
            # Cac so do doc tu khung moi nhat: so bong va FPS (FPS khong ve
            # tren anh). Khoa 'person' giu lai va luon bang 0: app Flutter doi
            # du khoa nay moi doc duoc /stats.
            with output.condition:
                data = json.dumps(
                    {
                        'person': 0,
                        'pickleball': output.pickleball_count,
                        'fps': round(output.fps, 1),
                        'sequence': output.sequence,
                        'frameAge': (
                            round(time.time() - output.updated_at, 2)
                            if output.updated_at
                            else None
                        ),
                    }
                ).encode('utf-8')
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Cache-Control', 'no-store')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)
        else:
            self.send_error(404)
            self.end_headers()

    def do_POST(self):
        if self.path == '/auto':
            self.auto_mode.handle_post(self, self.http_server)
        else:
            self.send_error(404)
            self.end_headers()


class StreamingServer(socketserver.ThreadingMixIn, server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


if __name__ == '__main__':
    logging.info('Dang tai model pickleball NCNN tu %s', NCNN_BIN_PATH)
    pickleball_detector = NCNNPickleballDetector(NCNN_PARAM_PATH, NCNN_BIN_PATH)
    logging.info('Da tai xong model pickleball NCNN')

    esp_link = EspBallLink()
    stop_event = Event()
    mode = AutoModeController(
        current_auto=False, port=HTTP_PORT, base_dir=BASE_DIR
    )
    srv = StreamingServer(('', HTTP_PORT), StreamingHandler)
    StreamingHandler.auto_mode = mode
    StreamingHandler.http_server = srv

    camera_thread = Thread(
        target=camera_worker,
        args=(pickleball_detector, esp_link, stop_event),
        daemon=True,
    )
    camera_thread.start()

    try:
        print(f'Server dang chay -> http://<IP_CUA_PI>:{HTTP_PORT}')
        srv.serve_forever(poll_interval=0.1)
    except KeyboardInterrupt:
        print('Dang dung server...')
    finally:
        srv.server_close()
        stop_event.set()
        camera_thread.join(timeout=5.0)
        esp_link.close()
        target_auto = mode.take_request()
        if target_auto is not None:
            ok, error = mode.launch_and_wait(target_auto)
            mode.finish_handoff(ok, target_auto, error)
            if not ok:
                logging.warning(
                    'Khong chuyen duoc che do tu dong (auto=%s): %s',
                    target_auto,
                    error,
                )
                # Best effort: bring the previous script back so the app still
                # has a camera server even when the new script failed to start.
                fallback_ok, fallback_error = mode.launch_and_wait(
                    not target_auto
                )
                if not fallback_ok:
                    logging.warning(
                        'Khong khoi phuc duoc script cu: %s', fallback_error
                    )
            mode.wait_for_response()
