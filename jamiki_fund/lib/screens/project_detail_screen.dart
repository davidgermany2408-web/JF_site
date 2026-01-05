import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../providers/project_provider.dart';
import '../providers/auth_provider.dart';
import '../providers/comment_provider.dart';
import '../models/project.dart';
import '../config/env.dart';
import 'donation_screen.dart';
import 'comments_screen.dart';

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
                      _ProgressCard(project: project),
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
                              value: '${project.supportersCount}',
                              label: 'Поддержали',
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
                          return Row(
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
                                  label: const Text('Комментарии'),
                                ),
                              ),
                              const SizedBox(width: 8),
                              Expanded(
                                child: ElevatedButton.icon(
                                  onPressed: () {
                                    Navigator.push(
                                      context,
                                      MaterialPageRoute(
                                        builder: (context) => DonationScreen(
                                          projectId: project.id,
                                        ),
                                      ),
                                    );
                                  },
                                  icon: const Icon(Icons.favorite),
                                  label: const Text('Поддержать'),
                                ),
                              ),
                            ],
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

class _ProjectAppBar extends StatelessWidget {
  final Project project;

  const _ProjectAppBar({required this.project});

  @override
  Widget build(BuildContext context) {
    return SliverAppBar(
      expandedHeight: 300,
      pinned: true,
      flexibleSpace: FlexibleSpaceBar(
        background: project.imageUrls != null && project.imageUrls!.isNotEmpty
            ? CachedNetworkImage(
                imageUrl: project.imageUrls!.first.startsWith('http')
                    ? project.imageUrls!.first
                    : '${Env.apiBaseUrl}${project.imageUrls!.first.startsWith('/') ? '' : '/'}${project.imageUrls!.first}',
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
  }
}

class _ProgressCard extends StatelessWidget {
  final Project project;

  const _ProgressCard({required this.project});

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
                  'Собрано: ${project.current.toStringAsFixed(0)} ₽',
                  style: const TextStyle(
                    fontSize: 20,
                    fontWeight: FontWeight.bold,
                  ),
                ),
                Text(
                  'Цель: ${project.goal.toStringAsFixed(0)} ₽',
                  style: TextStyle(fontSize: 16, color: Colors.grey[600]),
                ),
              ],
            ),
            const SizedBox(height: 16),
            LinearProgressIndicator(
              value: project.progress / 100,
              minHeight: 12,
            ),
            const SizedBox(height: 8),
            Text(
              '${project.progress.toStringAsFixed(1)}%',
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
