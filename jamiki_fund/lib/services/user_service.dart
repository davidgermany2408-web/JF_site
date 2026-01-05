import 'package:dio/dio.dart';
import 'dart:io';
import '../config/env.dart';
import '../models/user.dart';
import '../utils/api_error_helper.dart';

class UserService {
  final Dio _dio = Dio(BaseOptions(
    baseUrl: Env.apiBaseUrl,
    connectTimeout: const Duration(seconds: 30),
    receiveTimeout: const Duration(seconds: 30),
    sendTimeout: const Duration(seconds: 30),
    headers: {
      'Content-Type': 'application/json',
      'Accept': 'application/json',
    },
  ));

  Future<User> getProfile(String token) async {
    try {
      final response = await _dio.get(
        '/api/v1/users/profile',
        queryParameters: {'token': token},
      );
      return User.fromJson(response.data as Map<String, dynamic>);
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
      // Если URL начинается с /, добавляем базовый URL
      if (url.startsWith('/')) {
        return '${Env.apiBaseUrl}$url';
      }
      return url;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<User> updateProfile({
    required String token,
    String? name,
    String? avatarUrl,
    String? bio,
    String? phone,
  }) async {
    try {
      final data = <String, dynamic>{};
      if (name != null) data['name'] = name;
      if (avatarUrl != null) data['avatar_url'] = avatarUrl;
      if (bio != null) data['bio'] = bio;
      if (phone != null) data['phone'] = phone;

      final response = await _dio.put(
        '/api/v1/users/profile',
        queryParameters: {'token': token},
        data: data,
      );
      return User.fromJson(response.data as Map<String, dynamic>);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> deleteAccount(String token) async {
    try {
      await _dio.delete(
        '/api/v1/users/profile',
        queryParameters: {'token': token},
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<List<User>> getUsers() async {
    try {
      final response = await _dio.get('/api/v1/users');
      final List<dynamic> data = response.data as List<dynamic>;
      return data.map((json) => User.fromJson(json as Map<String, dynamic>)).toList();
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}
