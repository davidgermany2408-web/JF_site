import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:image_picker/image_picker.dart';
import 'dart:io';
import '../providers/auth_provider.dart';
import '../providers/project_provider.dart';
import '../services/project_service.dart';
import '../theme/app_theme.dart';
import 'main_screen.dart'; // для kBottomNavHeight

class CreateProjectScreen extends StatefulWidget {
  const CreateProjectScreen({super.key});

  @override
  State<CreateProjectScreen> createState() => _CreateProjectScreenState();
}

class _CreateProjectScreenState extends State<CreateProjectScreen> {
  final _formKey = GlobalKey<FormState>();
  final _titleController = TextEditingController();
  final _descriptionController = TextEditingController();
  final _maxVolunteersController = TextEditingController();
  final _requirementsController = TextEditingController();
  String _category = 'general';
  String _volunteerType = 'general';
  bool _isLoading = false;
  DateTime? _selectedDeadline;
  File? _selectedVideo;
  List<File> _selectedImages = [];
  final ProjectService _projectService = ProjectService();

  final List<String> _categories = [
    'general',
    'technology',
    'art',
    'music',
    'sports',
    'education',
    'health',
    'environment',
    'social',
  ];

  final Map<String, String> _categoryLabels = {
    'general': 'Общее',
    'technology': 'Технологии',
    'art': 'Искусство',
    'music': 'Музыка',
    'sports': 'Спорт',
    'education': 'Образование',
    'health': 'Здоровье',
    'environment': 'Экология',
    'social': 'Социальное',
  };

  final List<String> _volunteerTypes = [
    'general',
    'medical',
    'construction',
    'education',
    'environment',
    'animal_care',
    'elderly_care',
    'childcare',
    'disaster_relief',
    'community',
    'social',
  ];

  final Map<String, String> _volunteerTypeLabels = {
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
          _selectedImages = images.map((xfile) => File(xfile.path)).toList();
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

  Future<void> _pickVideo() async {
    try {
      final ImagePicker picker = ImagePicker();
      final XFile? video = await picker.pickVideo(
        source: ImageSource.gallery,
        maxDuration: const Duration(minutes: 10),
      );

      if (video != null) {
        setState(() {
          _selectedVideo = File(video.path);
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

  Future<void> _selectDeadline() async {
    final DateTime? picked = await showDatePicker(
      context: context,
      initialDate: DateTime.now().add(const Duration(days: 30)),
      firstDate: DateTime.now(),
      lastDate: DateTime.now().add(const Duration(days: 365)),
      helpText: 'Выберите дату окончания набора волонтеров',
    );

    if (picked != null) {
      final TimeOfDay? time = await showTimePicker(
        context: context,
        initialTime: TimeOfDay.now(),
      );

      if (time != null) {
        setState(() {
          _selectedDeadline = DateTime(
            picked.year,
            picked.month,
            picked.day,
            time.hour,
            time.minute,
          );
        });
      } else {
        setState(() {
          _selectedDeadline = DateTime(
            picked.year,
            picked.month,
            picked.day,
            23,
            59,
          );
        });
      }
    }
  }

  Future<void> _createProject() async {
    if (!_formKey.currentState!.validate()) return;

    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.user == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    setState(() => _isLoading = true);

    try {
      final maxVolunteers = int.tryParse(_maxVolunteersController.text);
      if (maxVolunteers == null || maxVolunteers <= 0) {
        throw Exception('Введите корректное количество волонтеров');
      }

      // Загружаем изображения
      List<String> imageUrls = [];
      if (_selectedImages.isNotEmpty) {
        for (var imageFile in _selectedImages) {
          final url = await _projectService.uploadImage(imageFile);
          imageUrls.add(url);
        }
      }

      // Загружаем видео
      String? videoUrl;
      if (_selectedVideo != null) {
        videoUrl = await _projectService.uploadVideo(_selectedVideo!);
      }

      final projectData = {
        'title': _titleController.text.trim(),
        'description': _descriptionController.text.trim(),
        'max_volunteers': maxVolunteers,
        'volunteer_type': _volunteerType,
        'requirements': _requirementsController.text.trim().isNotEmpty
            ? _requirementsController.text.trim()
            : null,
        'category': _category,
        'creator_id': authProvider.user!.id,
        'creator_name': authProvider.user!.name,
        'creator_avatar': authProvider.user!.avatarUrl,
        if (imageUrls.isNotEmpty) 'image_urls': imageUrls,
        if (videoUrl != null) 'video_url': videoUrl,
        if (_selectedDeadline != null) 'deadline': _selectedDeadline!.toIso8601String(),
      };

      await context.read<ProjectProvider>().createProject(projectData);

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('Проект создан!')),
        );
                // Очищаем форму вместо перенаправления
                _titleController.clear();
                _descriptionController.clear();
                _maxVolunteersController.clear();
                _requirementsController.clear();
                _volunteerType = 'general';
                _selectedDeadline = null;
                _selectedVideo = null;
                _selectedImages.clear();
                setState(() {});
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка: $e')),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        automaticallyImplyLeading: false,
        title: const Text('Создать волонтерский проект'),
      ),
      body: SafeArea(
        child: SingleChildScrollView(
          padding: EdgeInsets.only(
            left: 24,
            right: 24,
            top: 24,
            bottom: kBottomNavHeight + kBottomNavBottomMargin + MediaQuery.of(context).padding.bottom + 24 + MediaQuery.of(context).viewInsets.bottom,
          ),
          child: Form(
          key: _formKey,
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.stretch,
            children: [
              TextFormField(
                controller: _titleController,
                decoration: InputDecoration(
                  labelText: 'Название проекта',
                  border: const OutlineInputBorder(),
                  helperText: 'Максимум 100 символов',
                  counterText: '${_titleController.text.length}/100',
                ),
                maxLength: 100,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Введите название';
                  }
                  if (value.length > 100) {
                    return 'Название не должно превышать 100 символов';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),
              TextFormField(
                controller: _descriptionController,
                maxLines: 5,
                decoration: InputDecoration(
                  labelText: 'Описание',
                  border: const OutlineInputBorder(),
                  helperText: 'Максимум 2000 символов',
                  counterText: '${_descriptionController.text.length}/2000',
                ),
                maxLength: 2000,
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Введите описание';
                  }
                  if (value.length > 2000) {
                    return 'Описание не должно превышать 2000 символов';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),
              DropdownButtonFormField<String>(
                value: _volunteerType,
                decoration: const InputDecoration(
                  labelText: 'Тип волонтерства',
                  border: OutlineInputBorder(),
                  helperText: 'Выберите категорию волонтерской работы',
                ),
                items: _volunteerTypes.map((type) {
                  return DropdownMenuItem(
                    value: type,
                    child: Text(_volunteerTypeLabels[type] ?? type),
                  );
                }).toList(),
                onChanged: (value) {
                  if (value != null) {
                    setState(() => _volunteerType = value);
                  }
                },
              ),
              const SizedBox(height: 16),
              TextFormField(
                controller: _maxVolunteersController,
                keyboardType: TextInputType.number,
                decoration: const InputDecoration(
                  labelText: 'Максимальное количество волонтеров',
                  border: OutlineInputBorder(),
                  suffixText: 'чел.',
                  helperText: 'Минимум: 1, Максимум: 1000',
                ),
                validator: (value) {
                  if (value == null || value.isEmpty) {
                    return 'Введите количество волонтеров';
                  }
                  final count = int.tryParse(value);
                  if (count == null || count <= 0) {
                    return 'Введите корректное число';
                  }
                  if (count < 1) {
                    return 'Минимум 1 волонтер';
                  }
                  if (count > 1000) {
                    return 'Максимум 1000 волонтеров';
                  }
                  return null;
                },
              ),
              const SizedBox(height: 16),
              DropdownButtonFormField<String>(
                value: _category,
                decoration: const InputDecoration(
                  labelText: 'Категория проекта',
                  border: OutlineInputBorder(),
                ),
                items: _categories.map((category) {
                  return DropdownMenuItem(
                    value: category,
                    child: Text(_categoryLabels[category] ?? category),
                  );
                }).toList(),
                onChanged: (value) {
                  if (value != null) {
                    setState(() => _category = value);
                  }
                },
              ),
              const SizedBox(height: 16),
              // Требования к волонтерам
              TextFormField(
                controller: _requirementsController,
                maxLines: 3,
                decoration: InputDecoration(
                  labelText: 'Требования к волонтерам (необязательно)',
                  border: const OutlineInputBorder(),
                  helperText: 'Навыки, опыт, возраст и т.д. Максимум 1000 символов',
                  counterText: '${_requirementsController.text.length}/1000',
                ),
                maxLength: 1000,
              ),
              const SizedBox(height: 16),
              // Дата окончания набора
              InkWell(
                onTap: _selectDeadline,
                child: InputDecorator(
                  decoration: const InputDecoration(
                    labelText: 'Дата окончания набора волонтеров',
                    border: OutlineInputBorder(),
                    suffixIcon: Icon(Icons.calendar_today),
                  ),
                  child: Text(
                    _selectedDeadline != null
                        ? '${_selectedDeadline!.day}.${_selectedDeadline!.month}.${_selectedDeadline!.year} ${_selectedDeadline!.hour}:${_selectedDeadline!.minute.toString().padLeft(2, '0')}'
                        : 'Выберите дату',
                    style: TextStyle(
                      color: _selectedDeadline != null ? Colors.black : Colors.grey,
                    ),
                  ),
                ),
              ),
              const SizedBox(height: 16),
              // Изображения
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _pickImages,
                      icon: const Icon(Icons.image),
                      label: const Text('Добавить изображения'),
                    ),
                  ),
                ],
              ),
              if (_selectedImages.isNotEmpty) ...[
                const SizedBox(height: 8),
                SizedBox(
                  height: 100,
                  child: ListView.builder(
                    scrollDirection: Axis.horizontal,
                    itemCount: _selectedImages.length,
                    itemBuilder: (context, index) {
                      return Padding(
                        padding: const EdgeInsets.only(right: 8),
                        child: Stack(
                          children: [
                            ClipRRect(
                              borderRadius: BorderRadius.circular(8),
                              child: Image.file(
                                _selectedImages[index],
                                width: 100,
                                height: 100,
                                fit: BoxFit.cover,
                              ),
                            ),
                            Positioned(
                              top: 4,
                              right: 4,
                              child: GestureDetector(
                                onTap: () {
                                  setState(() {
                                    _selectedImages.removeAt(index);
                                  });
                                },
                                child: Container(
                                  padding: const EdgeInsets.all(4),
                                  decoration: const BoxDecoration(
                                    color: Colors.red,
                                    shape: BoxShape.circle,
                                  ),
                                  child: const Icon(
                                    Icons.close,
                                    color: Colors.white,
                                    size: 16,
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
              ],
              const SizedBox(height: 16),
              // Видео
              Row(
                children: [
                  Expanded(
                    child: OutlinedButton.icon(
                      onPressed: _pickVideo,
                      icon: const Icon(Icons.video_library),
                      label: Text(_selectedVideo != null ? 'Видео выбрано' : 'Добавить видео'),
                    ),
                  ),
                ],
              ),
              if (_selectedVideo != null) ...[
                const SizedBox(height: 8),
                Row(
                  children: [
                    Expanded(
                      child: Chip(
                        label: Text(_selectedVideo!.path.split('/').last),
                        onDeleted: () {
                          setState(() {
                            _selectedVideo = null;
                          });
                        },
                      ),
                    ),
                  ],
                ),
              ],
              const SizedBox(height: 32),
              IgnorePointer(
                ignoring: _isLoading,
                child: Opacity(
                  opacity: _isLoading ? 0.6 : 1.0,
                  child: AppTheme.gradientButton(
                    onPressed: _createProject,
                    child: _isLoading
                        ? const SizedBox(
                            height: 20,
                            width: 20,
                            child: CircularProgressIndicator(
                              strokeWidth: 2,
                              valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                            ),
                          )
                        : const Text(
                            'Создать волонтерский проект',
                            style: TextStyle(
                              fontSize: 18,
                              fontWeight: FontWeight.w600,
                              color: Colors.white,
                            ),
                          ),
                  ),
                ),
              ),
            ],
          ),
        ),
        ),
      ),
    );
  }
}