import 'dart:convert';
import 'dart:io';

import 'pi_camera_transport.dart' show kPiCameraHost, kPiCameraPort;

/// State reported by the Pi's `/auto` endpoint.
class PiAutoState {
  const PiAutoState({required this.auto, this.script});

  final bool auto;
  final String? script;

  /// Parses `/auto`. Returns null for anything that is not the expected shape,
  /// so a future or broken Pi build degrades to an error instead of crashing.
  static PiAutoState? tryParse(String body) {
    final Object? decoded;
    try {
      decoded = jsonDecode(body);
    } on FormatException {
      return null;
    }
    if (decoded is! Map<String, dynamic>) {
      return null;
    }
    final auto = decoded['auto'];
    if (auto is! bool) {
      return null;
    }
    final script = decoded['script'];
    return PiAutoState(auto: auto, script: script is String ? script : null);
  }
}

/// The Pi's auto-mode control channel, as GET/POST requests on `/auto`.
///
/// The interface mirrors `PiCameraTransport` so the link and the widget can be
/// tested without a Raspberry Pi on the network.
abstract class PiAutoTransport {
  /// Reads the current auto state. Throws when the Pi is unreachable.
  Future<bool> fetchAuto();

  /// Asks the Pi to switch to auto (`true`, `dk2_5.py`) or manual/camera
  /// (`false`, `camera.py`). Throws when the switch is refused or unreachable.
  Future<bool> setAuto(bool on);
}

/// Real transport: plain HTTP GET/POST against the Pi dashboard on port 8000.
class HttpPiAutoTransport implements PiAutoTransport {
  HttpPiAutoTransport({
    this.host = kPiCameraHost,
    this.port = kPiCameraPort,
    HttpClient? client,
    this.connectTimeout = const Duration(seconds: 6),
    this.switchTimeout = const Duration(seconds: 60),
  }) : _client = client ?? HttpClient();

  final String host;
  final int port;
  final HttpClient _client;
  final Duration connectTimeout;

  /// A POST /auto returns only after the Pi has stopped the old script, started
  /// the new one and waited for its HTTP server, so it needs a longer budget
  /// than a simple GET.
  final Duration switchTimeout;

  Uri _uri(String path) => Uri.parse('http://$host:$port$path');

  @override
  Future<bool> fetchAuto() async {
    final request = await _client.getUrl(_uri('/auto')).timeout(connectTimeout);
    request.headers.set(HttpHeaders.cacheControlHeader, 'no-cache');
    final response = await request.close().timeout(connectTimeout);
    final body = await response.transform(utf8.decoder).join().timeout(
      connectTimeout,
    );
    if (response.statusCode != HttpStatus.ok) {
      throw HttpException(
        'Máy chủ trả về HTTP ${response.statusCode}',
        uri: _uri('/auto'),
      );
    }
    final state = PiAutoState.tryParse(body);
    if (state == null) {
      throw const FormatException('Nội dung /auto không đúng định dạng');
    }
    return state.auto;
  }

  @override
  Future<bool> setAuto(bool on) async {
    final request = await _client
        .postUrl(_uri('/auto'))
        .timeout(connectTimeout);
    request.headers.contentType = ContentType.json;
    request.headers.set(HttpHeaders.cacheControlHeader, 'no-cache');
    final bodyBytes = utf8.encode(jsonEncode({'on': on}));
    // Python's BaseHTTPRequestHandler reads Content-Length, not chunked bodies.
    request.contentLength = bodyBytes.length;
    request.add(bodyBytes);
    final response = await request.close().timeout(switchTimeout);
    final body = await response.transform(utf8.decoder).join().timeout(
      connectTimeout,
    );
    final state = PiAutoState.tryParse(body);
    if (response.statusCode != HttpStatus.ok) {
      throw HttpException(
        'Máy chủ trả về HTTP ${response.statusCode}',
        uri: _uri('/auto'),
      );
    }
    if (state == null) {
      throw const FormatException('Nội dung /auto không đúng định dạng');
    }
    return state.auto;
  }
}
