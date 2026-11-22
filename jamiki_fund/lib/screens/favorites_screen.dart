import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../providers/favorite_provider.dart';
import '../providers/auth_provider.dart';
import '../models/project.dart';
import '../widgets/loading_animation.dart';
import 'project_detail_screen.dart';
import '../theme/app_theme.dart';

class FavoritesScreen extends StatefulWidget {
  const FavoritesScreen({super.key});

  @override
  State<FavoritesScreen> createState() => _FavoritesScreenState();
}

class _FavoritesScreenState extends State<FavoritesScreen> {
  @override
  void initState() {
    super.initState();
    _loadFavorites();
  }

  void _loadFavorites() {
    WidgetsBinding.instance.addPostFrameCallback((_) {
      final authProvider = context.read<AuthProvider>();
      if (authProvider.isAuthenticated && authProvider.token != null) {
        context.read<FavoriteProvider>().loadFavorites(authProvider.token!);
      }
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('Избранное'),
        backgroundColor: Colors.black,
        foregroundColor: Colors.white,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back, color: Colors.white),
          onPressed: () => Navigator.pop(context),
        ),
      ),
      backgroundColor: Colors.black,
      body: SafeArea(
        child: Consumer2<AuthProvider, FavoriteProvider>(
          builder: (context, authProvider, favoriteProvider, child) {
            if (!authProvider.isAuthenticated) {
              return Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.favorite_border, size: 64, color: Colors.grey),
                    const SizedBox(height: 16),
                    const Text(
                      'Необходима авторизация',
                      style: TextStyle(color: Colors.grey, fontSize: 18),
                    ),
                  ],
                ),
              );
            }

            if (favoriteProvider.isLoading && favoriteProvider.favorites.isEmpty) {
              return const Center(
                child: LoadingAnimation(message: 'Загрузка избранного...'),
              );
            }

            if (favoriteProvider.error != null && favoriteProvider.favorites.isEmpty) {
              return Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    const Icon(Icons.error_outline, size: 64, color: Colors.red),
                    const SizedBox(height: 16),
                    Text(
                      'Ошибка: ${favoriteProvider.error}',
                      style: const TextStyle(color: Colors.red),
                      textAlign: TextAlign.center,
                    ),
                    const SizedBox(height: 16),
                    ElevatedButton(
                      onPressed: () {
                        if (authProvider.token != null) {
                          favoriteProvider.loadFavorites(authProvider.token!);
                        }
                      },
                      style: ElevatedButton.styleFrom(
                        backgroundColor: AppTheme.primaryCyan,
                        foregroundColor: Colors.white,
                      ),
                      child: const Text('Повторить'),
                    ),
                  ],
                ),
              );
            }

            if (favoriteProvider.favorites.isEmpty) {
              return Center(
                child: Column(
                  mainAxisAlignment: MainAxisAlignment.center,
                  children: [
                    Icon(Icons.favorite_border, size: 64, color: Colors.grey[600]),
                    const SizedBox(height: 16),
                    const Text(
                      'У вас пока нет избранных проектов',
                      style: TextStyle(color: Colors.grey, fontSize: 18),
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'Добавьте проекты в избранное, чтобы вернуться к ним позже',
                      style: TextStyle(color: Colors.grey[600], fontSize: 14),
                      textAlign: TextAlign.center,
                    ),
                  ],
                ),
              );
            }

            return RefreshIndicator(
              onRefresh: () async {
                if (authProvider.token != null) {
                  await favoriteProvider.loadFavorites(authProvider.token!);
                }
              },
              child: GridView.builder(
                padding: const EdgeInsets.all(8),
                gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                  crossAxisCount: 2,
                  childAspectRatio: 0.75,
                  crossAxisSpacing: 8,
                  mainAxisSpacing: 8,
                ),
                itemCount: favoriteProvider.favorites.length,
                itemBuilder: (context, index) {
                  final project = favoriteProvider.favorites[index];
                  return _FavoriteProjectCard(project: project);
                },
              ),
            );
          },
        ),
      ),
    );
  }
}

class _FavoriteProjectCard extends StatelessWidget {
  final Project project;

  const _FavoriteProjectCard({required this.project});

  @override
  Widget build(BuildContext context) {
    // Вычисляем прогресс волонтеров
    final volunteerProgress = project.maxVolunteers > 0
        ? (project.volunteersCount / project.maxVolunteers * 100).clamp(0.0, 100.0)
        : 0.0;

    return Card(
      color: Colors.grey[900],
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
            Expanded(
              child: ClipRRect(
                borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),
                child: project.imageUrls != null && project.imageUrls!.isNotEmpty
                    ? CachedNetworkImage(
                        imageUrl: project.imageUrls!.first,
                        fit: BoxFit.cover,
                        placeholder: (context, url) => Container(
                          decoration: const BoxDecoration(
                            gradient: LinearGradient(
                              colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                            ),
                          ),
                          child: const Center(
                            child: LoadingAnimation(size: 30, color: Colors.white),
                          ),
                        ),
                        errorWidget: (context, url, error) => Container(
                          decoration: const BoxDecoration(
                            gradient: LinearGradient(
                              colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                            ),
                          ),
                          child: const Icon(Icons.error, color: Colors.white),
                        ),
                      )
                    : Container(
                        decoration: const BoxDecoration(
                          gradient: LinearGradient(
                            colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                          ),
                        ),
                        child: const Center(
                          child: Icon(Icons.image, size: 50, color: Colors.white70),
                        ),
                      ),
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(12),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    project.title,
                    style: const TextStyle(
                      fontSize: 16,
                      fontWeight: FontWeight.bold,
                      color: Colors.white,
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 8),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(4),
                    child: LinearProgressIndicator(
                      value: volunteerProgress / 100,
                      minHeight: 4,
                      backgroundColor: Colors.grey[800],
                      valueColor: const AlwaysStoppedAnimation<Color>(Color(0xFF33F0FA)),
                    ),
                  ),
                  const SizedBox(height: 4),
                  Text(
                    '${volunteerProgress.toStringAsFixed(0)}% • ${project.volunteersCount} / ${project.maxVolunteers} волонтеров',
                    style: TextStyle(
                      fontSize: 12,
                      color: Colors.grey[400],
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
      ),
    );
  }
}