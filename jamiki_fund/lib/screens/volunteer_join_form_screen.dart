import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../providers/project_provider.dart';
import '../services/project_service.dart';
import '../theme/app_theme.dart';
import '../models/project.dart';

class VolunteerJoinFormScreen extends StatefulWidget {
  final String projectId;
  final Project? project;

  const VolunteerJoinFormScreen({super.key, required this.projectId, this.project});

  @override
  State<VolunteerJoinFormScreen> createState() => _VolunteerJoinFormScreenState();
}

class _VolunteerJoinFormScreenState extends State<VolunteerJoinFormScreen> {
  final ProjectService _projectService = ProjectService();
  final _formKey = GlobalKey<FormState>();

  bool _isLoading = false;

  final TextEditingController _nameController = TextEditingController();
  final TextEditingController _phoneController = TextEditingController();
  final TextEditingController _emailController = TextEditingController();
  final TextEditingController _skillsController = TextEditingController();
  final TextEditingController _motivationController = TextEditingController();
  final TextEditingController _availabilityController = TextEditingController();

  @override
  void initState() {
    super.initState();
    _loadProjectInfo();
    _prefillUserData();
  }

  Future<void> _loadProjectInfo() async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null) return;

    // Если проект уже передан, не загружаем снова
    if (widget.project != null) return;

    try {
      await _projectService.getProject(widget.projectId);
      if (mounted) {
        setState(() {
          // Проект загружен
        });
      }
    } catch (e) {
      // Игнорируем ошибки загрузки
    }
  }

  void _prefillUserData() {
    final authProvider = context.read<AuthProvider>();
    if (authProvider.isAuthenticated && authProvider.user != null) {
      _nameController.text = authProvider.user!.name;
    }
  }

  String _getVolunteerTypeLabel(String type) {
    final labels = {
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
    };
    return labels[type] ?? type;
  }

  Future<void> _submitForm() async {
    if (!_formKey.currentState!.validate()) return;

    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null || authProvider.user == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    setState(() => _isLoading = true);

    try {
      await _projectService.joinProject(
        widget.projectId,
        authProvider.user!.id,
        phone: _phoneController.text.trim().isEmpty ? null : _phoneController.text.trim(),
        email: _emailController.text.trim().isEmpty ? null : _emailController.text.trim(),
        skills: _skillsController.text.trim().isEmpty ? null : _skillsController.text.trim(),
        motivation: _motivationController.text.trim().isEmpty ? null : _motivationController.text.trim(),
        availability: _availabilityController.text.trim().isEmpty ? null : _availabilityController.text.trim(),
      );

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Вы успешно присоединились к проекту! Организатор свяжется с вами.'),
            backgroundColor: Colors.green,
          ),
        );

        // Обновляем проект в провайдере
        context.read<ProjectProvider>().loadProject(widget.projectId);

        Navigator.pop(context, true);
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text('Ошибка: $e'),
            backgroundColor: Colors.red,
          ),
        );
      }
    } finally {
      if (mounted) {
        setState(() => _isLoading = false);
      }
    }
  }

  @override
  void dispose() {
    _nameController.dispose();
    _phoneController.dispose();
    _emailController.dispose();
    _skillsController.dispose();
    _motivationController.dispose();
    _availabilityController.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final project = widget.project;
    final projectTitle = project?.title ?? 'Загрузка...';
    final maxVolunteers = project?.maxVolunteers ?? 0;
    final volunteersCount = project?.volunteersCount ?? 0;
    final volunteerType = project?.volunteerType ?? 'general';
    final requirements = project?.requirements ?? '';
    final deadline = project?.deadline;
    final isFull = volunteersCount >= maxVolunteers;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Анкета волонтера'),
        automaticallyImplyLeading: false,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: _isLoading && project == null
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(24),
              child: Form(
                key: _formKey,
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.stretch,
                  children: [
                    // Project Info Card
                    Card(
                      child: Padding(
                        padding: const EdgeInsets.all(20),
                        child: Column(
                          crossAxisAlignment: CrossAxisAlignment.start,
                          children: [
                            Text(
                              projectTitle,
                              style: const TextStyle(
                                fontSize: 24,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            const SizedBox(height: 16),
                            Row(
                              children: [
                                Icon(Icons.volunteer_activism, color: Colors.green[700], size: 20),
                                const SizedBox(width: 8),
                                Text(
                                  _getVolunteerTypeLabel(volunteerType),
                                  style: TextStyle(
                                    fontSize: 16,
                                    color: Colors.green[700],
                                    fontWeight: FontWeight.w500,
                                  ),
                                ),
                              ],
                            ),
                            const SizedBox(height: 12),
                            Row(
                              children: [
                                Icon(Icons.people, color: Colors.grey[600], size: 20),
                                const SizedBox(width: 8),
                                Text(
                                  '$volunteersCount / $maxVolunteers волонтеров',
                                  style: TextStyle(fontSize: 16, color: Colors.grey[600]),
                                ),
                              ],
                            ),
                            const SizedBox(height: 8),
                            LinearProgressIndicator(
                              value: maxVolunteers > 0 ? volunteersCount / maxVolunteers : 0,
                              minHeight: 8,
                              backgroundColor: Colors.grey[200],
                              valueColor: AlwaysStoppedAnimation<Color>(Colors.green[700]!),
                            ),
                            if (deadline != null) ...[
                              const SizedBox(height: 12),
                              Row(
                                children: [
                                  Icon(Icons.calendar_today, color: Colors.grey[600], size: 20),
                                  const SizedBox(width: 8),
                                  Text(
                                    'Набор до: ${deadline.day}.${deadline.month}.${deadline.year}',
                                    style: TextStyle(fontSize: 14, color: Colors.grey[600]),
                                  ),
                                ],
                              ),
                            ],
                          ],
                        ),
                      ),
                    ),

                    const SizedBox(height: 24),

                    // Requirements
                    if (requirements.isNotEmpty) ...[
                      Card(
                        child: Padding(
                          padding: const EdgeInsets.all(16),
                          child: Column(
                            crossAxisAlignment: CrossAxisAlignment.start,
                            children: [
                              Text(
                                'Требования к волонтерам',
                                style: const TextStyle(
                                  fontSize: 18,
                                  fontWeight: FontWeight.bold,
                                ),
                              ),
                              const SizedBox(height: 8),
                              Text(
                                requirements,
                                style: const TextStyle(fontSize: 16),
                              ),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(height: 24),
                    ],

                    // Form Fields
                    Text(
                      'Ваши данные',
                      style: const TextStyle(
                        fontSize: 20,
                        fontWeight: FontWeight.bold,
                      ),
                    ),
                    const SizedBox(height: 16),

                    // Name (read-only from profile)
                    TextFormField(
                      controller: _nameController,
                      decoration: InputDecoration(
                        labelText: 'Ваше имя *',
                        prefixIcon: const Icon(Icons.person),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                        filled: true,
                        fillColor: Colors.grey[50],
                      ),
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Введите ваше имя';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    // Phone
                    TextFormField(
                      controller: _phoneController,
                      decoration: InputDecoration(
                        labelText: 'Телефон для связи *',
                        prefixIcon: const Icon(Icons.phone),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                        hintText: '+7 (XXX) XXX-XX-XX',
                      ),
                      keyboardType: TextInputType.phone,
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Введите номер телефона';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    // Email
                    TextFormField(
                      controller: _emailController,
                      decoration: InputDecoration(
                        labelText: 'Email *',
                        prefixIcon: const Icon(Icons.email),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                        hintText: 'example@email.com',
                      ),
                      keyboardType: TextInputType.emailAddress,
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Введите email';
                        }
                        if (!value.contains('@') || !value.contains('.')) {
                          return 'Введите корректный email';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    // Skills
                    TextFormField(
                      controller: _skillsController,
                      decoration: InputDecoration(
                        labelText: 'Ваши навыки и опыт *',
                        prefixIcon: const Icon(Icons.psychology),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                        hintText: 'Например: опыт работы с детьми, водительские права, медицинское образование...',
                      ),
                      maxLines: 3,
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Расскажите о своих навыках и опыте';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    // Motivation
                    TextFormField(
                      controller: _motivationController,
                      decoration: InputDecoration(
                        labelText: 'Почему вы хотите помочь? *',
                        prefixIcon: const Icon(Icons.favorite),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                        hintText: 'Расскажите о своей мотивации...',
                      ),
                      maxLines: 3,
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Напишите о своей мотивации';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 16),

                    // Availability
                    TextFormField(
                      controller: _availabilityController,
                      decoration: InputDecoration(
                        labelText: 'Ваша доступность (дни/часы) *',
                        prefixIcon: const Icon(Icons.access_time),
                        border: OutlineInputBorder(borderRadius: BorderRadius.circular(12)),
                        hintText: 'Например: будни с 18:00, выходные с 10:00...',
                      ),
                      maxLines: 2,
                      validator: (value) {
                        if (value == null || value.trim().isEmpty) {
                          return 'Укажите вашу доступность';
                        }
                        return null;
                      },
                    ),

                    const SizedBox(height: 32),

                    // Submit Button
                    AppTheme.gradientButton(
                      onPressed: _isLoading || isFull ? null : _submitForm,
                      child: _isLoading
                          ? const SizedBox(
                              height: 24,
                              width: 24,
                              child: CircularProgressIndicator(
                                strokeWidth: 2,
                                valueColor: AlwaysStoppedAnimation<Color>(Colors.white),
                              ),
                            )
                          : const Text(
                              'Отправить заявку',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.w600,
                                color: Colors.white,
                              ),
                            ),
                    ),

                    const SizedBox(height: 16),

                    if (isFull)
                      Container(
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        decoration: BoxDecoration(
                          color: Colors.grey[100],
                          borderRadius: BorderRadius.circular(12),
                          border: Border.all(color: Colors.grey[300]!),
                        ),
                        child: const Center(
                          child: Text(
                            'Набор волонтеров завершён',
                            style: TextStyle(
                              fontSize: 16,
                              fontWeight: FontWeight.w600,
                              color: Colors.grey,
                            ),
                          ),
                        ),
                      ),

                    const SizedBox(height: 16),

                    Text(
                      'После отправки заявки организатор проекта свяжется с вами по указанным контактам.',
                      textAlign: TextAlign.center,
                      style: TextStyle(
                        fontSize: 14,
                        color: Colors.grey[600],
                      ),
                    ),
                  ],
                ),
              ),
            ),
    );
  }
}