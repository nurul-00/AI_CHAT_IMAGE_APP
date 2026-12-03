import 'dart:async';
import 'dart:convert';
import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:uuid/uuid.dart';
import '../models/chat_message.dart';
import '../services/openrouter_service.dart';

class ChatProvider extends ChangeNotifier {
  static const _storageKey = 'chat_history_v1';
  static const _maxContextMessages = 40;
  final OpenRouterService _service;
  final _uuid = const Uuid();
  final List<ChatMessage> _messages = [];
  late final Future<void> _historyReady;
  bool _isSending = false;
  bool _isLoadingHistory = true;
  String? _lastError;

  ChatProvider({OpenRouterService? service})
      : _service = service ?? OpenRouterService() {
    _historyReady = _loadHistory();
  }

  List<ChatMessage> get messages => List.unmodifiable(_messages);
  bool get isSending => _isSending;
  bool get isLoadingHistory => _isLoadingHistory;
  String? get lastError => _lastError;

  Future<void> _loadHistory() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final raw = prefs.getString(_storageKey);
      if (raw != null) {
        final list = jsonDecode(raw) as List<dynamic>;
        _messages.addAll(
          list.map((item) => ChatMessage.fromJson(item as Map<String, dynamic>)),
        );
      }
    } catch (_) {
      // Invalid local history should not prevent the app from opening.
    } finally {
      _isLoadingHistory = false;
      notifyListeners();
    }
  }

  Future<void> _saveHistory() async {
    try {
      final prefs = await SharedPreferences.getInstance();
      final raw = jsonEncode(_messages.map((message) => message.toJson()).toList());
      await prefs.setString(_storageKey, raw);
    } catch (_) {
      // Local persistence is best-effort; the current session remains usable.
    }
  }

  Future<void> sendMessage(String text) async {
    final trimmed = text.trim();
    if (trimmed.isEmpty || _isSending) return;
    await _historyReady;
    if (_isSending) return;

    _lastError = null;
    _messages.add(ChatMessage(
      id: _uuid.v4(),
      content: trimmed,
      role: MessageRole.user,
    ));
    _isSending = true;
    notifyListeners();
    await _saveHistory();

    try {
      final context = _messages
          .where((message) => !message.isError)
          .toList(growable: false);
      final recentContext = context.length > _maxContextMessages
          ? context.sublist(context.length - _maxContextMessages)
          : context;
      final reply = await _service.sendChatMessage(history: recentContext);
      _messages.add(ChatMessage(
        id: _uuid.v4(),
        content: reply,
        role: MessageRole.assistant,
      ));
    } on OpenRouterException catch (error) {
      _lastError = error.message;
      _messages.add(ChatMessage(
        id: _uuid.v4(),
        content: error.message,
        role: MessageRole.assistant,
        isError: true,
      ));
    } finally {
      _isSending = false;
      notifyListeners();
      await _saveHistory();
    }
  }

  Future<void> clearHistory() async {
    await _historyReady;
    _messages.clear();
    _lastError = null;
    notifyListeners();
    final prefs = await SharedPreferences.getInstance();
    await prefs.remove(_storageKey);
  }

  @override
  void dispose() {
    _service.dispose();
    super.dispose();
  }
}
