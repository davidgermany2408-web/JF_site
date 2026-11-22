import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import '../providers/auth_provider.dart';
import '../providers/project_provider.dart';
import '../services/project_service.dart';
import '../theme/app_theme.dart';
import '../models/project.dart';

class VolunteerJoinScreen extends StatefulWidget {
  final String projectId;

  const VolunteerJoinScreen({super.key, required this.projectId});

  @override
  State<VolunteerJoinScreen> createState() => _VolunteerJoinScreenState();
}

class _VolunteerJoinScreenState extends State<VolunteerJoinScreen> {
  final ProjectService _projectService = ProjectService();
  bool _isLoading = false;
  bool _isAlreadyVolunteer = false;
  Project? _project;

  @override
  void initState() {
    super.initState();
    _loadProjectInfo();
    _checkVolunteerStatus();
  }

  Future<void> _loadProjectInfo() async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null) return;

    try {
      final project = await _projectService.getProject(widget.projectId);
      if (mounted) {
        setState(() {
          _project = project;
        });
      }
    } catch (e) {
      // Игнорируем ошибки загрузки
    }
  }

  Future<void> _checkVolunteerStatus() async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null || authProvider.user == null) return;

    try {
      final isVolunteer = await _projectService.isVolunteer(widget.projectId, authProvider.user!.id);
      if (mounted) {
        setState(() {
          _isAlreadyVolunteer = isVolunteer;
        });
      }
    } catch (e) {
      // Игнорируем ошибки
    }
  }

  Future<void> _joinProject() async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null || authProvider.user == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    setState(() => _isLoading = true);

    try {
      await _projectService.joinProject(widget.projectId, authProvider.user!.id);

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Вы успешно присоединились к проекту!'),
            backgroundColor: Colors.green,
          ),
        );

        // Обновляем состояние
        setState(() {
          _isAlreadyVolunteer = true;
        });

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

  Future<void> _leaveProject() async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.token == null || authProvider.user == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    // Подтверждение
    final confirmed = await showDialog<bool>(
      context: context,
      builder: (context) => AlertDialog(
        title: const Text('Покинуть проект?'),
        content: const Text('Вы уверены, что хотите покинуть этот волонтерский проект?'),
        actions: [
          TextButton(
            onPressed: () => Navigator.pop(context, false),
            child: const Text('Отмена'),
          ),
          TextButton(
            onPressed: () => Navigator.pop(context, true),
            style: TextButton.styleFrom(foregroundColor: Colors.red),
            child: const Text('Покинуть'),
          ),
        ],
      ),
    );

    if (confirmed != true) return;

    setState(() => _isLoading = true);

    try {
      await _projectService.leaveProject(widget.projectId, authProvider.user!.id);

      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(
            content: Text('Вы покинули проект'),
            backgroundColor: Colors.orange,
          ),
        );

        setState(() {
          _isAlreadyVolunteer = false;
        });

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

  @override
  Widget build(BuildContext context) {
    final projectTitle = _project?.title ?? 'Загрузка...';
    final maxVolunteers = _project?.maxVolunteers ?? 0;
    final volunteersCount = _project?.volunteersCount ?? 0;
    final volunteerType = _project?.volunteerType ?? 'general';
    final requirements = _project?.requirements ?? '';
    final deadline = _project?.deadline;
    final isFull = volunteersCount >= maxVolunteers;

    return Scaffold(
      appBar: AppBar(
        title: const Text('Присоединиться к проекту'),
        automaticallyImplyLeading: false,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: _isLoading && _project == null
          ? const Center(child: CircularProgressIndicator())
          : SingleChildScrollView(
              padding: const EdgeInsets.all(24),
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
                                  'Набор до: ${deadline!.day}.${deadline!.month}.${deadline!.year}',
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

                  // Action Button
                  if (_isAlreadyVolunteer) ...[
                    OutlinedButton.icon(
                      onPressed: _isLoading ? null : _leaveProject,
                      icon: _isLoading
                          ? const SizedBox(
                              width: 20,
                              height: 20,
                              child: CircularProgressIndicator(strokeWidth: 2),
                            )
                          : const Icon(Icons.logout),
                      label: const Text('Покинуть проект'),
                      style: OutlinedButton.styleFrom(
                        foregroundColor: Colors.red,
                        side: const BorderSide(color: Colors.red),
                        padding: const EdgeInsets.symmetric(vertical: 16),
                        textStyle: const TextStyle(fontSize: 18, fontWeight: FontWeight.w600),
                      ),
                    ),
                  ] else if (isFull) ...[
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
                            fontSize: 18,
                            fontWeight: FontWeight.w600,
                            color: Colors.grey,
                          ),
                        ),
                      ),
                    ),
                  ] else ...[
                    AppTheme.gradientButton(
                      onPressed: _isLoading ? null : () => _joinProject(),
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
                              'Присоединиться',
                              style: TextStyle(
                                fontSize: 18,
                                fontWeight: FontWeight.w600,
                                color: Colors.white,
                              ),
                            ),
                    ),
                  ],

                  const SizedBox(height: 16),

                  // Info text
                  Text(
                    _isAlreadyVolunteer
                        ? 'Вы уже участвуете в этом проекте как волонтёр'
                        : isFull
                            ? 'К сожалению, все места уже заняты'
                            : 'После присоединения организатор проекта свяжется с вами',
                    textAlign: TextAlign.center,
                    style: TextStyle(
                      fontSize: 14,
                      color: Colors.grey[600],
                    ),
                  ),
                ],
              ),
            ),
    );
  }
}