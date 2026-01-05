import 'package:flutter/foundation.dart';
import 'package:shared_preferences/shared_preferences.dart';
import '../models/user.dart';
import '../services/auth_service.dart';

class AuthProvider with ChangeNotifier {
  final AuthService _authService = AuthService();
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
    final prefs = await SharedPreferences.getInstance();
    _token = prefs.getString('token');
    if (_token != null) {
      try {
        final sessionData = await _authService.checkSession(_token!);
        if (sessionData['user'] != null) {
          _user = User.fromJson(sessionData['user'] as Map<String, dynamic>);
          notifyListeners();
        }
      } catch (e) {
        _token = null;
        await prefs.remove('token');
      }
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
        final prefs = await SharedPreferences.getInstance();
        await prefs.setString('token', _token!);
        
        // Загружаем проекты пользователя после входа
        // Используем Future.microtask чтобы не блокировать UI
        Future.microtask(() {
          // Это будет вызвано после того как виджеты обновятся
        });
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

    _token = null;
    _user = null;

    final prefs = await SharedPreferences.getInstance();
    await prefs.remove('token');

    notifyListeners();
  }
}

