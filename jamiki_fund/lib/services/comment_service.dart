import 'package:dio/dio.dart';
import '../config/env.dart';
import '../models/comment.dart';
import '../utils/api_error_helper.dart';

class CommentService {
  final Dio _dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));

  Future<List<Comment>> getComments(String projectId) async {
    try {
      final response = await _dio.get('/api/v1/projects/$projectId/comments');
      final List<dynamic> data = response.data as List<dynamic>;
      return data.map((json) => Comment.fromJson(json as Map<String, dynamic>)).toList();
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Comment> addComment({
    required String projectId,
    required String userId,
    required String userName,
    required String content,
    String? token,
  }) async {
    try {
      final queryParams = <String, dynamic>{};
      if (token != null) {
        queryParams['token'] = token;
      }

      final response = await _dio.post(
        '/api/v1/projects/$projectId/comments',
        queryParameters: queryParams,
        data: {
          'user_id': userId,
          'user_name': userName,
          'content': content,
        },
      );
      return Comment.fromJson(response.data as Map<String, dynamic>);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}



