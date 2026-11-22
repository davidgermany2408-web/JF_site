import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../providers/project_provider.dart';
import '../providers/auth_provider.dart';
import '../providers/comment_provider.dart';
import '../providers/favorite_provider.dart';
import '../models/project.dart';
import '../config/env.dart';
import 'comments_screen.dart';
import 'volunteer_join_screen.dart';

class ProjectDetailScreen extends StatefulWidget {
  final String projectId;

  const ProjectDetailScreen({super.key, required this.projectId});

  @override
  State<ProjectDetailScreen> createState() => _ProjectDetailScreenState();
}

class _ProjectDetailScreenState extends State<ProjectDetailScreen> {
  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ProjectProvider>().loadProject(widget.projectId);
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Consumer<ProjectProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading && provider.selectedProject == null) {
            return const Center(child: CircularProgressIndicator());
          }

          final project = provider.selectedProject;
          if (project == null) {
            return const Center(child: Text('Проект не найден'));
          }

          return CustomScrollView(
            slivers: [
              _ProjectAppBar(project: project),
              SliverToBoxAdapter(
                child: Padding(
                  padding: const EdgeInsets.all(16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        project.title,
                        style: const TextStyle(
                          fontSize: 28,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const SizedBox(height: 16),
                      Text(
                        project.description,
                        style: const TextStyle(fontSize: 16),
                      ),
                      const SizedBox(height: 24),
                      _VolunteerProgressCard(project: project),
                      const SizedBox(height: 24),
                      Row(
                        children: [
                          Expanded(
                            child: _StatCard(
                              icon: Icons.favorite,
                              value: '${project.likesCount}',
                              label: 'Лайков',
                            ),
                          ),
                          Expanded(
                            child: _StatCard(
                              icon: Icons.comment,
                              value: '${project.commentsCount}',
                              label: 'Комментариев',
                            ),
                          ),
                          Expanded(
                            child: _StatCard(
                              icon: Icons.people,
                              value: '${project.volunteersCount}',
                              label: 'Волонтеров',
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 24),
                      Consumer<AuthProvider>(
                        builder: (context, authProvider, child) {
                          if (!authProvider.isAuthenticated) {
                            return const SizedBox.shrink();
                          }
                          return SafeArea(
                            top: false,
                            child: Padding(
                              padding: EdgeInsets.only(
                                bottom: MediaQuery.of(context).padding.bottom > 0
                                        ? MediaQuery.of(context).padding.bottom
                                        : 16,
                              ),
                              child: Row(
                                children: [
                                  Expanded(
                                    child: ElevatedButton.icon(
                                      onPressed: () {
                                        Navigator.push(
                                          context,
                                          MaterialPageRoute(
                                            builder: (context) => CommentsScreen(
                                              projectId: project.id,
                                            ),
                                          ),
                                        );
                                      },
                                      icon: const Icon(Icons.comment),
                                      label: FittedBox(
                                        fit: BoxFit.scaleDown,
                                        child: const Text('Комментарии'),
                                      ),
                                      style: ElevatedButton.styleFrom(
                                        padding: const EdgeInsets.symmetric(vertical: 12),
                                      ),
                                    ),
                                  ),
                                  const SizedBox(width: 8),
                                  Expanded(
                                    child: ElevatedButton.icon(
                                      onPressed: () {
                                        Navigator.push(
                                          context,
                                          MaterialPageRoute(
                                            builder: (context) => VolunteerJoinScreen(
                                              projectId: project.id,
                                            ),
                                          ),
                                        );
                                      },
                                      icon: const Icon(Icons.volunteer_activism),
                                      label: FittedBox(
                                        fit: BoxFit.scaleDown,
                                        child: const Text('Присоединиться'),
                                      ),
                                      style: ElevatedButton.styleFrom(
                                        padding: const EdgeInsets.symmetric(vertical: 12),
                                        backgroundColor: Colors.green,
                                      ),
                                    ),
                                  ),
                                ],
                              ),
                            ),
                          );
                        },
                      ),
                    ],
                  ),
                ),
              ),
            ],
          );
        },
      ),
    );
  }
}

class _ProjectAppBar extends StatefulWidget {
  final Project project;

  const _ProjectAppBar({required this.project});

  @override
  State<_ProjectAppBar> createState() => _ProjectAppBarState();
}

class _ProjectAppBarState extends State<_ProjectAppBar> {
  bool _isFavorite = false;
  bool _isLoading = false;

  @override
  void initState() {
    super.initState();
    _checkFavorite();
  }

  Future<void> _checkFavorite() async {
    final authProvider = context.read<AuthProvider>();
    final favoriteProvider = context.read<FavoriteProvider>();

    if (authProvider.isAuthenticated && authProvider.token != null) {
      if (favoriteProvider.isFavorite(widget.project.id)) {
        setState(() {
          _isFavorite = true;
        });
      } else {
        // Проверяем на сервере
        try {
          final isFavorite = await favoriteProvider.checkFavoriteStatus(
            widget.project.id,
            authProvider.token!,
          );
          setState(() {
            _isFavorite = isFavorite;
          });
        } catch (e) {
          // Игнорируем ошибки
        }
      }
    }
  }

  Future<void> _toggleFavorite() async {
    final authProvider = context.read<AuthProvider>();
    final favoriteProvider = context.read<FavoriteProvider>();

    if (!authProvider.isAuthenticated || authProvider.token == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    setState(() {
      _isLoading = true;
    });

    try {
      final isFavorite = await favoriteProvider.toggleFavorite(
        widget.project.id,
        authProvider.token!,
      );
      setState(() {
        _isFavorite = isFavorite;
      });

      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(
          content: Text(isFavorite ? 'Добавлено в избранное' : 'Удалено из избранного'),
          duration: const Duration(seconds: 1),
        ),
      );
    } catch (e) {
      ScaffoldMessenger.of(context).showSnackBar(
        SnackBar(content: Text('Ошибка: $e')),
      );
    } finally {
      setState(() {
        _isLoading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Consumer<AuthProvider>(
      builder: (context, authProvider, child) {
        return SliverAppBar(
          expandedHeight: 300,
          pinned: true,
          automaticallyImplyLeading: false,
          leading: IconButton(
            icon: const Icon(Icons.arrow_back, color: Colors.white),
            onPressed: () => Navigator.pop(context),
          ),
          actions: authProvider.isAuthenticated
              ? [
                  IconButton(
                    icon: _isLoading
                        ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : Icon(
                            _isFavorite ? Icons.bookmark : Icons.bookmark_border,
                            color: _isFavorite ? Colors.amber : Colors.white,
                          ),
                    onPressed: _isLoading ? null : _toggleFavorite,
                  ),
                ]
              : null,
          flexibleSpace: FlexibleSpaceBar(
            background: widget.project.imageUrls != null && widget.project.imageUrls!.isNotEmpty
                ? CachedNetworkImage(
                    imageUrl: widget.project.imageUrls!.first.startsWith('http')
                        ? widget.project.imageUrls!.first
                        : '${Env.apiBaseUrl}${widget.project.imageUrls!.first.startsWith('/') ? '' : '/'}${widget.project.imageUrls!.first}',
                    fit: BoxFit.cover,
                    placeholder: (context, url) => const Center(
                      child: CircularProgressIndicator(),
                    ),
                    errorWidget: (context, url, error) => const Icon(Icons.error),
                  )
                : Container(
                    color: Colors.grey[300],
                    child: const Icon(Icons.image, size: 100),
                  ),
          ),
        );
      },
    );
  }
}

class _VolunteerProgressCard extends StatelessWidget {
  final Project project;

  const _VolunteerProgressCard({required this.project});

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            Row(
              mainAxisAlignment: MainAxisAlignment.spaceBetween,
              children: [
                Text(
                  'Волонтеров: ${project.volunteersCount} / ${project.maxVolunteers}',
                  style: const TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  '${project.volunteersProgress.toStringAsFixed(1)}%',
                  style: TextStyle(fontSize: 16, color: Colors.grey[600]),
                ),
              ],
            ),
            const SizedBox(height: 16),
            LinearProgressIndicator(
              value: project.volunteersProgress / 100,
              minHeight: 12,
            ),
            const SizedBox(height: 8),
            Text(
              'Заполнено: ${project.volunteersProgress.toStringAsFixed(1)}%',
              style: const TextStyle(fontSize: 16),
            ),
          ],
        ),
      ),
    );
  }
}

class _StatCard extends StatelessWidget {
  final IconData icon;
  final String value;
  final String label;

  const _StatCard({
    required this.icon,
    required this.value,
    required this.label,
  });

  @override
  Widget build(BuildContext context) {
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(16),
        child: Column(
          children: [
            Icon(icon, size: 32),
            const SizedBox(height: 8),
            Text(
              value,
              style: const TextStyle(
                fontSize: 20,
                fontWeight: FontWeight.bold,
              ),
            ),
            Text(
              label,
              style: TextStyle(fontSize: 12, color: Colors.grey[600]),
            ),
          ],
        ),
      ),
    );
  }
}