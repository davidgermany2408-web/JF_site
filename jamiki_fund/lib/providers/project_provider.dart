import 'package:flutter/foundation.dart';
import '../models/project.dart';
import '../services/project_service.dart';

class ProjectProvider with ChangeNotifier {
  final ProjectService _projectService = ProjectService();
  List<Project> _projects = [];
  List<Project> _myProjects = [];
  Project? _selectedProject;
  bool _isLoading = false;
  String? _error;
  DateTime? _lastMyProjectsLoadAt;

  List<Project> get projects => _projects;
  List<Project> get myProjects => _myProjects;
  Project? get selectedProject => _selectedProject;
  bool get isLoading => _isLoading;
  String? get error => _error;

  Future<void> loadProjects({int skip = 0, int limit = 100}) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _projects = await _projectService.getProjects(skip: skip, limit: limit);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> loadMyProjects(String token) async {
    // Prevent burst calls that can trigger backend rate limits (429).
    if (_isLoading) return;
    if (_lastMyProjectsLoadAt != null &&
        DateTime.now().difference(_lastMyProjectsLoadAt!).inMilliseconds < 1200) {
      return;
    }

    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _myProjects = await _projectService.getMyProjects(token);
      _lastMyProjectsLoadAt = DateTime.now();
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> loadProject(String projectId) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      _selectedProject = await _projectService.getProject(projectId);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> createProject(Map<String, dynamic> projectData) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final project = await _projectService.createProject(projectData);
      _projects.insert(0, project);
      _myProjects.insert(0, project);
      _error = null;
    } catch (e) {
      _error = e.toString();
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }

  Future<void> likeProject(String projectId, String userId) async {
    try {
      await _projectService.likeProject(projectId, userId);
      // Обновить проект в списке
      final index = _projects.indexWhere((p) => p.id == projectId);
      if (index != -1) {
        final project = _projects[index];
        _projects[index] = Project(
          id: project.id,
          title: project.title,
          description: project.description,
          maxVolunteers: project.maxVolunteers,
          volunteersCount: project.volunteersCount,
          volunteerType: project.volunteerType,
          requirements: project.requirements,
          category: project.category,
          videoUrl: project.videoUrl,
          imageUrls: project.imageUrls,
          creatorId: project.creatorId,
          creatorName: project.creatorName,
          creatorAvatar: project.creatorAvatar,
          isPublished: project.isPublished,
          moderationStatus: project.moderationStatus,
          moderationNotes: project.moderationNotes,
          likesCount: project.likesCount + 1,
          commentsCount: project.commentsCount,
          deadline: project.deadline,
          createdAt: project.createdAt,
          updatedAt: project.updatedAt,
        );
        notifyListeners();
      }
    } catch (e) {
      _error = e.toString();
      notifyListeners();
    }
  }

  Future<void> unlikeProject(String projectId, String userId) async {
    try {
      await _projectService.unlikeProject(projectId, userId);
      // Обновить проект в списке
      final index = _projects.indexWhere((p) => p.id == projectId);
      if (index != -1) {
        final project = _projects[index];
        _projects[index] = Project(
          id: project.id,
          title: project.title,
          description: project.description,
          maxVolunteers: project.maxVolunteers,
          volunteersCount: project.volunteersCount,
          volunteerType: project.volunteerType,
          requirements: project.requirements,
          category: project.category,
          videoUrl: project.videoUrl,
          imageUrls: project.imageUrls,
          creatorId: project.creatorId,
          creatorName: project.creatorName,
          creatorAvatar: project.creatorAvatar,
          isPublished: project.isPublished,
          moderationStatus: project.moderationStatus,
          moderationNotes: project.moderationNotes,
          likesCount: (project.likesCount - 1).clamp(0, double.infinity).toInt(),
          commentsCount: project.commentsCount,
          deadline: project.deadline,
          createdAt: project.createdAt,
          updatedAt: project.updatedAt,
        );
        notifyListeners();
      }
    } catch (e) {
      _error = e.toString();
      notifyListeners();
    }
  }

  Future<Project> updateProject(String projectId, String token, Map<String, dynamic> patch) async {
    _isLoading = true;
    _error = null;
    notifyListeners();

    try {
      final updated = await _projectService.updateProject(projectId, token, patch);

      // Update in myProjects
      final myIdx = _myProjects.indexWhere((p) => p.id == projectId);
      if (myIdx != -1) {
        _myProjects[myIdx] = updated;
      }

      // Update in projects list if present
      final idx = _projects.indexWhere((p) => p.id == projectId);
      if (idx != -1) {
        _projects[idx] = updated;
      }

      // Update selected project
      if (_selectedProject?.id == projectId) {
        _selectedProject = updated;
      }

      _error = null;
      return updated;
    } catch (e) {
      _error = e.toString();
      rethrow;
    } finally {
      _isLoading = false;
      notifyListeners();
    }
  }
}