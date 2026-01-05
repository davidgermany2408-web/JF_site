import 'package:dio/dio.dart';
import '../config/env.dart';
import '../models/donation.dart';
import '../utils/api_error_helper.dart';

class DonationService {
  final Dio _dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));

  Future<Donation> supportProject({
    required String projectId,
    required String userId,
    required double amount,
  }) async {
    try {
      final response = await _dio.post(
        '/api/v1/projects/$projectId/support',
        data: {
          'user_id': userId,
          'amount': amount,
        },
      );
      return Donation.fromJson(response.data as Map<String, dynamic>);
    } catch (e) {
      throw Exception(ApiErrorHelper.getErrorMessage(e));
    }
  }
}




