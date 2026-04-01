import 'package:dio/dio.dart';

class ApiErrorHelper {
  static String getErrorMessage(dynamic error) {
    if (error == null) return 'Произошла неизвестная ошибка';
    
    if (error is DioException) {
      switch (error.type) {
        case DioExceptionType.connectionTimeout:
        case DioExceptionType.sendTimeout:
        case DioExceptionType.receiveTimeout:
          return 'Время ожидания истекло. Проверьте подключение к интернету';
        
        case DioExceptionType.badResponse:
          final statusCode = error.response?.statusCode;
          final responseMessage = _extractResponseMessage(error.response?.data);
          if (responseMessage != null && responseMessage.isNotEmpty) {
            return responseMessage;
          }
          if (statusCode == 401) {
            return 'Неверный email или пароль';
          } else if (statusCode == 403) {
            return 'Доступ запрещен';
          } else if (statusCode == 404) {
            return 'Ресурс не найден';
          } else if (statusCode == 500) {
            return 'Ошибка сервера';
          } else if (statusCode != null) {
            return 'Ошибка сервера: $statusCode';
          }
          return 'Ошибка сервера';
        
        case DioExceptionType.cancel:
          return 'Запрос отменен';
        
        case DioExceptionType.connectionError:
          return 'Проблема с подключением к серверу. Проверьте, что сервер запущен и доступен';
        
        case DioExceptionType.unknown:
        default:
          final message = error.message?.toString() ?? error.toString();
          if (message.contains('SocketException') || message.contains('Network is unreachable')) {
            return 'Проблема с подключением к серверу. Проверьте подключение к интернету';
          }
          return message;
      }
    }
    
    final errorString = error.toString().toLowerCase();
    
    if (errorString.contains('network') || errorString.contains('connection') || errorString.contains('socket')) {
      return 'Проблема с подключением к серверу. Проверьте, что сервер запущен';
    }
    
    if (errorString.contains('timeout')) {
      return 'Время ожидания истекло';
    }
    
    if (errorString.contains('401') || errorString.contains('unauthorized')) {
      return 'Неверный email или пароль';
    }
    
    if (errorString.contains('403') || errorString.contains('forbidden')) {
      return 'Доступ запрещен';
    }
    
    if (errorString.contains('404') || errorString.contains('not found')) {
      return 'Ресурс не найден';
    }
    
    if (errorString.contains('500') || errorString.contains('server')) {
      return 'Ошибка сервера';
    }
    
    return error.toString();
  }

  static String? _extractResponseMessage(dynamic data) {
    if (data is Map<String, dynamic>) {
      final detail = data['detail'];
      if (detail is String && detail.isNotEmpty) {
        return detail;
      }

      final errors = data['errors'];
      if (errors is List && errors.isNotEmpty) {
        final firstError = errors.first;
        if (firstError is Map<String, dynamic>) {
          final message = firstError['msg'];
          if (message is String && message.isNotEmpty) {
            return message;
          }
        }
      }
    }

    return null;
  }
}