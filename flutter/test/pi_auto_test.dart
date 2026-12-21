import 'package:app_control_robot/pi_auto_link.dart';
import 'package:app_control_robot/pi_auto_transport.dart';
import 'package:flutter_test/flutter_test.dart';

/// Fake Pi `/auto` endpoint: records GET/POST calls and lets tests inject
/// failures or drive external state changes.
class FakePiAutoTransport implements PiAutoTransport {
  FakePiAutoTransport();

  bool auto = false;
  int fetches = 0;
  final List<bool> requests = [];

  /// Thrown by [fetchAuto] when set.
  Object? fetchError;

  /// Thrown by [setAuto] when set.
  Object? setError;

  @override
  Future<bool> fetchAuto() async {
    fetches++;
    final error = fetchError;
    if (error != null) {
      throw error;
    }
    return auto;
  }

  @override
  Future<bool> setAuto(bool on) async {
    requests.add(on);
    final error = setError;
    if (error != null) {
      throw error;
    }
    auto = on;
    return auto;
  }
}

void main() {
  group('PiAutoState.tryParse', () {
    test('reads the auto state and script the Pi serves', () {
      final state = PiAutoState.tryParse(
        '{"auto": true, "script": "dk2_4.py"}',
      );
      expect(state, isNotNull);
      expect(state!.auto, isTrue);
      expect(state.script, 'dk2_4.py');
    });

    test('returns null for anything that is not the expected shape', () {
      expect(PiAutoState.tryParse('not json'), isNull);
      expect(PiAutoState.tryParse('[]'), isNull);
      expect(PiAutoState.tryParse('{"script": "camera.py"}'), isNull);
      expect(PiAutoState.tryParse('{"auto": "yes"}'), isNull);
    });
  });

  group('PiAutoLink', () {
    late FakePiAutoTransport transport;
    late PiAutoLink link;

    setUp(() {
      transport = FakePiAutoTransport();
      link = PiAutoLink(
        transport,
        pollInterval: const Duration(milliseconds: 20),
      );
    });

    tearDown(() {
      link.dispose();
    });

    test('start reads /auto and exposes the state', () async {
      transport.auto = true;
      await link.start();

      expect(link.auto, isTrue);
      expect(link.reachable, isTrue);
      expect(link.known, isTrue);
      expect(link.busy, isFalse);
      expect(transport.fetches, 1);
    });

    test('polling picks up state changed outside the app', () async {
      await link.start();
      expect(link.auto, isFalse);

      transport.auto = true;
      await Future<void>.delayed(const Duration(milliseconds: 70));

      expect(link.auto, isTrue);
      expect(transport.fetches, greaterThan(1));
    });

    test('setAuto posts the desired state and updates', () async {
      await link.start();
      final ok = await link.setAuto(true);

      expect(ok, isTrue);
      expect(transport.requests, [true]);
      expect(link.auto, isTrue);
      expect(link.busy, isFalse);
      expect(link.message, isEmpty);
    });

    test('a failed toggle keeps the old state and surfaces a message',
        () async {
      await link.start();
      transport.setError = StateError('offline');

      final ok = await link.setAuto(true);

      expect(ok, isFalse);
      expect(link.auto, isFalse);
      expect(link.reachable, isFalse);
      expect(link.busy, isFalse);
      expect(link.message, isNotEmpty);
    });

    test('stop cancels polling so nothing fires afterwards', () async {
      await link.start();
      await Future<void>.delayed(const Duration(milliseconds: 50));
      await link.stop();
      final fetchesAtStop = transport.fetches;
      await Future<void>.delayed(const Duration(milliseconds: 80));

      expect(transport.fetches, fetchesAtStop);
    });
  });
}
