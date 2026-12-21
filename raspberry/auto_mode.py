#!/usr/bin/env python3
"""Dieu khien che do tu dong qua HTTP /auto cho camera.py va dk2_5.py.

- GET /auto  -> {"auto": bool, "script": "camera.py" | "dk2_5.py"}
- POST /auto voi JSON {"on": bool} (hoac body "1"/"0") de bat/tat tu dong.
- Khi doi che do, script dang chay tra loi sau khi script moi da san sang tren
  cung cong HTTP_PORT, de app Flutter khong bi rot trang thai trong luc chuyen.
"""

import json
import logging
import os
import subprocess
import sys
import threading
import time
import urllib.request

AUTO_SCRIPT = 'dk2_5.py'
CAMERA_SCRIPT = 'camera.py'


def script_for_auto(auto):
    return AUTO_SCRIPT if auto else CAMERA_SCRIPT


def send_json(handler, status, payload):
    data = json.dumps(payload).encode('utf-8')
    handler.send_response(status)
    handler.send_header('Content-Type', 'application/json')
    handler.send_header('Cache-Control', 'no-store')
    handler.send_header('Content-Length', str(len(data)))
    handler.end_headers()
    try:
        handler.wfile.write(data)
        handler.wfile.flush()
    except Exception:
        pass


def read_auto_request(handler):
    """Doc JSON {"on": bool} hoac body "1"/"0"; tra None neu khong hop le."""
    try:
        length = int(handler.headers.get('Content-Length', '0'))
    except (TypeError, ValueError):
        return None
    if length <= 0 or length > 4096:
        return None
    try:
        raw = handler.rfile.read(length).decode('utf-8', 'replace').strip()
    except Exception:
        return None
    if not raw:
        return None
    try:
        decoded = json.loads(raw)
    except ValueError:
        lowered = raw.lower()
        if lowered in ('1', 'true', 'on'):
            return True
        if lowered in ('0', 'false', 'off'):
            return False
        return None
    if isinstance(decoded, bool):
        return decoded
    if isinstance(decoded, dict) and isinstance(decoded.get('on'), bool):
        return decoded['on']
    return None


def wait_for_mode(port, expect_auto, proc=None, timeout=20.0):
    """Cho script moi tra /auto dung trang thai; tra (ok, error)."""
    deadline = time.monotonic() + timeout
    url = f'http://127.0.0.1:{port}/auto'
    last_error = ''
    while time.monotonic() < deadline:
        if proc is not None and proc.poll() is not None:
            return False, f'script moi da thoat (exit {proc.returncode})'
        try:
            with urllib.request.urlopen(url, timeout=1.0) as response:
                if response.status == 200:
                    payload = json.loads(
                        response.read().decode('utf-8', 'replace')
                    )
                    if payload.get('auto') is expect_auto:
                        return True, ''
                    last_error = f'trang thai khong khop: {payload}'
        except Exception as exc:
            last_error = str(exc)
        time.sleep(0.2)
    return False, f'het thoi gian cho script moi ({last_error})'


class AutoModeController:
    """Giu trang thai auto cua script hien tai va chuyen sang script kia."""

    def __init__(self, current_auto, port, base_dir):
        self.current_auto = bool(current_auto)
        self.port = port
        self.base_dir = base_dir
        self._lock = threading.Lock()
        self._requested_auto = None
        self._switching = False
        self._handoff_done = threading.Event()
        self._response_sent = threading.Event()
        self._handoff_ok = False
        self._handoff_error = ''

    def _payload_locked(self):
        return {
            'auto': self.current_auto,
            'script': script_for_auto(self.current_auto),
        }

    def current_payload(self):
        with self._lock:
            return self._payload_locked()

    def handle_get(self, handler):
        send_json(handler, 200, self.current_payload())

    def handle_post(self, handler, http_server):
        desired = read_auto_request(handler)
        if desired is None:
            send_json(handler, 400, {'error': 'can JSON {"on": true/false}'})
            return

        with self._lock:
            if self._switching:
                payload = dict(self._payload_locked(), error='dang chuyen che do')
                status = 409
            elif desired == self.current_auto:
                payload = self._payload_locked()
                status = 200
            else:
                self._requested_auto = desired
                self._switching = True
                self._handoff_done.clear()
                self._response_sent.clear()
                self._handoff_ok = False
                self._handoff_error = ''
                payload = None
                status = 200
        if payload is not None:
            send_json(handler, status, payload)
            return

        logging.info('Doi che do tu dong -> %s', desired)
        # Serve_forever runs on the main thread; shutdown() makes it exit so
        # the camera and port are released before the next script starts.
        http_server.shutdown()
        if not self._handoff_done.wait(timeout=45.0):
            with self._lock:
                self._handoff_ok = False
                self._handoff_error = 'het thoi gian cho script moi'
                self._switching = False

        with self._lock:
            ok = self._handoff_ok
            error = self._handoff_error
            auto = self.current_auto
        response = {'auto': auto, 'script': script_for_auto(auto)}
        if ok:
            send_json(handler, 200, response)
        else:
            send_json(
                handler,
                503,
                dict(response, error=error or 'khong chuyen duoc che do'),
            )
        self._response_sent.set()

    def take_request(self):
        with self._lock:
            return self._requested_auto

    def finish_handoff(self, ok, target_auto, error=''):
        with self._lock:
            if ok:
                self.current_auto = bool(target_auto)
            self._handoff_ok = ok
            self._handoff_error = error
            self._switching = False
        self._handoff_done.set()

    def launch_and_wait(self, target_auto):
        """Start the script for target_auto and wait until it answers /auto."""
        script = os.path.join(self.base_dir, script_for_auto(target_auto))
        logging.info('Khoi dong lai: %s', script)
        log_path = os.path.join(self.base_dir, 'auto_mode.log')
        try:
            with open(log_path, 'ab') as log_file:
                proc = subprocess.Popen(
                    [sys.executable, script],
                    cwd=self.base_dir,
                    stdin=subprocess.DEVNULL,
                    stdout=log_file,
                    stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
        except Exception as exc:
            logging.warning('Khong khoi dong duoc %s: %s', script, exc)
            return False, str(exc)
        ok, error = wait_for_mode(
            self.port, target_auto, proc=proc, timeout=20.0
        )
        if not ok:
            logging.warning('Script moi %s khong san sang: %s', script, error)
            if proc.poll() is None:
                try:
                    proc.terminate()
                    proc.wait(timeout=3.0)
                except Exception:
                    pass
        else:
            logging.info('Script moi %s da san sang', script)
        return ok, error

    def wait_for_response(self, timeout=10.0):
        self._response_sent.wait(timeout=timeout)
