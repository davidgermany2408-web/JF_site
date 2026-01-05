import 'package:flutter/foundation.dart';
import '../models/project.dart';
import '../services/project_service.dart';
import '../providers/auth_provider.dart';

class FavoriteProvider with ChangeNotifier {
  final ProjectService _projectService = ProjectService();
  List<Project> _favorites = [];
  Set<String> _favoriteIds = {}; // Для быстрой проверки
  bool _isLoading = false;
  String? _error;

  List<Project> get favorites => _favorites;
  bool get isLoading => _isLoading;
  String? get error => _error;
  
  bool isFavorite(String projectId) {
    return _favoriteIds.contains(projectId);
  }

  Future<void> loadFavorites(String token) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _favorites = await _projectService.getFavorites(token);
      _favoriteIds = _favorites.map((p) => p.id).toSet();
      _error = null;
    } catch (e) {
      _error = e.toString();
      _favorites = [];
      _favoriteIds = {};
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> toggleFavorite(String projectId, String token) async {
    try {
      final isFavorite = await _projectService.toggleFavorite(projectId, token);
      
      if (isFavorite) {
        // Добавляем в избранное
        if (!_favoriteIds.contains(projectId)) {
          // Загружаем проект для добавления в список
          try {
            final project = await _projectService.getProject(projectId);
            _favorites.insert(0, project);
            _favoriteIds.add(projectId);
          } catch (e) {
            // Если не удалось загрузить проект, просто добавляем ID
            _favoriteIds.add(projectId);
          }
        }
      } else {
        // Удаляем из избранного
        _favorites.removeWhere((p) => p.id == projectId);
        _favoriteIds.remove(projectId);
      }
      
      notifyListeners();
      return isFavorite;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      rethrow;
    }
  }

  Future<void> checkFavorite(String projectId, String token) async {
    try {
      final isFavorite = await _projectService.isFavorite(projectId, token);
      if (isFavorite) {
        _favoriteIds.add(projectId);
      } else {
        _favoriteIds.remove(projectId);
      }
      notifyListeners();
    } catch (e) {
      // Игнорируем ошибки при проверке
    }
  }

  void clear() {
    _favorites = [];
    _favoriteIds = {};
    _error = null;
    notifyListeners();
  }
}

