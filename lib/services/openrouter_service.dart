import 'dart:convert';
import 'dart:typed_data';

import 'package:http/http.dart' as http;

import '../config/app_config.dart';
import '../models/chat_message.dart';

class OpenRouterException implements Exception {
  final String message;
  final int? statusCode;

  OpenRouterException(this.message, {this.statusCode});

  @override
  String toString() => message;
}

class GeneratedImageBytes {
  final Uint8List bytes;
  final String mediaType;

  GeneratedImageBytes({required this.bytes, required this.mediaType});
}

/// The legacy class name is retained to avoid changing provider constructors.
/// All provider credentials now stay on the FastAPI server.
class OpenRouterService {
  final http.Client _client;

  OpenRouterService({http.Client? client}) : _client = client ?? http.Client();

  Uri _endpoint(String path) => Uri.parse(
        '${AppConfig.apiBaseUrl.replaceFirst(RegExp(r'/+$'), '')}$path',
      );

  Map<String, String> get _headers => const {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      };

  Future<String> sendChatMessage({
    required List<ChatMessage> history,
    String systemPrompt =
        'You are a helpful, friendly, and concise AI assistant.',
  }) async {
    final response = await _post(
      '/api/chat',
      {
        'history': history
            .where((message) => !message.isError)
            .map((message) => message.toApiMessage())
            .toList(),
        'system_prompt': systemPrompt,
      },
    );
    final reply = response['reply'];
    if (reply is! String || reply.trim().isEmpty) {
      throw OpenRouterException('The server returned an empty AI response.');
    }
    return reply.trim();
  }

  Future<GeneratedImageBytes> generateImage({
    required String prompt,
    String size = '1024x1024',
  }) async {
    final response = await _post(
      '/api/images',
      {'prompt': prompt, 'size': size},
      timeout: const Duration(seconds: 120),
    );
    final encoded = response['image_base64'];
    final mediaType = response['media_type'];
    if (encoded is! String || encoded.isEmpty) {
      throw OpenRouterException('The server returned invalid image data.');
    }
    try {
      return GeneratedImageBytes(
        bytes: base64Decode(encoded),
        mediaType: mediaType is String ? mediaType : 'image/png',
      );
    } on FormatException {
      throw OpenRouterException('The server returned corrupted image data.');
    }
  }

  Future<Map<String, dynamic>> _post(
    String path,
    Map<String, dynamic> body, {
    Duration timeout = const Duration(seconds: 60),
  }) async {
    try {
      final response = await _client
          .post(_endpoint(path), headers: _headers, body: jsonEncode(body))
          .timeout(timeout);
      final decoded = jsonDecode(response.body);
      if (decoded is! Map<String, dynamic>) {
        throw OpenRouterException('The server returned an invalid response.');
      }
      if (response.statusCode < 200 || response.statusCode >= 300) {
        final detail = decoded['detail'];
        throw OpenRouterException(
          detail is String ? detail : 'The AI request could not be completed.',
          statusCode: response.statusCode,
        );
      }
      return decoded;
    } on OpenRouterException {
      rethrow;
    } on FormatException {
      throw OpenRouterException('The server returned invalid JSON.');
    } on http.ClientException {
      throw OpenRouterException('Could not connect to the app server.');
    } catch (error) {
      if (error is OpenRouterException) rethrow;
      throw OpenRouterException('Request failed: $error');
    }
  }

  void dispose() => _client.close();
}
