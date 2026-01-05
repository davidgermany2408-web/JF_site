import 'package:flutter/foundation.dart';
import '../models/comment.dart';
import '../services/comment_service.dart';

class CommentProvider with ChangeNotifier {
  final CommentService _commentService = CommentService();
  List<Comment> _comments = [];
  bool _isLoading = false;
  String? _error;

  List<Comment> get comments => _comments;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> loadComments(String projectId) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _comments = await _commentService.getComments(projectId);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> addComment({
    required String projectId,
    required String userId,
    required String userName,
    required String content,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final comment = await _commentService.createComment(
        projectId: projectId,
        userId: userId,
        userName: userName,
        content: content,
      );
      _comments.add(comment);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}




