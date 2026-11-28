import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../providers/project_provider.dart';
import '../providers/auth_provider.dart';
import '../models/project.dart';
import '../widgets/loading_animation.dart';
import 'project_detail_screen.dart';
import 'create_project_screen.dart';
import 'edit_project_screen.dart';
import 'project_volunteers_screen.dart';

class MyProjectsScreen extends StatefulWidget {
  const MyProjectsScreen({super.key});

  @override
  State<MyProjectsScreen> createState() => _MyProjectsScreenState();
}

class _MyProjectsScreenState extends State<MyProjectsScreen> {
  @override
  void initState() {
    super.initState();
    _loadMyProjects();
  }

  void _loadMyProjects() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final authProvider = context.read<AuthProvider>();
      if (authProvider.isAuthenticated && authProvider.token != null) {
        context.read<ProjectProvider>().loadMyProjects(authProvider.token!);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Мои проекты'),
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      body: SafeArea(
        child: Consumer2<AuthProvider, ProjectProvider>(
          builder: (context, authProvider, projectProvider, child) {
          if (!authProvider.isAuthenticated) {
            return const Center(
              child: Text('Необходима авторизация'),
            );
          }

          if (projectProvider.isLoading && projectProvider.myProjects.isEmpty) {
            return const Center(
              child: LoadingAnimation(message: 'Загрузка проектов...'),
            );
          }

          if (projectProvider.error != null && projectProvider.myProjects.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text('Ошибка: ${projectProvider.error}'),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () {
                      if (authProvider.token != null) {
                        projectProvider.loadMyProjects(authProvider.token!);
                      }
                    },
                    child: const Text('Повторить'),
                  ),
                ],
              ),
            );
          }

          if (projectProvider.myProjects.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  const Icon(Icons.inbox, size: 64, color: Colors.grey),
                  const SizedBox(height: 16),
                  const Text(
                    'У вас пока нет проектов',
                    style: TextStyle(fontSize: 18, color: Colors.grey),
                  ),
                  const SizedBox(height: 24),
                  ElevatedButton.icon(
                    onPressed: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (context) => const CreateProjectScreen(),
                        ),
                      );
                    },
                    icon: const Icon(Icons.add),
                    label: const Text('Создать проект'),
                  ),
                ],
              ),
            );
          }

                    return RefreshIndicator(
                      onRefresh: () async {
                        if (authProvider.token != null) {
                          await projectProvider.loadMyProjects(authProvider.token!);
                        } else {
                          // Если токен потерян, пытаемся перезагрузить
                          _loadMyProjects();
                        }
                      },
            child: ListView.builder(
              padding: const EdgeInsets.all(8),
              itemCount: projectProvider.myProjects.length,
              itemBuilder: (context, index) {
                final project = projectProvider.myProjects[index];
                return _MyProjectCard(project: project);
              },
            ),
          );
        },
        ),
      ),
      floatingActionButton: FloatingActionButton(
        onPressed: () {
          Navigator.push(
            context,
            MaterialPageRoute(builder: (context) => const CreateProjectScreen()),
          );
        },
        child: const Icon(Icons.add),
      ),
    );
  }
}

class _MyProjectCard extends StatelessWidget {
  final Project project;

  const _MyProjectCard({required this.project});

  String _getStatusText() {
    switch (project.moderationStatus) {
      case 'pending':
        return 'На модерации';
      case 'approved':
        return project.isPublished ? 'Опубликован' : 'Одобрен (не опубликован)';
      case 'rejected':
        return 'Отклонен';
      default:
        return project.moderationStatus;
    }
  }

  Color _getStatusColor() {
    switch (project.moderationStatus) {
      case 'pending':
        return Colors.orange;
      case 'approved':
        return Colors.green;
      case 'rejected':
        return Colors.red;
      default:
        return Colors.grey;
    }
  }

  // Вычисляем прогресс волонтеров
  double get _volunteerProgress {
    if (project.maxVolunteers <= 0) return 0.0;
    return (project.volunteersCount / project.maxVolunteers * 100).clamp(0.0, 100.0);
  }

  @override
  Widget build(BuildContext context) {
    final authProvider = context.read<AuthProvider>();
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
      elevation: 2,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(16),
      ),
      child: InkWell(
        onTap: () {
          Navigator.push(
            context,
            MaterialPageRoute(
              builder: (context) => ProjectDetailScreen(projectId: project.id),
            ),
          );
        },
        borderRadius: BorderRadius.circular(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.stretch,
          children: [
            if (project.imageUrls != null && project.imageUrls!.isNotEmpty)
              ClipRRect(
                borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),
                child: Stack(
                  children: [
                    CachedNetworkImage(
                      imageUrl: project.imageUrls!.first,
                      height: 200,
                      width: double.infinity,
                      fit: BoxFit.cover,
                      placeholder: (context, url) => Container(
                        height: 200,
                        decoration: const BoxDecoration(
                          gradient: LinearGradient(
                            colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                          ),
                        ),
                        child: const Center(
                          child: const LoadingAnimation(size: 30, color: Colors.white),
                        ),
                      ),
                      errorWidget: (context, url, error) => Container(
                        height: 200,
                        decoration: const BoxDecoration(
                          gradient: LinearGradient(
                            colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                          ),
                        ),
                        child: const Icon(Icons.error, color: Colors.white),
                      ),
                    ),
                    // Статус бейдж поверх изображения
                    Positioned(
                      top: 12,
                      right: 12,
                      child: Container(
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 6),
                        decoration: BoxDecoration(
                          color: _getStatusColor().withOpacity(0.95),
                          borderRadius: BorderRadius.circular(20),
                          boxShadow: [
                            BoxShadow(
                              color: Colors.black.withOpacity(0.2),
                              blurRadius: 4,
                            ),
                          ],
                        ),
                        child: Text(
                          _getStatusText(),
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 12,
                            fontWeight: FontWeight.bold,
                          ),
                        ),
                      ),
                    ),
                    // Кнопка редактирования (только для авторизованного пользователя)
                    Positioned(
                      top: 12,
                      left: 12,
                      child: Material(
                        color: Colors.transparent,
                        child: InkWell(
                          onTap: () async {
                            if (authProvider.token == null) return;
                            final updated = await Navigator.push<bool>(
                              context,
                              MaterialPageRoute(
                                builder: (context) => EditProjectScreen(project: project),
                              ),
                            );
                            if (updated == true && context.mounted) {
                              await context.read<ProjectProvider>().loadMyProjects(authProvider.token!);
                            }
                          },
                          borderRadius: BorderRadius.circular(20),
                          child: Container(
                            padding: const EdgeInsets.all(8),
                            decoration: BoxDecoration(
                              color: Colors.black.withOpacity(0.35),
                              borderRadius: BorderRadius.circular(20),
                              border: Border.all(color: Colors.white.withOpacity(0.35)),
                            ),
                            child: const Icon(Icons.edit, color: Colors.white, size: 18),
                          ),
                        ),
                      ),
                    ),
                  ],
                ),
              )
            else
              Container(
                height: 200,
                decoration: const BoxDecoration(
                  gradient: LinearGradient(
                    colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                  ),
                  borderRadius: BorderRadius.vertical(top: Radius.circular(16)),
                ),
                child: const Center(
                  child: Icon(Icons.image, size: 50, color: Colors.white70),
                ),
              ),
            Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    project.title,
                    style: const TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      height: 1.2,
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 8),
                  Text(
                    project.description,
                    style: TextStyle(
                      fontSize: 14,
                      color: Colors.grey[700],
                      height: 1.4,
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 16),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: LinearProgressIndicator(
                      value: _volunteerProgress / 100,
                      minHeight: 8,
                      backgroundColor: Colors.grey[200],
                      valueColor: AlwaysStoppedAnimation<Color>(_getStatusColor()),
                    ),
                  ),
                  const SizedBox(height: 8),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        '${project.volunteersCount} из ${project.maxVolunteers} волонтеров',
                        style: const TextStyle(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                        ),
                      ),
                      Text(
                        '${_volunteerProgress.toStringAsFixed(0)}%',
                        style: TextStyle(
                          fontSize: 14,
                          fontWeight: FontWeight.w600,
                          color: Colors.grey[700],
                        ),
                      ),
                    ],
                  ),
                  const SizedBox(height: 12),
                  Row(
                    children: [
                      Icon(Icons.favorite, size: 18, color: Colors.red[400]),
                      const SizedBox(width: 6),
                      Text('${project.likesCount}'),
                      const SizedBox(width: 20),
                      Icon(Icons.comment, size: 18, color: Colors.grey[600]),
                      const SizedBox(width: 6),
                      Text('${project.commentsCount}'),
                      const SizedBox(width: 20),
                      Icon(Icons.people, size: 18, color: Colors.grey[600]),
                      const SizedBox(width: 6),
                      Text('${project.volunteersCount}'),
                    ],
                  ),
                  if (project.volunteersCount > 0) ...[
                    const SizedBox(height: 12),
                    SizedBox(
                      width: double.infinity,
                      child: OutlinedButton.icon(
                        onPressed: () {
                          Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (context) => ProjectVolunteersScreen(
                                projectId: project.id,
                                projectTitle: project.title,
                              ),
                            ),
                          );
                        },
                        icon: const Icon(Icons.volunteer_activism, size: 18),
                        label: const Text('Просмотреть волонтеров'),
                        style: OutlinedButton.styleFrom(
                          foregroundColor: Colors.green[700],
                          side: BorderSide(color: Colors.green[700]!),
                          padding: const EdgeInsets.symmetric(vertical: 10),
                          shape: RoundedRectangleBorder(
                            borderRadius: BorderRadius.circular(10),
                          ),
                        ),
                      ),
                    ),
                  ],
                  // Показываем причину отклонения, если проект отклонен
                  if (project.moderationStatus == 'rejected' && project.moderationNotes != null && project.moderationNotes!.isNotEmpty) ...[
                    const SizedBox(height: 12),
                    Container(
                      padding: const EdgeInsets.all(12),
                      decoration: BoxDecoration(
                        color: Colors.red[50],
                        borderRadius: BorderRadius.circular(8),
                        border: Border.all(color: Colors.red[200]!),
                      ),
                      child: Row(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          Icon(Icons.info_outline, size: 20, color: Colors.red[700]),
                          const SizedBox(width: 8),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  'Причина отклонения:',
                                  style: TextStyle(
                                    fontSize: 12,
                                    fontWeight: FontWeight.bold,
                                    color: Colors.red[700],
                                  ),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  project.moderationNotes!,
                                  style: TextStyle(
                                    fontSize: 13,
                                    color: Colors.red[900],
                                  ),
                                ),
                              ],
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}