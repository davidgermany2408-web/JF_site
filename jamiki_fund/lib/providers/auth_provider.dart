import 'package:flutter/foundation.dart';
import 'package:flutter_secure_storage/flutter_secure_storage.dart';
import '../models/user.dart';
import '../services/auth_service.dart';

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
  bool get isAuthenticated => _token != null && _user != null;
  bool get isLoading => _isLoading;

  void updateUser(User user) {
    _user = user;
    notifyListeners();
  }

  AuthProvider() {
    _loadToken();
  }

  Future<void> _loadToken() async {
    try {
      _token = await _secureStorage.read(key: 'auth_token');
      if (_token != null) {
        try {
          final sessionData = await _authService.checkSession(_token!);
          if (sessionData['user'] != null) {
            _user = User.fromJson(sessionData['user'] as Map<String, dynamic>);
            notifyListeners();
          } else {
            // Если пользователь не найден, очищаем токен
            _token = null;
            await _secureStorage.delete(key: 'auth_token');
          }
        } catch (e) {
          // Если сессия недействительна, удаляем токен
          _token = null;
          _user = null;
          await _secureStorage.delete(key: 'auth_token');
        }
      }
    } catch (e) {
      // Ошибка чтения из secure storage
      _token = null;
      _user = null;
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
}

