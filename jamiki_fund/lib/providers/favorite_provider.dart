import 'package:flutter/foundation.dart';
import '../models/project.dart';
import '../services/project_service.dart';

class FavoriteProvider with ChangeNotifier {
  final ProjectService _projectService = ProjectService();
  List<Project> _favorites = [];
  bool _isLoading = false;
  String? _error;
  DateTime? _lastFavoritesLoadAt;

  List<Project> get favorites => _favorites;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> loadFavorites(String token) async {
    // Prevent duplicate rapid calls that can overload backend.
    if (_isLoading) return;
    if (_lastFavoritesLoadAt != null &&
        DateTime.now().difference(_lastFavoritesLoadAt!).inMilliseconds < 1200) {
      return;
    }

    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _favorites = await _projectService.getFavorites(token);
      _lastFavoritesLoadAt = DateTime.now();
      _error = null;
    } catch (e) {
      _error = e.toString();
      _favorites = [];
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<bool> toggleFavorite(String projectId, String token) async {
    try {
      final isFavorite = await _projectService.toggleFavorite(projectId, token);
      
      // Обновляем локальный список избранного
      final isCurrentlyFavorite = _favorites.any((p) => p.id == projectId);
      if (isFavorite && !isCurrentlyFavorite) {
        // Добавляем проект в избранное
        final project = await _projectService.getProject(projectId);
        _favorites.add(project);
      } else if (!isFavorite && isCurrentlyFavorite) {
        // Удаляем проект из избранного
        _favorites.removeWhere((p) => p.id == projectId);
      }
      
      notifyListeners();
      return isFavorite;
    } catch (e) {
      _error = e.toString();
      notifyListeners();
      rethrow;
    }
  }

  Future<bool> checkFavoriteStatus(String projectId, String token) async {
    try {
      return await _projectService.isFavorite(projectId, token);
    } catch (e) {
      return false;
    }
  }

  bool isFavorite(String projectId) {
    return _favorites.any((p) => p.id == projectId);
  }
}



