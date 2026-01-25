import 'package:dio/dio.dart';
import '../config/env.dart';
import '../models/user.dart';
import '../utils/api_error_helper.dart';

class AuthService {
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

  Future<void> register({
    required String email,
    required String name,
    required String password,
  }) async {
    try {
      await _dio.post(
        '/api/v1/auth/register',
        data: {
          'email': email,
          'name': name,
          'password': password,
        },
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Map<String, dynamic>> login({
    required String email,
    required String password,
  }) async {
    try {
      final response = await _dio.post(
        '/api/v1/auth/login',
        data: {
          'email': email,
          'password': password,
        },
      );
      return response.data as Map<String, dynamic>;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Map<String, dynamic>> checkSession(String token) async {
    try {
      // Используем отдельный Dio с коротким таймаутом для быстрой проверки сессии
      final quickDio = Dio(BaseOptions(
        baseUrl: Env.apiBaseUrl,
        connectTimeout: const Duration(seconds: 5), // Короткий таймаут для быстрого запуска
        receiveTimeout: const Duration(seconds: 5),
        sendTimeout: const Duration(seconds: 5),
        headers: {
          'Content-Type': 'application/json',
          'Accept': 'application/json',
        },
      ));
      
      final response = await quickDio.get(
        '/api/v1/auth/session',
        queryParameters: {'token': token},
      );
      return response.data as Map<String, dynamic>;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> logout(String token) async {
    try {
      await _dio.post(
        '/api/v1/auth/logout',
        data: {'token': token},
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<Map<String, dynamic>> forgotPassword(String email) async {
    try {
      final response = await _dio.post(
        '/api/v1/auth/forgot-password',
        data: {'email': email},
      );
      return response.data as Map<String, dynamic>;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<void> resetPassword({
    required String email,
    required String resetToken,
    required String newPassword,
  }) async {
    try {
      await _dio.post(
        '/api/v1/auth/reset-password',
        data: {
          'email': email,
          'reset_token': resetToken,
          'new_password': newPassword,
        },
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}