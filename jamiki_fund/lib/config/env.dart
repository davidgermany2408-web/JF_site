import 'package:flutter_dotenv/flutter_dotenv.dart';
import 'package:flutter/foundation.dart';
import 'dart:io';

class Env {
  // Production defaults (если .env не подхватился в release APK)
  static const String _defaultProdApiBaseUrl = 'https://jamikifund-production.up.railway.app';
  static const String _defaultProdWsBaseUrl = 'wss://jamikifund-production.up.railway.app';

  static String get apiBaseUrl {
    final envUrl = dotenv.env['API_BASE_URL'];
    if (envUrl != null && envUrl.isNotEmpty) {
      return envUrl;
    }

    // В release по умолчанию идём в production (Railway),
    // чтобы установленный APK сразу работал без ручного .env.
    if (kReleaseMode) {
      return _defaultProdApiBaseUrl;
    }
    
    // Для Android используем 10.0.2.2 (эмулятор) или IP адрес компьютера (реальное устройство)
    // Для реального устройства создайте .env файл с IP адресом компьютера
    // Например: API_BASE_URL=http://192.168.1.100:8000
    if (Platform.isAndroid) {
      // По умолчанию используем 10.0.2.2 для эмулятора
      // Для реального устройства создайте .env файл с IP адресом
      return 'http://10.0.2.2:8000';
    }
    
    // Для других платформ используем localhost
    return 'http://localhost:8000';
  }
  
  static String get wsBaseUrl {
    final envUrl = dotenv.env['WS_BASE_URL'];
    if (envUrl != null && envUrl.isNotEmpty) {
      return envUrl;
    }

    if (kReleaseMode) {
      return _defaultProdWsBaseUrl;
    }
    
    if (Platform.isAndroid) {
      return 'ws://10.0.2.2:8000';
    }
    
    return 'ws://localhost:8000';
  }
  
  static Future<void> load() async {
    try {
      // Prefer non-dot file to avoid tooling/globalignore issues.
      // Fallback to ".env" for compatibility.
      try {
        await dotenv.load(fileName: 'env.local').timeout(
          const Duration(seconds: 2),
          onTimeout: () {
            print('Warning: env.local loading timeout, using default values');
          },
        );
        return;
      } catch (_) {
        // fallback below
      }

      await dotenv.load(fileName: '.env').timeout(
        const Duration(seconds: 2),
        onTimeout: () {
          print('Warning: .env file loading timeout, using default values');
        },
      );
    } catch (e) {
      // Если файл .env не найден, используем значения по умолчанию
      print('Warning: .env file not found, using default values');
    }
  }
}
