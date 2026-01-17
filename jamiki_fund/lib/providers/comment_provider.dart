import 'package:flutter/foundation.dart';
import '../models/comment.dart';
import '../services/comment_service.dart';

class CommentProvider with ChangeNotifier {
  final CommentService _commentService = CommentService();
  final Map<String, List<Comment>> _commentsByProject = {};
  final Map<String, bool> _isLoadingByProject = {};
  final Map<String, String?> _errorsByProject = {};

  List<Comment> getComments(String projectId) {
    return _commentsByProject[projectId] ?? [];
  }

  bool isLoadingForProject(String projectId) {
    return _isLoadingByProject[projectId] ?? false;
  }

  String? getError(String projectId) {
    return _errorsByProject[projectId];
  }

  List<Comment> getCommentsForProject(String projectId) {
    return _commentsByProject[projectId] ?? [];
  }

  List<Comment> get comments {
    // Возвращаем все комментарии из всех проектов
    final allComments = <Comment>[];
    for (final comments in _commentsByProject.values) {
      allComments.addAll(comments);
    }
    return allComments;
  }

  bool get isLoading {
    return _isLoadingByProject.values.any((loading) => loading);
  }

  String? get error {
    final errors = _errorsByProject.values.where((e) => e != null).toList();
    return errors.isNotEmpty ? errors.first : null;
  }

  Future<void> loadComments(String projectId) async {
    _isLoadingByProject[projectId] = true;
    _errorsByProject[projectId] = null;
    notifyListeners();

    try {
      final comments = await _commentService.getComments(projectId);
      _commentsByProject[projectId] = comments;
      _errorsByProject[projectId] = null;
    } catch (e) {
      _errorsByProject[projectId] = e.toString();
      _commentsByProject[projectId] = [];
    } finally {
      _isLoadingByProject[projectId] = false;
      notifyListeners();
    }
  }

  Future<void> addComment({
    required String projectId,
    required String userId,
    required String userName,
    required String content,
    String? token,
  }) async {
    _isLoadingByProject[projectId] = true;
    _errorsByProject[projectId] = null;
    notifyListeners();

    try {
      final comment = await _commentService.addComment(
        projectId: projectId,
        userId: userId,
        userName: userName,
        content: content,
        token: token,
      );
      
      // Добавляем комментарий в локальный список
      if (_commentsByProject[projectId] == null) {
        _commentsByProject[projectId] = [];
      }
      _commentsByProject[projectId]!.add(comment);
      _errorsByProject[projectId] = null;
    } catch (e) {
      _errorsByProject[projectId] = e.toString();
    } finally {
      _isLoadingByProject[projectId] = false;
      notifyListeners();
    }
  }
}



