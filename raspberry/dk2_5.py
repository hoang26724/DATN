#!/usr/bin/env python3
"""
Mo ta chi tiet logic dieu khien robot bat bong pickleball (dk2_5.py).

+ Dieu khien qua WiFi (cung cong 8000 voi camera.py):
- GET /auto tra {"auto": true}; POST /auto {"on": false} dung script, gui
  "S"/"G0" roi chuyen lai camera.py. Khi camera.py nhan {"on": true} thi no
  chuyen sang script nay. App Flutter bam nut Tu dong de bat/tat theo cach do.

+ Quy uoc vung / canh giua:
- Chi qua bong so 1 (qua gan nhat, tam y lon nhat trong khung hinh) quyet dinh
  dieu khien; cac qua bong khac chi de danh so va hien thi.
- Khung hinh duoc xoay 180 do ngay sau khi chup (camera lap nguoc chieu).
- Vung 1 (khung bong mau xanh): nua duoi man hinh, duoi duong chia chinh.
- Vung 2 (khung bong mau vang): nua tren man hinh, tren duong chia chinh, gom:
    + Vung 2.1: gan vung 1 (giua duong xanh la va duong xanh nuoc).
    + Vung 2.2: xa nhat (tren duong xanh nuoc).
- 2 vach doc song song cach tam +/-5 do: tam trong 2 vach = da canh giua;
  tam ngoai 2 vach = lech tam. Goc -90 do = mep trai, 0 do = chinh dien,
  +90 do = mep phai.

+ Dieu kien 1: (khung bong mau xanh - vung 1)
- Lenh 1: Khi tam bong nam ngoai 2 duong thang song song (+/-5 do):
    + Xac dinh huong quay: tam lech trai (goc < 0) -> quay tai cho trai ("L");
      tam lech phai (goc > 0) -> quay tai cho phai ("R").
    + Vong lap quay tim bong: (50% trong 4 s -> 60% trong 4 s -> 70% trong
      4 s -> lap lai tu 50%), chu ky 12 s. Moi khung hinh gui lai "L"/"R" de
      firmware khong dung xe vi watchdog 600 ms.
    + Khi tam vao trong +/-5 do hoac mat bong: dung quay ("S"), ket thuc vong
      lap; lan quay sau bat dau lai tu 50% trong 4 s.
- Lenh 2: Khi tam bong nam trong 2 duong thang song song (+/-5 do):
    + Dung xe 1,0 s (delay) cho bong on dinh; trong thoi gian delay khong hien
      dong lenh nao tren khung hinh.
    + Tien toi ("F") voi toc do 50% trong 2 s, gui lai "F" moi khung hinh.
    + Het 2 s tien: chuyen ngay sang lui ("B") voi toc do 50% trong 2 s, khong
      dung xe giua chung, gui lai "B" moi khung hinh.
    + Het 2 s lui: dung xe ("S"). Khong lap lai Lenh 2 khi bong van con trong
      tam; chi lap lai sau khi bong ra khoi tam (ngoai +/-5 do hoac mat bong)
      roi vao lai trong 2 duong thang song song.

+ Dieu kien 2: (khung bong mau vang - vung 2.1 / 2.2)
- Lenh 1: Khi tam bong nam ngoai 2 duong thang song song (+/-5 do):
    + Tam lech trai -> quay trai ("L"); tam lech phai -> quay phai ("R").
    + Vong lap quay tim bong: (50% trong 4 s -> 60% trong 4 s -> 70% trong
      4 s -> lap lai tu 50%), chu ky 12 s, ap dung cho ca vung 2.1, vung 2.2
      va ca khi quay o Dieu kien 1.
    + Khi tam vao trong +/-5 do hoac mat bong: dung quay ("S"), ket thuc vong
      lap; lan quay sau bat dau lai tu 50% trong 4 s.
- Lenh 2: Khi tam bong nam trong 2 duong thang song song (+/-5 do):
    + Dung xe 0,5 s (delay) cho bong on dinh; trong thoi gian delay khong hien
      dong lenh nao tren khung hinh.
    + Vung 2.2: tien toi ("F") voi toc do 70%, giu lien tuc cho toi khi bong
      sang vung 2.1, sang vung 1, lech tam hoac mat bong (khong co vong lap
      doi toc do o vung 2.2).
    + Vung 2.1: bat dau tien toi ("F") voi toc do 40%.
    + Vong lap tien o vung 2.1: (40% trong 4 s -> 50% trong 1,5 s -> tra ngay
      ve 40% va lap lai tu dau), lap lien tuc khi bong con o vung 2.1; thoi
      gian 4 s chi tinh khi dang tien 40% lien tuc o vung 2.1.
    + Chuyen vung 2.2 <-> 2.1: chi doi toc do (70% <-> 40%/50%), khong dung
      xe, khong canh giua lai tam bong; sang 2.2 thi xoa moc thoi gian 2.1.
    + Khi bong sang khung xanh (vung 1): dung lenh tien ngay ("S") va thoat
      khoi Dieu kien 2; khung hinh sau chuyen sang Dieu kien 1 (delay 1,0 s
      -> tien 2 s 50% -> lui 2 s 50%).
    + Khi dang tien ma tam bong lech ra ngoai +/-5 do hoac mat bong: dung lenh
      tien ("S"), xoa moc thoi gian 2.1, sau do thuc hien Lenh 1 (quay tim
      bong) hoac cho bong.

+ Thu tu xu ly / quy tac thuc thi chung:
- Moi khung hinh: nhan dien -> danh so bong -> xu ly hut -> cap nhat trang
  thai lai xe -> ve overlay -> ma hoa JPEG -> cap nhat /stream.mjpg, /stats.
- Trong 2 s tien va 2 s lui cua Dieu kien 1: gui lenh "F"/"B" lien tuc moi
  khung hinh va khong thay doi theo vi tri bong; het thoi gian moi chuyen nhip.
- Khi dang ranh (khong o trong nhip tien/lui) va chua co bong: khong quay,
  khong tien.
- Hien co bong (bat ky vung nao): bat hut ("G1") va gui lai lenh bat hut moi
  0,2 s; mat bong van giu hut them 2,0 s (de hut not qua bong vua ra khoi
  khung hinh) roi moi tat ("G0").
- Khong bat relay GPIO 32 trong qua trinh chay (khong gui "Y1"/"Y0").
- Lenh lai gui qua USB serial /dev/ttyUSB0 115200 8N1 (raw termios): "F"
  tien, "B" lui, "L" trai, "R" phai, "S" dung, "r<0-100>" dat toc do lai,
  "G1"/"G0" bat/tat hut. Loi mo/ghi serial chi canh bao, camera van chay.
- Overlay tren khung hinh (chu va mui ten mau vang (94,231,247), khong to nen):
    + Hien "Bong: <so luong>" o goc tren; khong hien FPS tren hinh (FPS va so
      luong bong van duoc tra trong /stats cho web va app Flutter).
    + Hien 2 dong: lenh dang lam (co dem nguoc) va lenh ke tiep; neu khong co
      lenh ke tiep thi dong 2 la "...".
    + Mui ten giua 2 dong: 2 chieu khi dang o vong lap (quay 50%/60%/70%,
      tien 40%/50%), 1 chieu huong xuong khi khong lap.
    + Trong luc delay (0,5 s o vung 2 hoac 1,0 s o vung 1): khong hien dong
      lenh va mui ten nao.
    + Vi du: "Tim bong (50%): 3,0s" <-> "Tim bong (60%): 4s";
      "Tim bong (70%): 4s" <-> "Tim bong (50%): 4s";
      "Tien toi(40%): 2,1s" <-> "Tien toi(50%): 1,5s"; "Tien toi(70%)" -> "...";
      "Tien: 1,4s" -> "Lui: 2s"; "Lui: 1,4s" -> "...".
"""

import json
import logging
import os
import socketserver
import termios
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
# ESP32 USB link: a USB-C cable to the board shows up as /dev/ttyUSB0 (CP2102).
# Override with ROBOT_SERIAL_PORT if the board enumerates somewhere else.
SERIAL_PORT = os.environ.get('ROBOT_SERIAL_PORT', '/dev/ttyUSB0')
SERIAL_BAUDRATE = 115200
SERIAL_RETRY_S = 2.0
# Dieu kien 1: bong so 1 co khung xanh (vung 1) va tam nam trong +/-5 do ->
# tien len 2 s, roi lui 2 s, ca hai o 50%. Firmware dung xe sau 600 ms khong
# nhan byte, nen lenh "F"/"B" duoc gui lai moi khung hinh (~10 lan/giay) trong
# suot nhip tuong ung.
DRIVE_FORWARD_S = 2.0
DRIVE_BACKWARD_S = 2.0
# Bong vua vao vung 1 (khung xanh): dung yen 1,0 s (delay) cho bong on dinh
# trong khung hinh roi moi chay nhip tien/lui.
CENTER_SETTLE_S = 1.0
# Bong khung vang (vung 2) vua vao giua sau khi tim/quay: dung yen 0,5 s
# (delay) cho bong on dinh roi moi tien len bat bong.
APPROACH_SETTLE_S = 0.5
# Hut: firmware cung bo chan quay sau 600 ms khong nhan byte, nen "G1" duoc
# gui lai moi 0.2 s trong luc con thay bong. Mat bong thi van giu hut them 2 s
# (de hut not qua bong vua lot ra khoi khung hinh) roi moi gui "G0".
SUCTION_KEEPALIVE_S = 0.2
SUCTION_HOLD_S = 2.0
DRIVE_SPEED = 50
# Vung 2.2 (nua tren, phia tren duong xanh nuoc): tien 70% bat bong.
ZONE22_DRIVE_SPEED = 70
# Vung 2.1 (giua duong xanh nuoc va duong xanh la): tien cham lai con 40%.
ZONE21_DRIVE_SPEED = 40
# Vung 2.1: cu tien lien tuc o 40% duoc 4 s ma bong van chua sang khung xanh
# (vung 1) thi tang len 50% trong 1,5 s roi tra ngay ve 40%; lap lai chu ky
# 40% 4 s -> 50% 1,5 s -> 40% 4 s ...
ZONE21_BOOST_AFTER_S = 4.0
ZONE21_BOOST_SPEED = 50
ZONE21_BOOST_S = 1.5
# Nua duoi man hinh (vung 1, khung xanh): nhip tien hut bong o 50%.
NEAR_DRIVE_SPEED = 50
# Quay canh giua: bat dau o 50% trong 4 s, sau do 60% trong 4 s, roi 70%
# trong 4 s, roi lap lai tu dau (chu ky 12 s). Khi vao tam hoac mat bong thi
# dung quay, lan sau quay lai bat dau tu 50%.
TURN_SPEED_STEPS = (
    (0.0, 50),
    (4.0, 60),
    (8.0, 70),
)
TURN_SPEED_CYCLE_S = 12.0
DRIVE_IDLE = 0
DRIVE_FORWARD = 1
DRIVE_BACKWARD = 2
DRIVE_APPROACH = 3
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


class EspDriveLink:
    """Gui lenh lai xe sang ESP32 qua cap USB-C (CP2102, /dev/ttyUSB0).

    Chi ghi, khong doc. Neu chua mo duoc cong (chua cam cap, hoac dang bi
    serial monitor chiem) thi chi canh bao; phan camera va nhan dien bong van
    chay binh thuong.
    """

    def __init__(self, port=SERIAL_PORT, baudrate=SERIAL_BAUDRATE):
        self.port = port
        self.baudrate = baudrate
        self._fd = None
        self._closed = False
        self._next_open_at = 0.0

    def _ensure_open(self):
        if self._fd is not None:
            return True
        if self._closed:
            return False
        now = time.monotonic()
        if now < self._next_open_at:
            return False
        self._next_open_at = now + SERIAL_RETRY_S
        try:
            fd = os.open(self.port, os.O_RDWR | os.O_NOCTTY | os.O_NONBLOCK)
        except OSError as exc:
            logging.warning('Khong mo duoc USB serial %s: %s', self.port, exc)
            return False

        # Open the tty directly with termios instead of pyserial: pyserial
        # asserts DTR/RTS on open, which toggles the ESP32 auto-reset circuit
        # and reboots the board.
        try:
            attrs = termios.tcgetattr(fd)
            attrs[0] = 0  # iflag: no CR/NL translation
            attrs[1] = 0  # oflag: raw output
            attrs[2] = termios.CS8 | termios.CREAD | termios.CLOCAL
            attrs[3] = 0  # lflag: no echo, no canonical mode
            speed = getattr(termios, f'B{self.baudrate}')
            attrs[4] = speed
            attrs[5] = speed
            attrs[6][termios.VMIN] = 0
            attrs[6][termios.VTIME] = 0
            attrs[2] &= ~termios.HUPCL  # do not drop DTR on close
            termios.tcsetattr(fd, termios.TCSANOW, attrs)
        except Exception as exc:
            logging.warning('Khong cau hinh duoc USB serial %s: %s', self.port, exc)
            os.close(fd)
            return False

        self._fd = fd
        logging.info('USB ESP32: %s @ %d (raw termios)', self.port, self.baudrate)
        return True

    def _drain(self):
        # The ESP32 logs over the same port. Discard those bytes so the Pi's tty
        # buffer cannot fill up; nothing here needs the log text.
        if self._fd is None:
            return
        try:
            while os.read(self._fd, 4096):
                pass
        except BlockingIOError:
            pass
        except OSError as exc:
            logging.warning('Loi doc USB serial: %s', exc)
            self._drop()

    def _write(self, line):
        if not self._ensure_open():
            return
        self._drain()
        try:
            os.write(self._fd, line.encode('ascii'))
        except Exception as exc:
            logging.warning('Loi ghi USB serial: %s', exc)
            self._drop()

    def set_drive_speed(self, percent=DRIVE_SPEED):
        percent = max(0, min(100, int(percent)))
        self._write(f'r{percent}\n')

    def forward(self):
        self._write('F\n')

    def backward(self):
        self._write('B\n')

    def left(self):
        self._write('L\n')

    def right(self):
        self._write('R\n')

    def stop(self):
        self._write('S\n')

    def suction_on(self):
        self._write('G1\n')

    def suction_off(self):
        self._write('G0\n')

    def _drop(self):
        # Mat ket noi tam thoi (rut cap, loi doc/ghi): dong fd de lan sau mo lai.
        if self._fd is None:
            return
        try:
            os.close(self._fd)
        except Exception:
            pass
        self._fd = None

    def close(self):
        # Dung han: sau khi close() thi khong mo lai cong nua, de luong camera
        # dang chay khong bat lai cong trong luc chuong trinh dang tat.
        self._closed = True
        self._drop()


class StreamingOutput:
    """Latest JPEG plus the numbers belonging to it.

    The picture has the ball count and the command preview (current and next
    command) burned in, but not FPS. /stats serves the pickleball count and FPS
    as JSON, which is where both the web page (legend under the frame) and the
    Flutter app read them from.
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


def dk1_trigger(in_near_zone, track_angle):
    """Dieu kien 1: bong so 1 co khung xanh (vung 1) va tam trong 2 vach doc."""
    if not in_near_zone or track_angle is None:
        return False
    return ball_in_center_band(track_angle)


def dk2_turn(has_track, track_angle):
    """Huong can quay cho ca 2 vung: 'L'/'R' khi tam lech ngoai 2 vach doc.

    Dieu kien 2 xet ca bong khung vang (vung 2) lan khung xanh (vung 1): xe
    quay tai cho de dua tam bong vao giua truoc khi tien len.
    """
    if not has_track or track_angle is None:
        return None
    if ball_in_center_band(track_angle):
        return None
    # Neu tren xe thuc te chieu quay bi nguoc, doi 'L' <-> 'R' tai day.
    return 'L' if track_angle < 0 else 'R'


def dk2_approach_speed(in_zone22):
    """Toc do tien khi bong so 1 da vao giua: 70% o vung 2.2, 40% o vung 2.1."""
    return ZONE22_DRIVE_SPEED if in_zone22 else ZONE21_DRIVE_SPEED


def turn_speed_step(elapsed):
    """Buoc toc do quay theo thoi gian quay lien tuc (vong lap 12 s)."""
    cycle_pos = max(0.0, elapsed) % TURN_SPEED_CYCLE_S
    step = 0
    for index, (start_s, _speed) in enumerate(TURN_SPEED_STEPS):
        if cycle_pos >= start_s:
            step = index
    return step


def dk1_seconds_text(seconds):
    """So giay kieu Viet Nam: 1.4 -> "1,4"."""
    return ('%.1f' % max(0.0, seconds)).replace('.', ',')


def dk1_command_text(
    now_mono,
    drive_phase,
    drive_until,
    settle_until,
    turning,
    turn_started_at,
    turn_step,
    approach_speed=None,
    approach_settle_until=None,
    approach_remaining=None,
):
    """Tra ve dong lenh dang lam (kem thoi gian) de ve len hinh."""
    if drive_phase == DRIVE_FORWARD:
        return f'Tien: {dk1_seconds_text(drive_until - now_mono)}s'
    if drive_phase == DRIVE_BACKWARD:
        return f'Lui: {dk1_seconds_text(drive_until - now_mono)}s'
    if drive_phase == DRIVE_APPROACH:
        if approach_speed is None:
            label = 'Tien toi'
        else:
            label = f'Tien toi({int(approach_speed)}%)'
        if approach_remaining is None:
            return label
        return f'{label}: {dk1_seconds_text(approach_remaining)}s'
    if approach_settle_until is not None:
        return f'Delay: {dk1_seconds_text(approach_settle_until - now_mono)}s'
    if settle_until is not None:
        return f'Delay: {dk1_seconds_text(settle_until - now_mono)}s'
    if turning is not None and turn_started_at is not None:
        elapsed = max(0.0, now_mono - turn_started_at)
        step = turn_speed_step(elapsed)
        speed = TURN_SPEED_STEPS[step][1]
        cycle_pos = elapsed % TURN_SPEED_CYCLE_S
        if step + 1 < len(TURN_SPEED_STEPS):
            next_at = TURN_SPEED_STEPS[step + 1][0]
        else:
            next_at = TURN_SPEED_CYCLE_S
        remaining = next_at - cycle_pos
        if remaining < 0:
            remaining += TURN_SPEED_CYCLE_S
        return f'Tim bong ({speed}%): {dk1_seconds_text(remaining)}s'
    return 'Dang tim bong'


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


def phase_duration_text(seconds):
    """Thoi luong day du cua mot nhip: 5.0 -> "5s", 0.5 -> "0,5s"."""
    seconds = max(0.0, seconds)
    if abs(seconds - round(seconds)) < 1e-6:
        return f'{int(round(seconds))}s'
    return f'{dk1_seconds_text(seconds)}s'


def build_command_preview(
    now_mono,
    drive_phase,
    drive_until,
    settle_until,
    turning,
    turn_started_at,
    turn_step,
    approach_speed=None,
    approach_settle_until=None,
    approach_remaining=None,
):
    """Tra ve (2 dong lenh, 1 kieu mui ten) de ve len khung hinh.

    Dong 0 la lenh dang lam (kem dem nguoc), dong 1 la lenh ke tiep (hoac
    nhip con lai cua vong lap). Mui ten la "both" neu dang o vong lap, nguoc
    lai la "down". Khong co lenh ke tiep thi dong 1 la "...". Trong luc delay
    (cho bong on dinh) tra ve (None, None) de khong ve lenh nao.
    """
    if approach_settle_until is not None or settle_until is not None:
        return None, None
    current = dk1_command_text(
        now_mono,
        drive_phase,
        drive_until,
        settle_until,
        turning,
        turn_started_at,
        turn_step,
        approach_speed,
        approach_settle_until,
        approach_remaining,
    )
    lines = [current, '...']
    arrows = ['down']

    if drive_phase == DRIVE_FORWARD:
        lines[1] = f'Lui: {phase_duration_text(DRIVE_BACKWARD_S)}'
    elif drive_phase == DRIVE_BACKWARD:
        pass
    elif drive_phase == DRIVE_APPROACH:
        speed = int(round(approach_speed)) if approach_speed is not None else None
        if speed == ZONE21_DRIVE_SPEED:
            lines[1] = (
                f'Tien toi({ZONE21_BOOST_SPEED}%): '
                f'{phase_duration_text(ZONE21_BOOST_S)}'
            )
            arrows = ['both']
        elif speed == ZONE21_BOOST_SPEED:
            lines[1] = (
                f'Tien toi({ZONE21_DRIVE_SPEED}%): '
                f'{phase_duration_text(ZONE21_BOOST_AFTER_S)}'
            )
            arrows = ['both']
    elif turning is not None and turn_started_at is not None:
        elapsed = max(0.0, now_mono - turn_started_at)
        step = turn_speed_step(elapsed)
        current_speed = TURN_SPEED_STEPS[step][1]
        next_speed = TURN_SPEED_STEPS[(step + 1) % len(TURN_SPEED_STEPS)][1]
        step_start = TURN_SPEED_STEPS[step][0]
        next_start = (
            TURN_SPEED_STEPS[step + 1][0]
            if step + 1 < len(TURN_SPEED_STEPS)
            else TURN_SPEED_CYCLE_S
        )
        step_s = phase_duration_text(next_start - step_start)
        lines[1] = f'Tim bong ({next_speed}%): {step_s}'
        arrows = ['both']

    return lines, arrows


def draw_vertical_arrow(
    frame,
    x,
    y_top,
    y_bottom,
    both=False,
    color=(94, 231, 247),
    thickness=2,
):
    """Ve mui ten doc xuong; both=True ve mui ten 2 chieu."""
    head = 4
    cv2.line(frame, (x, y_top), (x, y_bottom), color, thickness, cv2.LINE_AA)
    cv2.line(
        frame,
        (x, y_bottom),
        (x - head, y_bottom - head),
        color,
        thickness,
        cv2.LINE_AA,
    )
    cv2.line(
        frame,
        (x, y_bottom),
        (x + head, y_bottom - head),
        color,
        thickness,
        cv2.LINE_AA,
    )
    if both:
        cv2.line(
            frame,
            (x, y_top),
            (x - head, y_top + head),
            color,
            thickness,
            cv2.LINE_AA,
        )
        cv2.line(
            frame,
            (x, y_top),
            (x + head, y_top + head),
            color,
            thickness,
            cv2.LINE_AA,
        )


def draw_stats(frame, fps, pickleball_count, command_lines=None, arrow_kinds=None):
    # So luong bong o dong tren. Khi co command_lines thi ve lenh dang lam va
    # lenh ke tiep, cach nhau bang mui ten xuong/2 chieu, chu mau vang. Chu ve
    # truc tiep tren hinh, khong to nen. FPS khong ve len khung hinh (trang web
    # va app Flutter van doc tu /stats).
    font = cv2.FONT_HERSHEY_SIMPLEX
    color = (94, 231, 247)
    cv2.putText(frame, f'Bong: {pickleball_count}', (24, 38), font, 0.58, color, 2, cv2.LINE_AA)
    if command_lines:
        lines = list(command_lines[:2])
        if arrow_kinds is None:
            arrow_kinds = ['down'] * max(0, len(lines) - 1)
        y = 78
        for index, text in enumerate(lines):
            cv2.putText(frame, text, (24, y), font, 0.52, color, 2, cv2.LINE_AA)
            if index + 1 < len(lines):
                arrow = arrow_kinds[index] if index < len(arrow_kinds) else 'down'
                draw_vertical_arrow(
                    frame,
                    34,
                    y + 7,
                    y + 20,
                    both=(arrow == 'both'),
                    color=color,
                )
                y += 42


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


def camera_worker(pickleball_detector, drive_link, stop_event):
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

    drive_phase = DRIVE_IDLE
    drive_until = 0.0
    trigger_armed = True
    turning = None
    turn_started_at = None
    turn_step = 0
    settle_until = None
    approach_settle_until = None
    approach_speed = None
    zone21_started_at = None
    zone21_boost_until = None
    suction_active = False
    last_suction_at = 0.0
    suction_hold_until = None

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
            # (gan, khung xanh), tren duong cong la vung 2 (xa, khung vang).
            # Duong cong vong len o giua nen vung cua moi qua bong duoc xet
            # theo cot x cua tam bong.
            # Dieu kien 1 chi xet qua bong so 1 (qua gan nhat, qua dang co tam).
            track = numbered[0] if numbered else None
            track_centre_x = (
                (track[0] + track[2]) / 2.0 if track is not None else None
            )
            track_centre_y = (
                (track[1] + track[3]) / 2.0 if track is not None else None
            )
            track_in_zone1 = (
                track_centre_y is not None
                and track_centre_y >= distance_divider_y(
                    track_centre_x, frame_width, frame_height
                )
            )
            # Vung 2 (khung vang) la nua tren duong cong; dieu kien 2 can biet
            # bong so 1 dang o vung nao de quay hay tien cho dung.
            track_in_zone2 = track_centre_y is not None and not track_in_zone1
            # Vung 2.2 nam tren duong xanh nuoc, vung 2.1 nam giua duong xanh
            # nuoc va duong xanh la; toc do tien phu thuoc tam bong o vung nao.
            track_in_zone22 = (
                track_centre_y is not None
                and track_centre_y
                < distance_divider_y(
                    track_centre_x, frame_width, frame_height, DISTANCE_FAR_LINE
                )
            )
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

            now_mono = time.monotonic()

            # Hien co bong la bat hut (chan quay L298N #1). Firmware tat chan
            # quay sau 600 ms khong nhan byte, nen "G1" duoc gui lai moi 0.2 s.
            # Mat bong van giu hut them SUCTION_HOLD_S roi moi gui "G0".
            if numbered:
                suction_hold_until = now_mono + SUCTION_HOLD_S
            if suction_hold_until is not None and now_mono < suction_hold_until:
                if not suction_active:
                    suction_active = True
                    drive_link.suction_on()
                    last_suction_at = now_mono
                elif now_mono - last_suction_at >= SUCTION_KEEPALIVE_S:
                    drive_link.suction_on()
                    last_suction_at = now_mono
            elif suction_active:
                suction_active = False
                drive_link.suction_off()

            # Dieu kien 1: bong so 1 dang co khung xanh (vung 1) va tam nam
            # trong 2 vach doc. Khop -> dung 1 s, tien 2 s, lui 2 s; vung 2
            # thi khong.
            trigger = dk1_trigger(track_in_zone1, nearest_angle)

            if drive_phase == DRIVE_FORWARD:
                if now_mono < drive_until:
                    # Gui lai moi khung hinh de watchdog 600 ms khong dung xe.
                    drive_link.forward()
                else:
                    # Het nhip tien -> sang nhip lui, khong dung giua chung.
                    drive_link.set_drive_speed(DRIVE_SPEED)
                    drive_link.backward()
                    drive_phase = DRIVE_BACKWARD
                    drive_until = now_mono + DRIVE_BACKWARD_S
                    logging.info(
                        'DK1: lui %.1f s o %d%%', DRIVE_BACKWARD_S, DRIVE_SPEED
                    )
            elif drive_phase == DRIVE_BACKWARD:
                if now_mono < drive_until:
                    drive_link.backward()
                else:
                    drive_link.stop()
                    drive_phase = DRIVE_IDLE
                    logging.info('DK1: xong 1 chu ky tien/lui - dung xe')
            elif drive_phase == DRIVE_APPROACH:
                # Dang tien len bat bong khung vang: chi giu tien khi bong
                # van o vung 2 va tam con trong 2 vach doc. Bong sang khung
                # xanh (hoac lech tam/mat bong) thi dung lai, nhuong cho
                # dieu kien 1.
                if (
                    track_in_zone2
                    and nearest_angle is not None
                    and ball_in_center_band(nearest_angle)
                ):
                    # Tam bong di tu 2.2 sang 2.1 (hoac nguoc lai): chi doi
                    # toc do tien, khong dung lai canh giua lai tam bong.
                    if track_in_zone22:
                        zone21_started_at = None
                        zone21_boost_until = None
                        speed = ZONE22_DRIVE_SPEED
                    else:
                        # Chi tinh thoi gian tien 40% lien tuc o vung 2.1;
                        # sang 2.2, lech tam hay mat bong thi moc bi xoa.
                        if zone21_started_at is None:
                            zone21_started_at = now_mono
                        if zone21_boost_until is not None:
                            if now_mono < zone21_boost_until:
                                speed = ZONE21_BOOST_SPEED
                            else:
                                # Het 1,5 s tang toc: tra ngay ve 40% va bat
                                # dau lai moc 4 s cho chu ky sau.
                                zone21_boost_until = None
                                zone21_started_at = now_mono
                                speed = ZONE21_DRIVE_SPEED
                        elif now_mono - zone21_started_at >= ZONE21_BOOST_AFTER_S:
                            zone21_boost_until = now_mono + ZONE21_BOOST_S
                            speed = ZONE21_BOOST_SPEED
                        else:
                            speed = ZONE21_DRIVE_SPEED
                    if speed != approach_speed:
                        approach_speed = speed
                        drive_link.set_drive_speed(speed)
                        logging.info(
                            'DK2: bong vung %s - tien o %d%%',
                            '2.2' if track_in_zone22 else '2.1',
                            speed,
                        )
                    drive_link.forward()
                else:
                    drive_link.stop()
                    drive_phase = DRIVE_IDLE
                    approach_settle_until = None
                    approach_speed = None
                    zone21_started_at = None
                    zone21_boost_until = None
                    logging.info(
                        'DK2: dung tien - bong da sang khung xanh hoac lech tam'
                    )
            elif (
                track_in_zone2
                and nearest_angle is not None
                and ball_in_center_band(nearest_angle)
            ):
                # Bong so 1 khung vang da vao giua: dung yen APPROACH_SETTLE_S
                # cho bong on dinh roi moi tien len theo vung (2.2: 70%,
                # 2.1: 40%) cho toi khi bong sang vung 1, luc do moi chay
                # dieu kien 1.
                if approach_settle_until is None:
                    approach_settle_until = now_mono + APPROACH_SETTLE_S
                    turning = None
                    turn_started_at = None
                    turn_step = 0
                    settle_until = None
                    approach_speed = None
                    zone21_started_at = None
                    zone21_boost_until = None
                    drive_link.stop()
                    logging.info(
                        'DK2: bong vung %s vao giua (%.0f do) - giu %.1f s roi tien',
                        '2.2' if track_in_zone22 else '2.1',
                        nearest_angle,
                        APPROACH_SETTLE_S,
                    )
                elif now_mono >= approach_settle_until:
                    approach_settle_until = None
                    trigger_armed = True
                    turning = None
                    turn_started_at = None
                    turn_step = 0
                    settle_until = None
                    drive_phase = DRIVE_APPROACH
                    approach_speed = dk2_approach_speed(track_in_zone22)
                    zone21_started_at = None if track_in_zone22 else now_mono
                    zone21_boost_until = None
                    drive_link.set_drive_speed(approach_speed)
                    drive_link.forward()
                    logging.info(
                        'DK2: bong vung %s vao giua (%.0f do) - tien o %d%%',
                        '2.2' if track_in_zone22 else '2.1',
                        nearest_angle,
                        approach_speed,
                    )
            elif trigger and trigger_armed:
                # Canh giua xong: dung yen CENTER_SETTLE_S cho bong on dinh
                # trong khung hinh roi moi tien len hut bong.
                approach_settle_until = None
                if settle_until is None:
                    settle_until = now_mono + CENTER_SETTLE_S
                    turning = None
                    turn_started_at = None
                    turn_step = 0
                    drive_link.stop()
                    logging.info(
                        'DK1: da canh giua (%.0f do) - giu %.1f s roi tien',
                        nearest_angle,
                        CENTER_SETTLE_S,
                    )
                elif now_mono >= settle_until:
                    settle_until = None
                    trigger_armed = False
                    turning = None
                    turn_started_at = None
                    turn_step = 0
                    drive_phase = DRIVE_FORWARD
                    drive_until = now_mono + DRIVE_FORWARD_S
                    drive_link.set_drive_speed(NEAR_DRIVE_SPEED)
                    drive_link.forward()
                    logging.info(
                        'DK1: bong so 1 khung xanh, tam khop (%.0f do) - '
                        'tien %.1f s o %d%% roi lui %.1f s o %d%%',
                        nearest_angle,
                        DRIVE_FORWARD_S,
                        NEAR_DRIVE_SPEED,
                        DRIVE_BACKWARD_S,
                        DRIVE_SPEED,
                    )
            else:
                # Chua toi nhip tien/lui: bong so 1 (ca khung vang lan khung
                # xanh) ma tam lech ra ngoai 2 vach doc thi quay tai cho cho
                # toi khi ve giua.
                approach_settle_until = None
                if not trigger:
                    # Chi cho kich hoat lai khi dieu kien da mat.
                    trigger_armed = True
                    settle_until = None
                previous = turning
                turn = dk2_turn(track is not None, nearest_angle)
                if turn != previous:
                    if turn is None:
                        logging.info('DK1: dung quay')
                        turn_started_at = None
                        turn_step = 0
                    else:
                        turn_started_at = now_mono
                        turn_step = 0
                        drive_link.set_drive_speed(TURN_SPEED_STEPS[0][1])
                        logging.info(
                            'DK1: lech %.0f do - quay %s o %d%%',
                            nearest_angle,
                            'trai' if turn == 'L' else 'phai',
                            TURN_SPEED_STEPS[0][1],
                        )
                    turning = turn
                # Quay mai ma bong chua vao tam: 50% 4 s -> 60% 4 s ->
                # 70% 4 s -> lap lai.
                if turn is not None and turn_started_at is not None:
                    elapsed = now_mono - turn_started_at
                    desired_step = turn_speed_step(elapsed)
                    if desired_step != turn_step:
                        turn_step = desired_step
                        drive_link.set_drive_speed(
                            TURN_SPEED_STEPS[turn_step][1]
                        )
                        logging.info(
                            'DK1: quay %.0f s bong chua vao tam - doi toc do %d%%',
                            elapsed,
                            TURN_SPEED_STEPS[turn_step][1],
                        )
                if turn == 'L':
                    drive_link.left()
                elif turn == 'R':
                    drive_link.right()
                elif previous is not None:
                    # Vua ve giua hoac mat bong: dung quay mot lan.
                    drive_link.stop()

            frame_count += 1
            elapsed = time.time() - fps_start_time
            if elapsed >= 1.0:
                fps = frame_count / elapsed
                frame_count = 0
                fps_start_time = time.time()

            # Dem nguoc cho vung 2.1: 40% con bao nhieu giay nua len 50%,
            # hoac 50% con bao nhieu giay nua ve 40%. Vung 2.2 khong co moc
            # thoi gian nen chi hien toc do.
            approach_remaining = None
            if drive_phase == DRIVE_APPROACH:
                if zone21_boost_until is not None:
                    approach_remaining = zone21_boost_until - now_mono
                elif zone21_started_at is not None:
                    approach_remaining = (
                        zone21_started_at + ZONE21_BOOST_AFTER_S - now_mono
                    )
            command_lines, arrow_kinds = build_command_preview(
                now_mono,
                drive_phase,
                drive_until,
                settle_until,
                turning,
                turn_started_at,
                turn_step,
                approach_speed,
                approach_settle_until,
                approach_remaining,
            )
            draw_stats(
                frame,
                fps,
                pickleball_count,
                command_lines,
                arrow_kinds,
            )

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

    drive_link = EspDriveLink()
    # Chan quay hut tat san cho den khi thay bong. Khong bat relay GPIO 32.
    drive_link.stop()
    drive_link.suction_off()

    stop_event = Event()
    mode = AutoModeController(
        current_auto=True, port=HTTP_PORT, base_dir=BASE_DIR
    )
    srv = StreamingServer(('', HTTP_PORT), StreamingHandler)
    StreamingHandler.auto_mode = mode
    StreamingHandler.http_server = srv

    camera_thread = Thread(
        target=camera_worker,
        args=(pickleball_detector, drive_link, stop_event),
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
        drive_link.stop()
        drive_link.suction_off()
        drive_link.close()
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
