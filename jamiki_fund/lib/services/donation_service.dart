import 'package:dio/dio.dart';
import '../config/env.dart';
import '../utils/api_error_helper.dart';

class DonationService {
  final Dio _dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));

  Future<void> supportProject({
    required String projectId,
    required String userId,
    required double amount,
    String? token,
  }) async {
    try {
      final queryParams = <String, dynamic>{};
      if (token != null) {
        queryParams['token'] = token;
      }

      await _dio.post(
        '/api/v1/projects/$projectId/support',
        queryParameters: queryParams,
        data: {
          'user_id': userId,
          'amount': amount,
        },
      );
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}



