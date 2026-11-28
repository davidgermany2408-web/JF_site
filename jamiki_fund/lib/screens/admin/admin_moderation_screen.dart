import 'dart:io';
import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:image_picker/image_picker.dart';
import '../../providers/auth_provider.dart';
import '../../models/project.dart';
import '../../services/project_service.dart';

class AdminModerationScreen extends StatefulWidget {
  const AdminModerationScreen({super.key});

  @override
  State<AdminModerationScreen> createState() => _AdminModerationScreenState();
}

class _AdminModerationScreenState extends State<AdminModerationScreen> {
  final ProjectService _projectService = ProjectService();
  List<Project> _pendingProjects = [];
  List<Project> _approvedProjects = [];
  List<Project> _rejectedProjects = [];
  bool _isLoading = false;
  String? _error;

  @override
  void initState() {
    super.initState();
    _loadProjects();
  }

  Future<void> _loadProjects() async {
    setState(() {
      _isLoading = true;
      _error = null;
    });

    try {
      final projects = await _projectService.getProjects(skip: 0, limit: 100);

      setState(() {
        _pendingProjects = projects.where((p) => p.moderationStatus == 'pending').toList();
        _approvedProjects = projects.where((p) => p.moderationStatus == 'approved' && p.isPublished).toList();
        _rejectedProjects = projects.where((p) => p.moderationStatus == 'rejected').toList();
        _isLoading = false;
      });
    } catch (e) {
      setState(() {
        _error = e.toString();
        _isLoading = false;
      });
    }
  }

  Future<void> _approveProject(Project project) async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Одобрить проект?'),
        content: Text('Проект "${project.title}" будет опубликован и виден всем пользователям.'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Отмена'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            child: const Text('Одобрить'),
          ),
        ],
      ),
    );

    if (confirm == true) {
      setState(() => _isLoading = true);
      try {
        await _updateProjectModeration(
          project.id,
          'approved',
          'Проект одобрен админом.'
        );
        await _loadProjects();
      } catch (e) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Ошибка: $e')),
          );
        }
      }
      setState(() => _isLoading = false);
    }
  }

  Future<void> _rejectProject(Project project) async {
    final reasonController = TextEditingController();
    final result = await showDialog<String>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Отклонить проект?'),
        content: Column(
          mainAxisSize: MainAxisSize.min,
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            const Text('Причина отклонения:'),
            const SizedBox(height: 8),
            TextField(
              controller: reasonController,
              maxLines: 3,
              decoration: const InputDecoration(
                hintText: 'Введите причину отклонения...',
                border: OutlineInputBorder(),
              ),
            ),
          ],
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, null),
            child: const Text('Отмена'),
          ),
          ElevatedButton(
            onPressed: () {
              final text = reasonController.text.trim();
              Navigator.pop(context, text.isEmpty ? null : text);
            },
            child: const Text('Отклонить'),
          ),
        ],
      ),
    );

    if (result != null) {
      setState(() => _isLoading = true);
      try {
        await _updateProjectModeration(
          project.id,
          'rejected',
          result,
        );
        await _loadProjects();
      } catch (e) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Ошибка: $e')),
          );
        }
      }
      setState(() => _isLoading = false);
    }
  }

  Future<void> _deleteProject(Project project) async {
    final confirm = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Удалить проект?'),
        content: Text(
          'Проект "${project.title}" будет безвозвратно удален. Это действие нельзя отменить.',
        ),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Отмена'),
          ),
          ElevatedButton(
            onPressed: () => Navigator.pop(context, true),
            style: ElevatedButton.styleFrom(backgroundColor: Colors.red),
            child: const Text('Удалить', style: TextStyle(color: Colors.white)),
          ),
        ],
      ),
    );

    if (confirm == true) {
      setState(() => _isLoading = true);
      try {
        final authProvider = context.read<AuthProvider>();
        if (!authProvider.isAuthenticated || authProvider.token == null) {
          throw Exception('Необходима авторизация');
        }

        await _projectService.deleteProject(project.id, authProvider.token!);
        await _loadProjects();

        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            const SnackBar(content: Text('Проект удален')),
          );
        }
      } catch (e) {
        if (mounted) {
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(content: Text('Ошибка: $e')),
          );
        }
      }
      setState(() => _isLoading = false);
    }
  }

  Future<void> _updateProjectModeration(String projectId, String status, String? notes) async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null) {
      throw Exception('Необходима авторизация');
    }

    final patch = {
      'moderation_status': status,
      'is_published': status == 'approved',
    };

    if (notes != null && notes.isNotEmpty) {
      patch['moderation_notes'] = notes;
    }

    await _projectService.updateProject(projectId, authProvider.token!, patch);
  }

  Future<void> _openEditDialog(Project project) async {
    final result = await _editProjectDialog(project);
    if (result == true && mounted) {
      await _loadProjects();
    }
  }

  Future<bool?> _editProjectDialog(Project project) async {
    return await showDialog<bool>(
      context: context,
      builder: (context) => EditProjectAdminDialog(project: project),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Админ-панель - Модерация'),
        actions: [
          IconButton(
            icon: const Icon(Icons.refresh),
            onPressed: _loadProjects,
            tooltip: 'Обновить',
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator())
          : _error != null
              ? Center(child: Text('Ошибка: $_error'))
              : SingleChildScrollView(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      _buildSection(
                        title: 'На модерации',
                        count: _pendingProjects.length,
                        projects: _pendingProjects,
                        onEdit: _openEditDialog,
                        onApprove: _approveProject,
                        onReject: _rejectProject,
                        onDelete: _deleteProject,
                      ),
                      const Divider(height: 32),
                      _buildSection(
                        title: 'Одобренные',
                        count: _approvedProjects.length,
                        projects: _approvedProjects,
                        onEdit: _openEditDialog,
                        onApprove: null,
                        onDelete: _deleteProject,
                      ),
                      const Divider(height: 32),
                      _buildSection(
                        title: 'Отклоненные',
                        count: _rejectedProjects.length,
                        projects: _rejectedProjects,
                        onEdit: _openEditDialog,
                        onApprove: null,
                        onDelete: _deleteProject,
                      ),
                    ],
                  ),
                ),
    );
  }

  Widget _buildSection({
    required String title,
    required int count,
    required List<Project> projects,
    required Future<void> Function(Project) onEdit,
    required Future<void> Function(Project)? onApprove,
    Future<void> Function(Project)? onReject,
    required Future<void> Function(Project) onDelete,
  }) {
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Row(
          children: [
            Text(
              '$title',
              style: Theme.of(context).textTheme.titleLarge?.copyWith(
                fontWeight: FontWeight.bold,
              ),
            ),
            const SizedBox(width: 8),
            Container(
              padding: const EdgeInsets.symmetric(horizontal: 8, vertical: 2),
              decoration: BoxDecoration(
                color: count > 0 ? Colors.blue[100] : Colors.grey[200],
                borderRadius: BorderRadius.circular(12),
              ),
              child: Text(
                '$count',
                style: TextStyle(
                  color: count > 0 ? Colors.blue[900] : Colors.grey[700],
                  fontWeight: FontWeight.bold,
                ),
              ),
            ),
          ],
        ),
        const SizedBox(height: 12),
        if (projects.isEmpty)
          Container(
            padding: const EdgeInsets.all(16),
            decoration: BoxDecoration(
              color: Colors.grey[100],
              borderRadius: BorderRadius.circular(8),
            ),
            child: Text(
              'Нет проектов',
              style: TextStyle(color: Colors.grey[600]),
            ),
          ),
        ...projects.take(5).map((project) => Card(
              margin: const EdgeInsets.only(bottom: 8),
              child: ListTile(
                leading: CircleAvatar(
                  child: Icon(
                    categoryIcons[project.category] ?? Icons.folder,
                    color: Colors.blue[700],
                  ),
                ),
                title: Text(
                  project.title,
                  maxLines: 1,
                  overflow: TextOverflow.ellipsis,
                ),
                subtitle: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    if (project.moderationNotes != null)
                      Text(
                        '📝 ${project.moderationNotes}',
                        maxLines: 1,
                        overflow: TextOverflow.ellipsis,
                        style: TextStyle(
                          color: Colors.grey[600],
                          fontSize: 12,
                        ),
                      ),
                    Text(
                      '${project.volunteersCount}/${project.maxVolunteers} волонтеров',
                      style: TextStyle(color: Colors.grey[500], fontSize: 12),
                    ),
                  ],
                ),
                trailing: Row(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    IconButton(
                      icon: const Icon(Icons.edit, size: 20),
                      onPressed: () => onEdit(project),
                      tooltip: 'Редактировать',
                      color: Colors.blue,
                    ),
                    if (onApprove != null && project.moderationStatus == 'pending')
                      IconButton(
                        icon: const Icon(Icons.check_circle, size: 20),
                        onPressed: () => onApprove(project),
                        tooltip: 'Одобрить',
                        color: Colors.green,
                      ),
                    if (onReject != null && project.moderationStatus == 'pending')
                      IconButton(
                        icon: const Icon(Icons.cancel, size: 20),
                        onPressed: () => onReject(project),
                        tooltip: 'Отклонить',
                        color: Colors.red,
                      ),
                    // Кнопка удаления для всех проектов (не только pending)
                    IconButton(
                      icon: const Icon(Icons.delete, size: 20),
                      onPressed: () => onDelete(project),
                      tooltip: 'Удалить',
                      color: Colors.red,
                    ),
                  ],
                ),
              ),
            )),
        if (projects.length > 5)
          TextButton(
            onPressed: () {
              // Полный список в будущем
              ScaffoldMessenger.of(context).showSnackBar(
                const SnackBar(content: Text('Показывать все проекты...')),
              );
            },
            child: Text('Показать еще ${projects.length - 5}'),
          ),
        const SizedBox(height: 16),
      ],
    );
  }

  static final Map<String, IconData> categoryIcons = {
    'medical': Icons.local_hospital,
    'elderly': Icons.accessibility_new,
    'social': Icons.volunteer_activism,
    'environment': Icons.eco,
    'children': Icons.child_care,
    'animals': Icons.pets,
    'general': Icons.fastfood,
    'education': Icons.school,
    'health': Icons.medical_services,
    'technology': Icons.computer,
    'art': Icons.palette,
    'music': Icons.music_note,
    'sports': Icons.track_changes,
  };
}

class EditProjectAdminDialog extends StatefulWidget {
  final Project project;

  const EditProjectAdminDialog({super.key, required this.project});

  @override
  State<EditProjectAdminDialog> createState() => _EditProjectAdminDialogState();
}

class _EditProjectAdminDialogState extends State<EditProjectAdminDialog> {
  final _formKey = GlobalKey<FormState>();
  final ProjectService _projectService = ProjectService();
  late TextEditingController _titleController;
  late TextEditingController _descriptionController;
  late TextEditingController _maxVolunteersController;
  String _category = 'general';
  String _volunteerType = 'general';
  late TextEditingController _requirementsController;
  DateTime? _deadline;
  String? _videoUrl;
  File? _selectedVideoFile;
  List<String> _selectedImages = [];
  List<File> _selectedImageFiles = [];
  bool _isSaving = false;
  bool _isUploading = false;

  final List<String> _categories = const [
    'general',
    'technology',
    'art',
    'music',
    'sports',
    'education',
    'health',
    'environment',
  ];

  final Map<String, String> _categoryLabels = const {
    'general': 'Общее',
    'technology': 'Технологии',
    'art': 'Искусство',
    'music': 'Музыка',
    'sports': 'Спорт',
    'education': 'Образование',
    'health': 'Здоровье',
    'environment': 'Экология',
  };

  final Map<String, String> _volunteerTypeLabels = const {
    'general': 'Общее волонтерство',
    'medical': 'Медицинское',
    'construction': 'Строительство/Ремонт',
    'education': 'Образование/Обучение',
    'environment': 'Экология/Природа',
    'animal_care': 'Забота о животных',
    'elderly_care': 'Забота о пожилых',
    'childcare': 'Работа с детьми',
    'disaster_relief': 'Помощь при ЧС',
    'community': 'Общественная работа',
    'social': 'Социальное волонтерство',
  };

  @override
  void initState() {
    super.initState();
    _titleController = TextEditingController(text: widget.project.title);
    _descriptionController = TextEditingController(text: widget.project.description);
    _maxVolunteersController = TextEditingController(text: widget.project.maxVolunteers.toString());
    _category = widget.project.category;
    _volunteerType = widget.project.volunteerType;
    _requirementsController = TextEditingController(text: widget.project.requirements ?? '');
    _deadline = widget.project.deadline;
    _videoUrl = widget.project.videoUrl;
    _selectedImages = widget.project.imageUrls?.toList() ?? [];
    _selectedImageFiles = [];
    _selectedVideoFile = null;
  }

  @override
  void dispose() {
    _titleController.dispose();
    _descriptionController.dispose();
    _maxVolunteersController.dispose();
    _requirementsController.dispose();
    super.dispose();
  }

  Future<void> _pickImages() async {
    try {
      final ImagePicker picker = ImagePicker();
      final List<XFile> images = await picker.pickMultiImage(
        maxWidth: 1200,
        maxHeight: 1200,
        imageQuality: 85,
      );

      if (images.isNotEmpty) {
        setState(() {
          for (var image in images) {
            _selectedImageFiles.add(File(image.path));
          }
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка при выборе изображений: $e')),
        );
      }
    }
  }

  void _removeImage(int index) {
    setState(() {
      if (index < _selectedImageFiles.length) {
        _selectedImageFiles.removeAt(index);
      } else {
        _selectedImages.removeAt(index - _selectedImageFiles.length);
      }
    });
  }

  Future<void> _pickVideo() async {
    try {
      final ImagePicker picker = ImagePicker();
      final XFile? video = await picker.pickVideo(
        source: ImageSource.gallery,
        maxDuration: const Duration(minutes: 10),
      );

      if (video != null) {
        setState(() {
          _selectedVideoFile = File(video.path);
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка при выборе видео: $e')),
        );
      }
    }
  }

  void _removeVideo() {
    setState(() {
      _selectedVideoFile = null;
    });
  }

  Future<void> _pickVideoUrl() async {
    final videoUrl = await showDialog<String>(
      context: context,
      builder: (context) {
        final controller = TextEditingController(text: _videoUrl ?? '');
        return AlertDialog(
          title: const Text('Загрузка видео'),
          content: Column(
            mainAxisSize: MainAxisSize.min,
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              const Text('Введите URL видео (YouTube или прямая ссылка):'),
              const SizedBox(height: 8),
              TextField(
                controller: controller,
                decoration: const InputDecoration(
                  hintText: 'https://www.youtube.com/watch?v=...',
                  border: OutlineInputBorder(),
                ),
              ),
              const SizedBox(height: 8),
              const Text('Или', style: TextStyle(fontWeight: FontWeight.bold)),
              const SizedBox(height: 8),
              TextButton.icon(
                onPressed: () async {
                  // Копировать ссылку на YouTube
                  final url = controller.text;
                  if (url.contains('youtube.com') || url.contains('youtu.be')) {
                    try {
                      // Пример: https://www.youtube.com/watch?v=5QqRHFuPX5s
                      final trimmed = url;
                      Navigator.pop(context, trimmed);
                    } catch (e) {
                      if (mounted) {
                        ScaffoldMessenger.of(context).showSnackBar(
                          SnackBar(content: Text('Ошибка: $e')),
                        );
                      }
                    }
                  } else {
                    Navigator.pop(context, controller.text);
                  }
                },
                icon: const Icon(Icons.link),
                label: const Text('Скопировать YouTube ссылку'),
              ),
            ],
          ),
          actions: [
            TextButton(
              onPressed: () => Navigator.pop(context, null),
              child: const Text('Отмена'),
            ),
            ElevatedButton(
              onPressed: () => Navigator.pop(context, controller.text.trim()),
              child: const Text('OK'),
            ),
          ],
        );
      },
    );

    if (videoUrl != null && videoUrl.isNotEmpty) {
      setState(() => _videoUrl = videoUrl);
    }
  }

  Future<void> _save() async {
    if (!_formKey.currentState!.validate()) return;

    setState(() => _isSaving = true);

    try {
      final authProvider = context.read<AuthProvider>();
      if (!authProvider.isAuthenticated || authProvider.token == null) {
        throw Exception('Необходима авторизация');
      }

      final maxVolunteers = int.tryParse(_maxVolunteersController.text);
      if (maxVolunteers == null || maxVolunteers <= 0) {
        throw Exception('Введите корректное количество волонтеров');
      }

      // Список изменений для кэширования
      final List<String> changedFields = [];

      if (_titleController.text.trim() != widget.project.title) {
        changedFields.add('title');
      }
      if (_descriptionController.text.trim() != widget.project.description) {
        changedFields.add('description');
      }
      if (_category != widget.project.category) {
        changedFields.add('category');
      }
      if (_volunteerType != widget.project.volunteerType) {
        changedFields.add('volunteer_type');
      }
      if (_requirementsController.text.trim() != (widget.project.requirements ?? '')) {
        changedFields.add('requirements');
      }
      if (_deadline?.toIso8601String() != widget.project.deadline?.toIso8601String()) {
        changedFields.add('deadline');
      }

      // Upload new images if selected
      List<String> imageUrls = List.from(_selectedImages);
      if (_selectedImageFiles.isNotEmpty) {
        setState(() => _isUploading = true);
        for (var imageFile in _selectedImageFiles) {
          try {
            final url = await _projectService.uploadImage(imageFile);
            imageUrls.add(url);
          } catch (e) {
            throw Exception('Ошибка загрузки изображения: $e');
          }
        }
        setState(() => _isUploading = false);
        changedFields.add('image_urls');
      } else if (_selectedImages.length != (widget.project.imageUrls?.length ?? 0) ||
          (_selectedImages.isNotEmpty && _selectedImages.toString() !=
              (widget.project.imageUrls?.toList().toString() ?? '.'))) {
        changedFields.add('image_urls');
      }

      // Upload new video if selected
      String? videoUrl = _videoUrl;
      if (_selectedVideoFile != null) {
        setState(() => _isUploading = true);
        try {
          videoUrl = await _projectService.uploadVideo(_selectedVideoFile!);
        } catch (e) {
          throw Exception('Ошибка загрузки видео: $e');
        }
        setState(() => _isUploading = false);
        changedFields.add('video_url');
      } else if (videoUrl != widget.project.videoUrl) {
        changedFields.add('video_url');
      }

      if (changedFields.isEmpty) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Нет изменений')),
        );
        Navigator.pop(context);
        return;
      }

      final patch = <String, dynamic>{
        'title': _titleController.text.trim(),
        'description': _descriptionController.text.trim(),
        'max_volunteers': maxVolunteers,
        'category': _category,
        'volunteer_type': _volunteerType,
        'requirements': _requirementsController.text.trim().isEmpty
            ? null
            : _requirementsController.text.trim(),
        'video_url': videoUrl,
        'image_urls': imageUrls.isEmpty ? null : imageUrls,
        'deadline': _deadline?.toIso8601String(),
      };

      await _projectService.updateProject(widget.project.id, authProvider.token!, patch);

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Проект обновлён')),
        );
        Navigator.pop(context, true);
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка: $e')),
        );
      }
    } finally {
      if (mounted) setState(() => _isSaving = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return AlertDialog(
      title: Row(
        children: [
          const Icon(Icons.edit, color: Colors.blue),
          const SizedBox(width: 8),
          const Text('Редактировать проект'),
        ],
      ),
      content: SizedBox(
        width: 600,
        child: Form(
          key: _formKey,
          child: SingleChildScrollView(
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.stretch,
              mainAxisSize: MainAxisSize.min,
              children: [
                TextFormField(
                  controller: _titleController,
                  decoration: const InputDecoration(
                    labelText: 'Название проекта',
                    border: OutlineInputBorder(),
                  ),
                  maxLength: 100,
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) return 'Введите название';
                    if (value.trim().length > 100) return 'Название не должно превышать 100 символов';
                    return null;
                  },
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _descriptionController,
                  decoration: const InputDecoration(
                    labelText: 'Описание',
                    border: OutlineInputBorder(),
                  ),
                  maxLines: 4,
                  maxLength: 2000,
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) return 'Введите описание';
                    if (value.trim().length > 2000) return 'Описание не должно превышать 2000 символов';
                    return null;
                  },
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  value: _volunteerType,
                  decoration: const InputDecoration(
                    labelText: 'Тип волонтерства',
                    border: OutlineInputBorder(),
                  ),
                  items: _volunteerTypeLabels.entries
                      .map((e) => DropdownMenuItem<String>(
                            value: e.key,
                            child: Text(e.value),
                          ))
                      .toList(),
                  onChanged: (v) => setState(() => _volunteerType = v ?? _volunteerType),
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _maxVolunteersController,
                  keyboardType: TextInputType.number,
                  decoration: const InputDecoration(
                    labelText: 'Максимальное количество волонтеров',
                    border: OutlineInputBorder(),
                  ),
                  validator: (value) {
                    if (value == null || value.trim().isEmpty) return 'Введите количество';
                    final n = int.tryParse(value);
                    if (n == null || n <= 0) return 'Введите корректное число';
                    return null;
                  },
                ),
                const SizedBox(height: 12),
                DropdownButtonFormField<String>(
                  value: _category,
                  decoration: const InputDecoration(
                    labelText: 'Категория',
                    border: OutlineInputBorder(),
                  ),
                  items: _categories
                      .map((c) => DropdownMenuItem<String>(
                            value: c,
                            child: Text(_categoryLabels[c] ?? c),
                          ))
                      .toList(),
                  onChanged: (v) => setState(() => _category = v ?? _category),
                ),
                const SizedBox(height: 12),
                TextFormField(
                  controller: _requirementsController,
                  decoration: const InputDecoration(
                    labelText: 'Требования',
                    border: OutlineInputBorder(),
                  ),
                  maxLines: 3,
                  maxLength: 1000,
                ),
                const SizedBox(height: 12),
                InkWell(
                  onTap: () async {
                    DateTime? picked = await showDatePicker(
                      context: context,
                      initialDate: _deadline ?? DateTime.now(),
                      firstDate: DateTime.now(),
                      lastDate: DateTime.now().add(const Duration(days: 365 * 3)),
                    );
                    if (picked == null) return;

                    final TimeOfDay? time = await showTimePicker(
                      context: context,
                      initialTime: TimeOfDay.fromDateTime(_deadline ?? DateTime.now()),
                    );
                    if (time != null) {
                      setState(() => _deadline = DateTime(
                            picked.year,
                            picked.month,
                            picked.day,
                            time.hour,
                            time.minute,
                          ));
                    }
                  },
                  child: InputDecorator(
                    decoration: const InputDecoration(
                      labelText: 'Дата окончания набора',
                      border: OutlineInputBorder(),
                      suffixIcon: Icon(Icons.calendar_today),
                    ),
                    child: Text(
                      _deadline != null
                          ? '${_deadline!.day}.${_deadline!.month}.${_deadline!.year} ${_deadline!.hour}:${_deadline!.minute.toString().padLeft(2, '0')}'
                          : 'Без дедлайна',
                    ),
                  ),
                ),
                const SizedBox(height: 16),
                // Видео - выбор файла или URL
                Row(
                  children: [
                    Expanded(
                      child: ElevatedButton.icon(
                        onPressed: _pickVideo,
                        icon: const Icon(Icons.videocam),
                        label: Text(_selectedVideoFile != null
                            ? 'Видео выбрано'
                            : (_videoUrl != null ? 'Видео URL' : 'Добавить видео из галереи')),
                      ),
                    ),
                    const SizedBox(width: 8),
                    Expanded(
                      child: ElevatedButton.icon(
                        onPressed: _pickVideoUrl,
                        icon: const Icon(Icons.link),
                        label: const Text('Добавить видео URL'),
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 8),
                if (_selectedVideoFile != null) ...[
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.green[50],
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        const Expanded(
                          child: Text(
                            'Видео файл выбран (будет загружен при сохранении)',
                            style: TextStyle(fontSize: 12, color: Colors.green),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.close, size: 16),
                          onPressed: _removeVideo,
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 8),
                ],
                if (_videoUrl != null && _selectedVideoFile == null) ...[
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.blue[50],
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Expanded(
                          child: Text(
                            _videoUrl!,
                            style: const TextStyle(fontSize: 12),
                          ),
                        ),
                        IconButton(
                          icon: const Icon(Icons.close, size: 16),
                          onPressed: () => setState(() => _videoUrl = null),
                        ),
                      ],
                    ),
                  ),
                  const SizedBox(height: 8),
                ],
                // Изображения
                ElevatedButton.icon(
                  onPressed: _pickImages,
                  icon: const Icon(Icons.add_photo_alternate),
                  label: Text(_selectedImageFiles.isNotEmpty
                      ? 'Выбрано ${_selectedImageFiles.length} изображений'
                      : 'Добавить изображения из галереи'),
                ),
                const SizedBox(height: 8),
                if (_selectedImageFiles.isNotEmpty) ...[
                  SizedBox(
                    height: 90,
                    child: ListView.builder(
                      scrollDirection: Axis.horizontal,
                      itemCount: _selectedImageFiles.length,
                      itemBuilder: (context, index) {
                        return Padding(
                          padding: const EdgeInsets.only(right: 8),
                          child: Stack(
                            children: [
                              ClipRRect(
                                borderRadius: BorderRadius.circular(8),
                                child: Image.file(
                                  _selectedImageFiles[index],
                                  width: 80,
                                  height: 80,
                                  fit: BoxFit.cover,
                                ),
                              ),
                              Positioned(
                                top: 2,
                                right: 2,
                                child: GestureDetector(
                                  onTap: () => _removeImage(index),
                                  child: Container(
                                    padding: const EdgeInsets.all(2),
                                    decoration: const BoxDecoration(
                                      color: Colors.red,
                                      shape: BoxShape.circle,
                                    ),
                                    child: const Icon(
                                      Icons.close,
                                      color: Colors.white,
                                      size: 14,
                                    ),
                                  ),
                                ),
                              ),
                            ],
                          ),
                        );
                      },
                    ),
                  ),
                  const SizedBox(height: 8),
                ],
                if (_selectedImages.isNotEmpty) ...[
                  Text('Текущие изображения:', style: Theme.of(context).textTheme.bodySmall),
                  const SizedBox(height: 8),
                  SizedBox(
                    height: 90,
                    child: ListView.builder(
                      scrollDirection: Axis.horizontal,
                      itemCount: _selectedImages.length > 5 ? 5 : _selectedImages.length,
                      itemBuilder: (context, index) {
                        final url = _selectedImages[index];
                        return Padding(
                          padding: const EdgeInsets.only(right: 8),
                          child: Stack(
                            children: [
                              ClipRRect(
                                borderRadius: BorderRadius.circular(8),
                                child: Image.network(
                                  url,
                                  width: 80,
                                  height: 80,
                                  fit: BoxFit.cover,
                                  errorBuilder: (context, error, stackTrace) => Container(
                                    width: 80,
                                    height: 80,
                                    color: Colors.grey[200],
                                    child: const Icon(Icons.broken_image),
                                  ),
                                ),
                              ),
                              Positioned(
                                top: 2,
                                right: 2,
                                child: GestureDetector(
                                  onTap: () => _removeImage(_selectedImageFiles.length + index),
                                  child: Container(
                                    padding: const EdgeInsets.all(2),
                                    decoration: const BoxDecoration(
                                      color: Colors.red,
                                      shape: BoxShape.circle,
                                    ),
                                    child: const Icon(
                                      Icons.close,
                                      color: Colors.white,
                                      size: 14,
                                    ),
                                  ),
                                ),
                              ),
                            ],
                          ),
                        );
                      },
                    ),
                  ),
                  const SizedBox(height: 8),
                ],
                if (_isUploading)
                  const Center(
                    child: Padding(
                      padding: EdgeInsets.all(16),
                      child: CircularProgressIndicator(),
                    ),
                  ),
              ],
            ),
          ),
        ),
      ),
      actions: [
        TextButton(
          onPressed: _isSaving ? null : () => Navigator.pop(context),
          child: const Text('Отмена'),
        ),
        ElevatedButton(
          onPressed: _isSaving ? null : _save,
          child: _isSaving
              ? const SizedBox(
                  width: 18,
                  height: 18,
                  child: CircularProgressIndicator(strokeWidth: 2),
                )
              : const Text('Сохранить'),
        ),
      ],
    );
  }
}
