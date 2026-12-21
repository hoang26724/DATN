import 'dart:async';

import 'package:flutter/foundation.dart';

import 'pi_auto_transport.dart';

/// The Raspberry Pi auto-mode switch as the app sees it.
///
/// The Pi serves `/auto` on the same port as the camera. Polling it keeps the
/// app in sync when `dk2_4.py` or `camera.py` is started/stopped outside the
/// app ("và ngược lại"), while [setAuto] asks the Pi to hand off between the
/// two scripts when the Auto button is pressed.
class PiAutoLink extends ChangeNotifier {
  PiAutoLink(
    this._transport, {
    this.pollInterval = const Duration(seconds: 1),
  });

  final PiAutoTransport _transport;

  /// How often `/auto` is polled for external state changes.
  final Duration pollInterval;

  Timer? _pollTimer;
  bool _started = false;
  bool _disposed = false;
  bool _busy = false;
  bool _auto = false;
  bool _known = false;
  bool _reachable = false;
  String _message = '';

  /// Last auto state reported by the Pi.
  bool get auto => _auto;

  /// True once `/auto` has answered at least once.
  bool get known => _known;

  /// True while the last poll or toggle reached the Pi.
  bool get reachable => _reachable;

  /// True while a POST `/auto` is in flight; the Pi is switching scripts and
  /// may not answer for several seconds.
  bool get busy => _busy;

  /// Vietnamese error for the last failed toggle, empty otherwise.
  String get message => _message;

  /// Starts polling. Safe to call when already started.
  Future<void> start() async {
    if (_disposed || _started) {
      return;
    }
    _started = true;
    await refresh();
    if (_disposed || !_started) {
      return;
    }
    _pollTimer?.cancel();
    _pollTimer = Timer.periodic(pollInterval, (_) => unawaited(refresh()));
  }

  /// Stops polling. A start that is still awaiting its first poll will not arm
  /// a timer after this returns.
  Future<void> stop() async {
    _started = false;
    _pollTimer?.cancel();
    _pollTimer = null;
  }

  /// Reads `/auto` once. Skipped while a toggle is in flight so the poll cannot
  /// overwrite the state the POST is about to confirm.
  Future<void> refresh() async {
    if (_disposed || _busy) {
      return;
    }
    try {
      final value = await _transport.fetchAuto();
      if (_disposed || _busy) {
        return;
      }
      final changed = !_known || _auto != value || !_reachable;
      _known = true;
      _reachable = true;
      _auto = value;
      if (changed) {
        notifyListeners();
      }
    } on Object {
      if (_disposed) {
        return;
      }
      if (_reachable) {
        _reachable = false;
        notifyListeners();
      }
    }
  }

  /// Asks the Pi to switch modes. Returns true only after the Pi confirmed the
  /// new script is serving `/auto` on port 8000.
  Future<bool> setAuto(bool on) async {
    if (_disposed || _busy) {
      return false;
    }
    _busy = true;
    _message = '';
    notifyListeners();
    try {
      final value = await _transport.setAuto(on);
      if (_disposed) {
        return false;
      }
      _auto = value;
      _known = true;
      _reachable = true;
      _busy = false;
      notifyListeners();
      return true;
    } on Object {
      if (_disposed) {
        return false;
      }
      _busy = false;
      _reachable = false;
      _message = 'Không đổi được chế độ tự động trên Raspberry Pi.';
      notifyListeners();
      return false;
    }
  }

  @override
  void dispose() {
    _disposed = true;
    _started = false;
    _pollTimer?.cancel();
    _pollTimer = null;
    super.dispose();
  }
}
