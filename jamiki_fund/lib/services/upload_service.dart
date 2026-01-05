import 'package:dio/dio.dart';
import 'dart:io';
import '../config/env.dart';
import '../utils/api_error_helper.dart';

class UploadService {
  final Dio _dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));

  Future<String> uploadImage(File imageFile) async {
    try {
      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(imageFile.path),
      });
      final response = await _dio.post(
        '/api/v1/upload/image',
        data: formData,
      );
      return response.data['url'] as String;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }

  Future<String> uploadVideo(File videoFile) async {
    try {
      final formData = FormData.fromMap({
        'file': await MultipartFile.fromFile(videoFile.path),
      });
      final response = await _dio.post(
        '/api/v1/upload/video',
        data: formData,
      );
      return response.data['url'] as String;
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}




