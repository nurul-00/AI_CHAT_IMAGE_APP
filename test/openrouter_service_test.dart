import 'dart:convert';

import 'package:ai_chat_image_app/models/chat_message.dart';
import 'package:ai_chat_image_app/services/openrouter_service.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';

void main() {
  test('chat sends history to backend and parses reply', () async {
    late http.Request captured;
    final client = MockClient((request) async {
      captured = request;
      return http.Response(jsonEncode({'reply': 'Hello from backend'}), 200);
    });
    final service = OpenRouterService(client: client);

    final reply = await service.sendChatMessage(
      history: [
        ChatMessage(id: '1', content: 'Hello', role: MessageRole.user),
      ],
    );

    expect(reply, 'Hello from backend');
    expect(captured.url.path, '/api/chat');
    expect(captured.headers.containsKey('Authorization'), isFalse);
    expect(jsonDecode(captured.body)['history'][0]['content'], 'Hello');
    service.dispose();
  });

  test('image response is decoded into bytes', () async {
    final encoded = base64Encode([1, 2, 3, 4]);
    final client = MockClient((request) async {
      expect(request.url.path, '/api/images');
      return http.Response(
        jsonEncode({'image_base64': encoded, 'media_type': 'image/png'}),
        200,
      );
    });
    final service = OpenRouterService(client: client);

    final result = await service.generateImage(prompt: 'A small blue bird');

    expect(result.bytes, [1, 2, 3, 4]);
    expect(result.mediaType, 'image/png');
    service.dispose();
  });

  test('backend error detail becomes a safe exception', () async {
    final client = MockClient((request) async => http.Response(
          jsonEncode({'detail': 'The AI service is busy.'}),
          502,
        ));
    final service = OpenRouterService(client: client);

    await expectLater(
      service.sendChatMessage(
        history: [
          ChatMessage(id: '1', content: 'Hello', role: MessageRole.user),
        ],
      ),
      throwsA(isA<OpenRouterException>().having(
        (error) => error.message,
        'message',
        'The AI service is busy.',
      )),
    );
    service.dispose();
  });
}
