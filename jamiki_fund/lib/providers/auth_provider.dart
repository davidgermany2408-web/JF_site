import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../models/user.dart';
import '../services/auth_service.dart';
import '../services/push_notification_service.dart';

class AuthProvider with ChangeNotifier {
  final AuthService _authService = AuthService();
  final FlutterSecureStorage _secureStorage = const FlutterSecureStorage(
    aOptions: AndroidOptions(
      encryptedSharedPreferences: true,
    ),
    iOptions: IOSOptions(
      accessibility: KeychainAccessibility.first_unlock_this_device,
    ),
  );
  
  User? _user;
  String? _token;
  bool _isLoading = false;

  User? get user => _user;
  String? get token => _token;
  // Считаем авторизованным, если есть токен (проверка пользователя идет в фоне)
  bool get isAuthenticated => _token != null && _token!.isNotEmpty;
  bool get isLoading => _isLoading;

  void updateUser(User user) {
    _user = user;
    notifyListeners();
  }

  AuthProvider() {
    _loadToken();
  }

  Future<void> _loadToken() async {
    _isLoading = true;
    notifyListeners();
    
    try {
      _token = await _secureStorage.read(key: 'auth_token');
      if (_token != null && _token!.isNotEmpty) {
        // Если токен есть, проверяем сессию быстро (с таймаутом)
        // Если проверка успешна - показываем MainScreen, иначе WelcomeScreen
        await _verifyTokenInBackground(_token!);
      } else {
        _isLoading = false;
        notifyListeners();
      }
    } catch (e) {
      // Ошибка чтения из secure storage
      _token = null;
      _user = null;
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> _verifyTokenInBackground(String token) async {
    try {
      final sessionData = await _authService.checkSession(token);
      if (sessionData['user'] != null) {
        _user = User.fromJson(sessionData['user'] as Map<String, dynamic>);
        try {
          // Sync FCM token also for users restored from secure storage.
          await PushNotificationService.instance.syncTokenWithBackend(token);
        } catch (e) {
          debugPrint('Push token sync on auto-login failed: $e');
        }
        _isLoading = false;
        notifyListeners();
      } else {
        // Если пользователь не найден, очищаем токен
        _token = null;
        _user = null;
        await _secureStorage.delete(key: 'auth_token');
        _isLoading = false;
        notifyListeners();
      }
    } catch (e) {
      // Если сессия недействительна или сервер недоступен, удаляем токен
      _token = null;
      _user = null;
      await _secureStorage.delete(key: 'auth_token');
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> register({
    required String email,
    required String name,
    required String password,
  }) async {
    _isLoading = true;
    notifyListeners();

    try {
      // Backend register только создает пользователя, не возвращает токен
      await _authService.register(
        email: email,
        name: name,
        password: password,
      );
      
      // После регистрации автоматически логиним пользователя
      await login(email: email, password: password);
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> login({
    required String email,
    required String password,
  }) async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await _authService.login(
        email: email,
        password: password,
      );

      _token = response['token'] as String?;
      if (response['user'] != null) {
        _user = User.fromJson(response['user'] as Map<String, dynamic>);
    }

      if (_token != null) {
        // Сохраняем токен в безопасное хранилище
        await _secureStorage.write(key: 'auth_token', value: _token!);
        try {
          await PushNotificationService.instance.syncTokenWithBackend(_token!);
        } catch (_) {
          // Push setup is non-critical for login flow.
        }
      }

      notifyListeners();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> logout() async {
    if (_token != null) {
    try {
        try {
          await PushNotificationService.instance.unregisterTokenFromBackend(_token!);
        } catch (_) {
          // Ignore push unregister failures.
        }
        await _authService.logout(_token!);
    } catch (e) {
        // Ignore logout errors
      }
    }

    // Удаляем токен из безопасного хранилища и из памяти
    await _secureStorage.delete(key: 'auth_token');
    _token = null;
    _user = null;

    notifyListeners();
  }

  Future<Map<String, dynamic>> forgotPassword(String email) async {
    _isLoading = true;
    notifyListeners();

    try {
      final response = await _authService.forgotPassword(email);
      return response;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> resetPassword({
    required String email,
    required String resetToken,
    required String newPassword,
  }) async {
    _isLoading = true;
    notifyListeners();

    try {
      await _authService.resetPassword(
        email: email,
        resetToken: resetToken,
        newPassword: newPassword,
      );
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}
