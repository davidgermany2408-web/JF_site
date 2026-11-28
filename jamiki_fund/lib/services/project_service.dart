import 'package:dio/dio.dart';
import 'dart:io';
import '../config/env.dart';
import '../models/project.dart';
import '../utils/api_error_helper.dart';

class ProjectService {
  final Dio _dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));

  Future<List<Project>> getProjects({int skip = 0, int limit = 100}) async {
    try {
      final response = await _dio.get(
        '/api/v1/projects',
        queryParameters: {'skip': skip, 'limit': limit},
      );
      final List<dynamic> data = response.data as List<dynamic>;
      return data.map((json) => Project.fromJson(json as Map<String, dynamic>)).toList();
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Project> getProject(String projectId) async {
    try {
      final response = await _dio.get('/api/v1/projects/$projectId');
      return Project.fromJson(response.data as Map<String, dynamic>);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<String> uploadImage(File imageFile) async {
    try {
      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          imageFile.path,
          filename: imageFile.path.split('/').last,
        ),
      });

      final response = await _dio.post(
        '/api/v1/upload/image',
        data: formData,
        options: Options(
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        ),
      );
      final url = response.data['url'] as String;
      // Ensure the URL is absolute if it's relative
      if (url.startsWith('/uploads')) {
        return '${Env.apiBaseUrl}$url';
      }
      return url;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<String> uploadVideo(File videoFile) async {
    try {
      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(
          videoFile.path,
          filename: videoFile.path.split('/').last,
        ),
      });

      final response = await _dio.post(
        '/api/v1/upload/video',
        data: formData,
        options: Options(
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        ),
      );
      final url = response.data['url'] as String;
      // Ensure the URL is absolute if it's relative
      if (url.startsWith('/uploads')) {
        return '${Env.apiBaseUrl}$url';
      }
      return url;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Project> createProject(Map<String, dynamic> projectData) async {
    try {
      final response = await _dio.post(
        '/api/v1/projects',
        data: projectData,
      );
      return Project.fromJson(response.data as Map<String, dynamic>);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Project> updateProject(String projectId, String token, Map<String, dynamic> patch) async {
    try {
      final response = await _dio.put(
        '/api/v1/projects/$projectId',
        queryParameters: {'token': token},
        data: patch,
      );
      return Project.fromJson(response.data as Map<String, dynamic>);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<List<Project>> getMyProjects(String token) async {
    try {
      final response = await _dio.get(
        '/api/v1/projects/mine',
        queryParameters: {'token': token},
        options: Options(
          validateStatus: (status) => status! < 500,
        ),
      );
      if (response.statusCode == 200) {
        final List<dynamic> data = response.data as List<dynamic>;
        return data.map((json) => Project.fromJson(json as Map<String, dynamic>)).toList();
      } else {
        throw Exception('Ошибка загрузки проектов: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> likeProject(String projectId, String userId) async {
    try {
      await _dio.post(
        '/api/v1/projects/$projectId/like',
        queryParameters: {'user_id': userId},
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> unlikeProject(String projectId, String userId) async {
    try {
      await _dio.delete(
        '/api/v1/projects/$projectId/like',
        queryParameters: {'user_id': userId},
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<bool> toggleFavorite(String projectId, String token) async {
    try {
      final response = await _dio.post(
        '/api/v1/projects/$projectId/favorite',
        queryParameters: {'token': token},
      );
      return response.data['is_favorite'] as bool;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<bool> isFavorite(String projectId, String token) async {
    try {
      final response = await _dio.get(
        '/api/v1/projects/$projectId/favorite',
        queryParameters: {'token': token},
      );
      return response.data['is_favorite'] as bool;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<List<Project>> getFavorites(String token) async {
    try {
      final response = await _dio.get(
        '/api/v1/favorites',
        queryParameters: {'token': token},
      );
      final List<dynamic> data = response.data as List<dynamic>;
      return data.map((json) => Project.fromJson(json as Map<String, dynamic>)).toList();
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  // === Методы для волонтерского участия ===

  Future<void> joinProject(String projectId, String userId, {
    String? phone,
    String? email,
    String? skills,
    String? motivation,
    String? availability,
  }) async {
    try {
      await _dio.post(
        '/api/v1/projects/$projectId/join',
        data: {
          'user_id': userId,
          'volunteer_phone': phone,
          'volunteer_email': email,
          'volunteer_skills': skills,
          'volunteer_motivation': motivation,
          'volunteer_availability': availability,
        },
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> leaveProject(String projectId, String userId) async {
    try {
      await _dio.delete(
        '/api/v1/projects/$projectId/join',
        queryParameters: {'user_id': userId},
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<bool> isVolunteer(String projectId, String userId) async {
    try {
      final response = await _dio.get(
        '/api/v1/projects/$projectId/volunteer/$userId',
      );
      return response.data['is_volunteer'] as bool;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<List<Map<String, dynamic>>> getProjectVolunteers(String projectId) async {
    try {
      final response = await _dio.get('/api/v1/projects/$projectId/volunteers');
      final List<dynamic> data = response.data as List<dynamic>;
      return data.map((json) => json as Map<String, dynamic>).toList();
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Map<String, dynamic>?> getVolunteerParticipation(String projectId, String userId) async {
    try {
      final response = await _dio.get('/api/v1/projects/$projectId/volunteers');
      final List<dynamic> data = response.data as List<dynamic>;
      for (var item in data) {
        if (item['user_id'] == userId) {
          return item as Map<String, dynamic>;
        }
      }
      return null;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<List<Map<String, dynamic>>> getUserVolunteerProjects(String userId) async {
    try {
      final response = await _dio.get('/api/v1/volunteer/$userId/projects');
      final List<dynamic> data = response.data as List<dynamic>;
      return List<Map<String, dynamic>>.from(data);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> deleteProject(String projectId, String token) async {
    try {
      await _dio.delete(
        '/api/v1/admin/projects/$projectId',
        options: Options(headers: {'Authorization': 'Bearer $token'}),
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}