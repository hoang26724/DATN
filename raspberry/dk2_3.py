#!/usr/bin/env python3
"""
Logic dieu khien robot bat bong pickleball (dk2_3.py).

+ Quy uoc vung / canh giua:
- Bong so 1 (bong gan nhat) quyet dinh dieu khien.
- Vung 1 (khung bong mau xanh): nua duoi man hinh.
- Vung 2 (khung bong mau vang): nua tren man hinh, gom:
    + Vung 2.1: gan vung 1 (giua duong xanh la va duong xanh nuoc).
    + Vung 2.2: xa nhat (tren duong xanh nuoc).
- 2 vach doc song song cach tam +/-5 do: tam trong 2 vach = da canh giua;
  tam ngoai 2 vach = lech tam.

+ Dieu kien 1: (khung bong mau xanh - vung 1)
- Lenh 1: Khi tam bong nam ngoai 2 duong thang song song (+/-5 do):
    + Quay tai cho tim bong: tam lech trai -> quay trai ("L"); tam lech phai ->
      quay phai ("R").
    + Toc do quay 50%. Quay lien tuc ma tam bong chua vao giua: sau 10 s ->
      70%; sau 15 s -> 60%. Khi tam vao giua hoac mat bong: dung quay, lan
      quay sau tro lai 50%.
- Lenh 2: Khi tam bong nam trong 2 duong thang song song (+/-5 do):
    + Dung xe 1,0 s (delay) cho bong on dinh.
    + Tien toi voi toc do 50% trong 2 s.
    + Sau do lui voi toc do 50% trong 2 s.
    + Het 2 s lui: dung xe. Chi lap lai Lenh 2 sau khi bong ra khoi tam (ngoai
      +/-5 do hoac mat bong) roi vao lai trong 2 duong thang.

+ Dieu kien 2: (khung bong mau vang - vung 2.1 / 2.2)
- Lenh 1: Khi tam bong nam ngoai 2 duong thang song song (+/-5 do):
    + Quay tai cho tim bong: tam lech trai -> quay trai ("L"); tam lech phai ->
      quay phai ("R").
    + Toc do quay 50%. Quay lien tuc ma tam bong chua vao giua: sau 10 s ->
      70%; sau 15 s -> 60%. Khi tam vao giua hoac mat bong: dung quay, lan
      quay sau tro lai 50%.
- Lenh 2: Khi tam bong nam trong 2 duong thang song song (+/-5 do):
    + Vung 2.2: tien toi voi toc do 70%.
    + Vung 2.1: tien toi voi toc do 40%.
    + O vung 2.1: neu da tien lien tuc 8 s ma bong van chua sang khung xanh
      (chua vao vung 1) thi tang len 50% trong 1 s, sau do tra ngay ve 40%;
      neu van con o vung 2.1 thi cu sau 8 s lap lai (40% 8 s -> 50% 1 s ->
      40% 8 s ...).
    + Khi tam bong di tu 2.2 sang 2.1 (hoac nguoc lai): chi doi toc do
      tuong ung (70% <-> 40%), khong dung xe, khong canh giua lai tam bong.
    + Khi bong sang khung xanh (vung 1): dung lenh tien ngay, sau do chuyen
      sang Dieu kien 1 (dung xe 1,0 s -> tien 2 s 50% -> lui 2 s 50%).
    + Khi dang tien ma tam bong lech ra ngoai 2 duong thang song song hoac
      mat bong: dung lenh tien, sau do thuc hien Lenh 1 (quay tim bong) hoac
      cho bong.

+ Quy tac thuc thi chung:
- Trong 2 s tien va 2 s lui cua Dieu kien 1: gui lenh tien/lui lien tuc moi
  khung hinh va khong thay doi theo bong; het thoi gian moi chuyen nhip.
- Khi dang ranh (khong o trong nhip tien/lui) va chua co bong: khong quay,
  khong tien.
- Hien co bong (bat ky vung nao): bat hut va gui lai lenh bat hut moi 0,2 s;
  mat bong van giu hut them 2 s roi moi tat.
- Relay bat suot thoi gian chay va duoc gui lai moi 0,2 s.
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
# The firmware drops the GPIO 32 relay after COMMAND_TIMEOUT_MS without a byte,
# so "Y1" is refreshed for the whole run.
RELAY_KEEPALIVE_S = 0.2
# Dieu kien 1: bong so 1 co khung xanh (vung 1) va tam nam trong +/-5 do ->
# tien len 2 s, roi lui 2 s, ca hai o 50%. Firmware dung xe sau 600 ms khong
# nhan byte, nen lenh "F"/"B" duoc gui lai moi khung hinh (~10 lan/giay) trong
# suot nhip tuong ung.
DRIVE_FORWARD_S = 2.0
DRIVE_BACKWARD_S = 2.0
# Bong vua vao vung 1 (khung xanh): dung yen 1,0 s (delay) cho bong on dinh
# trong khung hinh roi moi chay nhip tien/lui cua dk1_5.py.
CENTER_SETTLE_S = 1.0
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
# Vung 2.1: sau 8 s lien tuc tien ma bong van chua sang khung xanh (vung 1)
# thi tang len 50% trong 1 s roi tra ngay ve 40%.
ZONE21_BOOST_AFTER_S = 8.0
ZONE21_BOOST_SPEED = 50
ZONE21_BOOST_S = 1.0
# Nua duoi man hinh (vung 1, khung xanh): nhip tien hut bong o 50%.
NEAR_DRIVE_SPEED = 50
# Quay canh giua: bat dau o 50%; quay mai ma bong chua vao tam thi doi toc do
# theo moc thoi gian (giay tinh tu luc bat dau quay, toc do %).
TURN_SPEED_STEPS = (
    (0.0, 50),
    (10.0, 70),
    (15.0, 60),
)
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
<title>Pi Vision - Camera AI va Pickleball</title>
<style>
:root {
  color-scheme: dark;
  --bg: #07111f;
  --panel: rgba(14, 29, 48, 0.88);
  --panel-strong: #10243a;
  --border: rgba(148, 183, 216, 0.18);
  --text: #edf6ff;
  --muted: #9eb3c9;
  --cyan: #5ee7f7;
  --green: #35d07f;
  --yellow: #ffd34e;
  --red: #ff6b6b;
}
* { box-sizing: border-box; }
body {
  margin: 0;
  min-height: 100vh;
  color: var(--text);
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  background:
    radial-gradient(circle at 10% 0%, rgba(37, 119, 170, 0.28), transparent 34rem),
    radial-gradient(circle at 100% 20%, rgba(30, 181, 145, 0.14), transparent 28rem),
    linear-gradient(135deg, #07111f 0%, #0b1829 52%, #081321 100%);
}
body::before {
  content: "";
  position: fixed;
  inset: 0;
  pointer-events: none;
  opacity: 0.12;
  background-image: linear-gradient(rgba(255,255,255,.08) 1px, transparent 1px), linear-gradient(90deg, rgba(255,255,255,.08) 1px, transparent 1px);
  background-size: 32px 32px;
  mask-image: linear-gradient(to bottom, black, transparent 75%);
}
.app { position: relative; width: min(980px, calc(100% - 32px)); margin: 0 auto; padding: 30px 0 42px; }
.topbar { display: flex; align-items: flex-end; justify-content: space-between; gap: 24px; margin-bottom: 24px; }
.eyebrow { color: var(--cyan); font-size: 12px; font-weight: 700; letter-spacing: .18em; text-transform: uppercase; }
h1 { margin: 6px 0 0; font-size: clamp(26px, 4vw, 42px); letter-spacing: -.04em; }
.subtitle { margin: 8px 0 0; color: var(--muted); font-size: 14px; }
.badges { display: flex; flex-wrap: wrap; justify-content: flex-end; gap: 8px; }
.badge { display: inline-flex; align-items: center; gap: 7px; padding: 8px 11px; border: 1px solid var(--border); border-radius: 999px; background: rgba(12, 28, 46, .72); color: #cfe6fa; font-size: 11px; font-weight: 700; letter-spacing: .08em; }
.badge::before { content: ""; width: 7px; height: 7px; border-radius: 50%; background: var(--green); box-shadow: 0 0 12px var(--green); }
.panel { border: 1px solid var(--border); border-radius: 22px; background: var(--panel); box-shadow: 0 24px 70px rgba(0,0,0,.28); backdrop-filter: blur(18px); overflow: hidden; }
.panel-head { display: flex; align-items: center; justify-content: space-between; gap: 14px; padding: 17px 20px; border-bottom: 1px solid var(--border); }
.panel-title { display: flex; align-items: center; gap: 10px; font-weight: 750; }
.panel-title span:first-child { display: grid; place-items: center; width: 30px; height: 30px; border-radius: 10px; color: #06131f; background: linear-gradient(135deg, var(--cyan), #8bf4d0); font-size: 15px; }
.panel-title small { display: block; margin-top: 2px; color: var(--muted); font-size: 11px; font-weight: 500; }
.live { color: var(--green); font-size: 10px; font-weight: 800; letter-spacing: .14em; }
.camera-body { padding: 16px; }
.camera-frame { position: relative; overflow: hidden; border: 1px solid rgba(255,255,255,.09); border-radius: 16px; background: #03070d; box-shadow: inset 0 0 0 1px rgba(0,0,0,.4); }
.camera-frame img { display: block; width: 100%; height: auto; aspect-ratio: 4 / 3; object-fit: contain; }
.camera-frame::after { content: "LIVE"; position: absolute; top: 12px; right: 12px; padding: 5px 8px; border: 1px solid rgba(255,255,255,.18); border-radius: 7px; color: #fff; background: rgba(0,0,0,.45); font-size: 10px; font-weight: 800; letter-spacing: .12em; }
.legend { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 14px; }
.legend span { display: inline-flex; align-items: center; gap: 7px; padding: 7px 10px; border: 1px solid var(--border); border-radius: 9px; color: #c8d8e8; background: rgba(255,255,255,.035); font-size: 12px; }
.legend i { width: 8px; height: 8px; border-radius: 50%; }
.legend .ball i { background: var(--yellow); box-shadow: 0 0 9px rgba(255,211,78,.8); }
.legend b { min-width: 22px; padding: 2px 8px; border-radius: 7px; color: #06131f; background: linear-gradient(135deg, var(--cyan), #8bf4d0); font-size: 13px; font-weight: 800; text-align: center; }
.footer-note { margin-top: 18px; color: var(--muted); font-size: 12px; text-align: center; }
@media (max-width: 900px) {
  .topbar { align-items: flex-start; flex-direction: column; }
  .badges { justify-content: flex-start; }
}
@media (max-width: 520px) {
  .app { width: min(100% - 20px, 980px); padding-top: 20px; }
  .panel { border-radius: 16px; }
  .panel-head { padding: 14px 15px; }
  .camera-body { padding: 10px; }
}
</style>
</head>
<body>
<main class="app">
  <header class="topbar">
    <div>
      <div class="eyebrow">Raspberry Pi Vision</div>
      <h1>Camera AI</h1>
      <p class="subtitle">Theo doi bong pickleball theo thoi gian thuc.</p>
    </div>
    <div class="badges">
      <span class="badge">NCNN</span>
    </div>
  </header>
  <section>
    <article class="panel">
      <div class="panel-head">
        <div class="panel-title"><span>◉</span><div>Camera AI<small>Nhan dien pickleball ngay tren Raspberry Pi</small></div></div>
        <div class="live">STREAMING</div>
      </div>
      <div class="camera-body">
        <div class="camera-frame"><img src="stream.mjpg" width="640" height="480" alt="Camera AI stream"></div>
        <div class="legend">
          <span class="ball"><i></i>Pickleball <b id="stat-ball">0</b></span>
        </div>
      </div>
    </article>
  </section>
  <p class="footer-note">Trang web chi hien thi camera va nhan dien bong pickleball.</p>
</main>
<script>
const statBall = document.getElementById('stat-ball');

// So bong: nam ngay duoi anh trong bang chu thay vi nen len
// chinh khung hinh, de doc khong can nhin kem. /stats cung cap ca FPS, nhung
// FPS van duoc ve thang tren anh boi draw_stats.
async function updateStats() {
  try {
    const response = await fetch('/stats', {cache: 'no-store'});
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }
    const stats = await response.json();
    statBall.textContent = Number(stats.pickleball) || 0;
  } catch (error) {
    console.error(error);
  }
  window.setTimeout(updateStats, 500);
}

updateStats();
</script>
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

    def relay_on(self):
        self._write('Y1\n')

    def relay_off(self):
        self._write('Y0\n')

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

    Only the FPS is burned into the picture. /stats serves the pickleball count
    and FPS as JSON, which is where both the web page (legend under the frame)
    and the Flutter app read them from.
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


def dk1_seconds_text(seconds):
    """So giay con lai kieu Viet Nam: 1.4 -> "1,4"."""
    return ('%.1f' % max(0.0, seconds)).replace('.', ',')


def dk1_command_text(
    now_mono,
    drive_phase,
    drive_until,
    settle_until,
    turning,
    turn_started_at,
    turn_step,
):
    """Tra ve dong lenh dang lam (kem dem nguoc) de ve len hinh."""
    if drive_phase == DRIVE_FORWARD:
        return f'Tien: {dk1_seconds_text(drive_until - now_mono)}s'
    if drive_phase == DRIVE_BACKWARD:
        return f'Lui: {dk1_seconds_text(drive_until - now_mono)}s'
    if drive_phase == DRIVE_APPROACH:
        return 'Tien len'
    if settle_until is not None:
        return f'Delay: {dk1_seconds_text(settle_until - now_mono)}s'
    if turning is not None and turn_started_at is not None:
        speed = TURN_SPEED_STEPS[turn_step][1]
        if turn_step + 1 < len(TURN_SPEED_STEPS):
            remaining = TURN_SPEED_STEPS[turn_step + 1][0] - (
                now_mono - turn_started_at
            )
            return f'Tim bong ({speed}%): {dk1_seconds_text(remaining)}s'
        return f'Tim bong ({speed}%)'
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


def draw_stats(frame, fps, pickleball_count, command_text=None):
    # FPS o dong tren, so luong bong dang thay o dong duoi. Khi co command_text
    # thi them 1 dong lenh dang lam (kem dem nguoc). Chu ve truc tiep tren
    # hinh, khong to nen. Trang web va app Flutter van doc cac so nay tu
    # /stats.
    font = cv2.FONT_HERSHEY_SIMPLEX
    cv2.putText(frame, f'FPS: {fps:.1f}', (24, 38), font, 0.58, (94, 231, 247), 2, cv2.LINE_AA)
    cv2.putText(frame, f'Bong: {pickleball_count}', (24, 72), font, 0.58, (94, 231, 247), 2, cv2.LINE_AA)
    if command_text:
        cv2.putText(frame, command_text, (24, 106), font, 0.52, (94, 231, 247), 2, cv2.LINE_AA)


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


def camera_worker(pickleball_detector, drive_link, relay_bootstrap_stop=None):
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

    relay_bootstrap_done = False
    last_relay_at = 0.0
    drive_phase = DRIVE_IDLE
    drive_until = 0.0
    trigger_armed = True
    turning = None
    turn_started_at = None
    turn_step = 0
    settle_until = None
    approach_speed = None
    zone21_started_at = None
    zone21_boost_until = None
    suction_active = False
    last_suction_at = 0.0
    suction_hold_until = None

    while True:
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

            # Giu relay GPIO 32 bat suot thoi gian chay: firmware bo relay sau
            # COMMAND_TIMEOUT_MS khong nhan byte, nen phai gui lai dinh ky.
            now_mono = time.monotonic()
            if now_mono - last_relay_at >= RELAY_KEEPALIVE_S:
                drive_link.relay_on()
                last_relay_at = now_mono
            if not relay_bootstrap_done and relay_bootstrap_stop is not None:
                relay_bootstrap_done = True
                relay_bootstrap_stop.set()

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
            # trong 2 vach doc. Khop -> tien 1 s roi lui 1 s; vung 2 thi khong.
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
                # dieu kien 1 cua dk1_5.py.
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
                        if zone21_started_at is None:
                            zone21_started_at = now_mono
                        if zone21_boost_until is not None:
                            if now_mono < zone21_boost_until:
                                speed = ZONE21_BOOST_SPEED
                            else:
                                # Het 1 s tang toc: tra ngay ve 40% va bat
                                # dau lai moc 8 s cho lan sau.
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
                # Bong so 1 khung vang da vao giua: tien len theo vung (2.2:
                # 70%, 2.1: 40%) cho toi khi bong sang vung 1, luc do moi
                # chay dieu kien 1.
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
                # Quay mai ma bong chua vao tam: doi toc do theo moc thoi gian.
                while (
                    turn is not None
                    and turn_started_at is not None
                    and turn_step + 1 < len(TURN_SPEED_STEPS)
                    and now_mono - turn_started_at
                    >= TURN_SPEED_STEPS[turn_step + 1][0]
                ):
                    turn_step += 1
                    drive_link.set_drive_speed(TURN_SPEED_STEPS[turn_step][1])
                    logging.info(
                        'DK1: quay %.0f s bong chua vao tam - doi toc do %d%%',
                        now_mono - turn_started_at,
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

            command_text = dk1_command_text(
                now_mono,
                drive_phase,
                drive_until,
                settle_until,
                turning,
                turn_started_at,
                turn_step,
            )
            draw_stats(frame, fps, pickleball_count, command_text)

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
            logging.warning('Loi xu ly camera: %s', exc)
            time.sleep(1)
        finally:
            if request is not None:
                request.release()





class StreamingHandler(server.BaseHTTPRequestHandler):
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
        elif self.path == '/stats':
            # Cac so do doc tu khung moi nhat: FPS (cung duoc ve tren anh) va
            # so bong (trang web va app Flutter doc o day). Khoa 'person' giu lai
            # va luon bang 0: app Flutter doi du khoa nay moi doc duoc /stats.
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


class StreamingServer(socketserver.ThreadingMixIn, server.HTTPServer):
    allow_reuse_address = True
    daemon_threads = True


def relay_bootstrap(drive_link, stop_event):
    # The camera thread cannot send the relay keep-alive until its first frame
    # arrives, so hold GPIO 32 closed during startup too.
    deadline = time.monotonic() + 15.0
    while not stop_event.is_set() and time.monotonic() < deadline:
        drive_link.relay_on()
        stop_event.wait(RELAY_KEEPALIVE_S)


if __name__ == '__main__':
    logging.info('Dang tai model pickleball NCNN tu %s', NCNN_BIN_PATH)
    pickleball_detector = NCNNPickleballDetector(NCNN_PARAM_PATH, NCNN_BIN_PATH)
    logging.info('Da tai xong model pickleball NCNN')

    drive_link = EspDriveLink()
    # Bat relay GPIO 32 ngay khi chay, truoc khi camera kip mo. Chan quay hut
    # tat san cho den khi thay bong.
    drive_link.stop()
    drive_link.suction_off()
    drive_link.relay_on()

    relay_bootstrap_stop = Event()
    relay_bootstrap_thread = Thread(
        target=relay_bootstrap,
        args=(drive_link, relay_bootstrap_stop),
        daemon=True,
    )
    relay_bootstrap_thread.start()

    camera_thread = Thread(
        target=camera_worker,
        args=(pickleball_detector, drive_link, relay_bootstrap_stop),
        daemon=True,
    )
    camera_thread.start()

    try:
        srv = StreamingServer(('', HTTP_PORT), StreamingHandler)
        print(f'Server dang chay -> http://<IP_CUA_PI>:{HTTP_PORT}')
        srv.serve_forever()
    except KeyboardInterrupt:
        print('Dang dung server...')
    finally:
        relay_bootstrap_stop.set()
        relay_bootstrap_thread.join(timeout=1.0)
        drive_link.stop()
        drive_link.suction_off()
        drive_link.relay_off()
        drive_link.close()
