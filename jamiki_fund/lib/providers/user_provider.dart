import 'package:flutter/foundation.dart';
import 'dart:io';
import '../models/user.dart';
import '../services/user_service.dart';

class UserProvider with ChangeNotifier {
  final UserService _userService = UserService();
  User? _currentUser;
  List<User> _users = [];
  bool _isLoading = false;
  String? _error;

  User? get currentUser => _currentUser;
  List<User> get users => _users;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> loadProfile(String token) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _currentUser = await _userService.getProfile(token);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> updateProfile({
    required String token,
    String? name,
    String? avatarUrl,
    String? bio,
    String? phone,
    File? avatarFile,
  }) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      String? finalAvatarUrl = avatarUrl;
      
      // Если передан файл, загружаем его
      if (avatarFile != null) {
        finalAvatarUrl = await _userService.uploadImage(avatarFile);
      }

      _currentUser = await _userService.updateProfile(
        token: token,
        name: name,
        avatarUrl: finalAvatarUrl,
        bio: bio,
        phone: phone,
      );
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> deleteAccount(String token) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      await _userService.deleteAccount(token);
      _currentUser = null;
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> loadUsers() async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _users = await _userService.getUsers();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  void setCurrentUser(User? user) {
    _currentUser = user;
    notifyListeners();
  }
}
