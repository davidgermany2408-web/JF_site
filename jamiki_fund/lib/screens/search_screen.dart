import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import '../providers/project_provider.dart';
import '../models/project.dart';
import '../config/env.dart';
import '../widgets/loading_animation.dart';
import 'project_detail_screen.dart';

class SearchScreen extends StatefulWidget {
  const SearchScreen({super.key});

  @override
  State<SearchScreen> createState() => _SearchScreenState();
}

class _SearchScreenState extends State<SearchScreen> {
  final TextEditingController _searchController = TextEditingController();
  String _searchQuery = '';
  String _selectedCategory = 'all';
  String _sortBy = 'newest';

  final List<String> _categories = [
    'all',
    'general',
    'technology',
    'art',
    'music',
    'sports',
    'education',
    'health',
    'environment',
  ];

  final Map<String, String> _categoryLabels = {
    'all': 'Все',
    'general': 'Общее',
    'technology': 'Технологии',
    'art': 'Искусство',
    'music': 'Музыка',
    'sports': 'Спорт',
    'education': 'Образование',
    'health': 'Здоровье',
    'environment': 'Экология',
  };

  final List<Map<String, dynamic>> _sortOptions = [
    {'value': 'newest', 'label': 'Новые', 'icon': Icons.access_time, 'description': 'Сначала новые проекты'},
    {'value': 'oldest', 'label': 'Старые', 'icon': Icons.history, 'description': 'Сначала старые проекты'},
    {'value': 'popular', 'label': 'Популярные', 'icon': Icons.trending_up, 'description': 'По популярности'},
    {'value': 'volunteers_high', 'label': 'Больше волонтеров', 'icon': Icons.people, 'description': 'От большего числа волонтеров'},
    {'value': 'volunteers_low', 'label': 'Меньше волонтеров', 'icon': Icons.people_outline, 'description': 'От меньшего числа волонтеров'},
    {'value': 'progress_high', 'label': 'Больше заполнено', 'icon': Icons.percent, 'description': 'По проценту заполнения волонтерами'},
    {'value': 'deadline', 'label': 'По дедлайну', 'icon': Icons.calendar_today, 'description': 'Ближайший дедлайн'},
  ];

  bool _showFilters = false;

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ProjectProvider>().loadProjects();
    });
  }

  @override
  void dispose() {
    _searchController.dispose();
    super.dispose();
  }

  List<Project> _filterProjects(List<Project> projects) {
    // Фильтруем только опубликованные проекты
    var filtered = projects
        .where((p) => p.isPublished && p.moderationStatus == 'approved')
        .toList();

    // Фильтр по категории
    if (_selectedCategory != 'all') {
      filtered = filtered.where((p) => p.category == _selectedCategory).toList();
    }

    // Поиск по тексту
    if (_searchQuery.isNotEmpty) {
      final query = _searchQuery.toLowerCase();
      filtered = filtered.where((p) =>
          p.title.toLowerCase().contains(query) ||
          p.description.toLowerCase().contains(query) ||
          (p.creatorName != null && p.creatorName!.toLowerCase().contains(query)) ||
          p.category.toLowerCase().contains(query)).toList();
    }

    // Сортировка
    switch (_sortBy) {
      case 'oldest':
        filtered.sort((a, b) => a.createdAt.compareTo(b.createdAt));
        break;
      case 'popular':
        filtered.sort((a, b) => (b.likesCount + b.commentsCount + b.volunteersCount)
            .compareTo(a.likesCount + a.commentsCount + a.volunteersCount));
        break;
      case 'volunteers_high':
        filtered.sort((a, b) => b.volunteersCount.compareTo(a.volunteersCount));
        break;
      case 'volunteers_low':
        filtered.sort((a, b) => a.volunteersCount.compareTo(b.volunteersCount));
        break;
      case 'progress_high':
        filtered.sort((a, b) {
          final aProgress = a.maxVolunteers > 0 ? a.volunteersCount / a.maxVolunteers : 0;
          final bProgress = b.maxVolunteers > 0 ? b.volunteersCount / b.maxVolunteers : 0;
          return bProgress.compareTo(aProgress);
        });
        break;
      case 'deadline':
        filtered.sort((a, b) {
          if (a.deadline == null && b.deadline == null) return 0;
          if (a.deadline == null) return 1;
          if (b.deadline == null) return -1;
          return a.deadline!.compareTo(b.deadline!);
        });
        break;
      case 'newest':
      default:
        filtered.sort((a, b) => b.createdAt.compareTo(a.createdAt));
        break;
    }

    return filtered;
  }

  void _showSortDialog() {
    showModalBottomSheet(
      context: context,
      backgroundColor: Colors.transparent,
      builder: (context) => Container(
        decoration: BoxDecoration(
          gradient: LinearGradient(
            begin: Alignment.topLeft,
            end: Alignment.bottomRight,
            colors: [
              Colors.grey[900]!,
              Colors.grey[800]!,
            ],
          ),
          borderRadius: const BorderRadius.vertical(top: Radius.circular(20)),
        ),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Container(
              padding: const EdgeInsets.all(20),
              decoration: BoxDecoration(
                border: Border(
                  bottom: BorderSide(color: Colors.grey[700]!, width: 1),
                ),
              ),
              child: Row(
                children: [
                  Icon(Icons.sort, color: const Color(0xFF33F0FA), size: 24),
                  const SizedBox(width: 12),
                  const Text(
                    'Сортировка',
                    style: TextStyle(
                      fontSize: 20,
                      fontWeight: FontWeight.bold,
                      color: Colors.white,
                    ),
                  ),
                  const Spacer(),
                  IconButton(
                    icon: const Icon(Icons.close, color: Colors.white),
                    onPressed: () => Navigator.pop(context),
                  ),
                ],
              ),
            ),
            Flexible(
              child: ListView.builder(
                shrinkWrap: true,
                padding: const EdgeInsets.all(16),
                itemCount: _sortOptions.length,
                itemBuilder: (context, index) {
                  final option = _sortOptions[index];
                  final isSelected = _sortBy == option['value'];
                  return InkWell(
                    onTap: () {
                      setState(() {
                        _sortBy = option['value'] as String;
                      });
                      Navigator.pop(context);
                    },
                    child: Container(
                      margin: const EdgeInsets.only(bottom: 8),
                      padding: const EdgeInsets.all(16),
                      decoration: BoxDecoration(
                        gradient: isSelected
                            ? const LinearGradient(
                                colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                              )
                            : null,
                        color: isSelected ? null : Colors.grey[800],
                        borderRadius: BorderRadius.circular(12),
                        border: Border.all(
                          color: isSelected ? const Color(0xFF33F0FA) : Colors.grey[700]!,
                          width: isSelected ? 2 : 1,
                        ),
                      ),
                      child: Row(
                        children: [
                          Container(
                            padding: const EdgeInsets.all(8),
                            decoration: BoxDecoration(
                              color: isSelected 
                                  ? Colors.white.withOpacity(0.2) 
                                  : Colors.grey[700],
                              borderRadius: BorderRadius.circular(8),
                            ),
                            child: Icon(
                              option['icon'] as IconData,
                              color: isSelected ? Colors.white : Colors.grey[400],
                              size: 24,
                            ),
                          ),
                          const SizedBox(width: 16),
                          Expanded(
                            child: Column(
                              crossAxisAlignment: CrossAxisAlignment.start,
                              children: [
                                Text(
                                  option['label'] as String,
                                  style: TextStyle(
                                    color: isSelected ? Colors.white : Colors.grey[200],
                                    fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
                                    fontSize: 16,
                                  ),
                                ),
                                const SizedBox(height: 4),
                                Text(
                                  option['description'] as String,
                                  style: TextStyle(
                                    color: isSelected 
                                        ? Colors.white.withOpacity(0.8) 
                                        : Colors.grey[500],
                                    fontSize: 12,
                                  ),
                                ),
                              ],
                            ),
                          ),
                          if (isSelected)
                            const Icon(
                              Icons.check_circle,
                              color: Colors.white,
                              size: 24,
                            ),
                        ],
                      ),
                    ),
                  );
                },
              ),
            ),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        automaticallyImplyLeading: false,
        leading: IconButton(
          icon: const Icon(Icons.arrow_back),
          onPressed: () => Navigator.pop(context),
        ),
        title: TextField(
          controller: _searchController,
          autofocus: false,
          decoration: InputDecoration(
            hintText: 'Поиск проектов...',
            border: InputBorder.none,
            hintStyle: TextStyle(color: Colors.grey[400]),
            prefixIcon: const Icon(Icons.search),
            suffixIcon: Row(
              mainAxisSize: MainAxisSize.min,
              children: [
                if (_searchQuery.isNotEmpty)
                  IconButton(
                    icon: const Icon(Icons.clear),
                    onPressed: () {
                      _searchController.clear();
                      setState(() {
                        _searchQuery = '';
                      });
                    },
                  ),
                IconButton(
                  icon: Icon(_showFilters ? Icons.filter_list : Icons.filter_list_off),
                  onPressed: () {
                    setState(() {
                      _showFilters = !_showFilters;
                    });
                  },
                  tooltip: 'Фильтры',
                ),
              ],
            ),
          ),
          style: const TextStyle(color: Colors.white),
          onChanged: (value) {
            setState(() {
              _searchQuery = value;
            });
          },
        ),
      ),
      body: SafeArea(
        bottom: true,
        child: Consumer<ProjectProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading && provider.projects.isEmpty) {
            return const Center(
              child: LoadingAnimation(message: 'Загрузка проектов...'),
            );
          }

          if (provider.error != null && provider.projects.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text('Ошибка: ${provider.error}'),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => provider.loadProjects(),
                    child: const Text('Повторить'),
                  ),
                ],
              ),
            );
          }

          final filteredProjects = _filterProjects(provider.projects);

          if (filteredProjects.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Icon(
                    _searchQuery.isEmpty ? Icons.search : Icons.search_off,
                    size: 64,
                    color: Colors.grey,
                  ),
                  const SizedBox(height: 16),
                  Text(
                    _searchQuery.isEmpty
                        ? 'Начните поиск проектов'
                        : 'Ничего не найдено',
                    style: const TextStyle(fontSize: 18, color: Colors.grey),
                  ),
                ],
              ),
            );
          }

          return Column(
            children: [
              // Панель фильтров и сортировки
              if (_showFilters)
                Container(
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topLeft,
                      end: Alignment.bottomRight,
                      colors: [
                        Colors.grey[900]!,
                        Colors.grey[800]!,
                      ],
                    ),
                    boxShadow: [
                      BoxShadow(
                        color: Colors.black.withOpacity(0.3),
                        blurRadius: 8,
                        offset: const Offset(0, 2),
                      ),
                    ],
                  ),
                  padding: const EdgeInsets.symmetric(vertical: 16, horizontal: 16),
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      // Категории
                      Row(
                        children: [
                          Icon(Icons.category, color: const Color(0xFF33F0FA), size: 20),
                          const SizedBox(width: 8),
                          const Text(
                            'Категория:',
                            style: TextStyle(
                              fontSize: 14,
                              fontWeight: FontWeight.bold,
                              color: Colors.white,
                            ),
                          ),
                        ],
                      ),
                      const SizedBox(height: 12),
                      SizedBox(
                        height: 42,
                        child: ListView.builder(
                          scrollDirection: Axis.horizontal,
                          itemCount: _categories.length,
                          itemBuilder: (context, index) {
                            final category = _categories[index];
                            final isSelected = _selectedCategory == category;
                            return Padding(
                              padding: const EdgeInsets.only(right: 8),
                              child: InkWell(
                                onTap: () {
                                  setState(() {
                                    _selectedCategory = category;
                                  });
                                },
                                borderRadius: BorderRadius.circular(20),
                                child: Container(
                                  padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 10),
                                  decoration: BoxDecoration(
                                    gradient: isSelected
                                        ? const LinearGradient(
                                            colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                                          )
                                        : null,
                                    color: isSelected ? null : Colors.grey[700],
                                    borderRadius: BorderRadius.circular(20),
                                    border: Border.all(
                                      color: isSelected ? const Color(0xFF33F0FA) : Colors.grey[600]!,
                                      width: 1,
                                    ),
                                  ),
                                  child: Text(
                                    _categoryLabels[category] ?? category,
                                    style: TextStyle(
                                      color: isSelected ? Colors.white : Colors.grey[300],
                                      fontWeight: isSelected ? FontWeight.bold : FontWeight.normal,
                                      fontSize: 13,
                                    ),
                                  ),
                                ),
                              ),
                            );
                          },
                        ),
                      ),
                      const SizedBox(height: 20),
                      // Кнопка сортировки
                      InkWell(
                        onTap: _showSortDialog,
                        child: Container(
                          padding: const EdgeInsets.all(16),
                          decoration: BoxDecoration(
                            gradient: const LinearGradient(
                              colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                            ),
                            borderRadius: BorderRadius.circular(12),
                            border: Border.all(
                              color: const Color(0xFF33F0FA),
                              width: 2,
                            ),
                          ),
                          child: Row(
                            children: [
                              const Icon(Icons.sort, color: Colors.white, size: 24),
                              const SizedBox(width: 12),
                              Expanded(
                                child: Column(
                                  crossAxisAlignment: CrossAxisAlignment.start,
                                  children: [
                                    const Text(
                                      'Сортировка',
                                      style: TextStyle(
                                        fontSize: 16,
                                        fontWeight: FontWeight.bold,
                                        color: Colors.white,
                                      ),
                                    ),
                                    const SizedBox(height: 2),
                                    Text(
                                      _sortOptions.firstWhere((opt) => opt['value'] == _sortBy)['label'] as String,
                                      style: TextStyle(
                                        fontSize: 12,
                                        color: Colors.white.withOpacity(0.8),
                                      ),
                                    ),
                                  ],
                                ),
                              ),
                              const Icon(Icons.arrow_forward_ios, color: Colors.white, size: 16),
                            ],
                          ),
                        ),
                      ),
                      const SizedBox(height: 16),
                      // Статистика результатов
                      Container(
                        padding: const EdgeInsets.symmetric(horizontal: 12, vertical: 8),
                        decoration: BoxDecoration(
                          color: Colors.black.withOpacity(0.3),
                          borderRadius: BorderRadius.circular(8),
                          border: Border.all(
                            color: const Color(0xFF33F0FA).withOpacity(0.3),
                            width: 1,
                          ),
                        ),
                        child: Row(
                          children: [
                            Icon(Icons.info_outline, color: const Color(0xFF33F0FA), size: 16),
                            const SizedBox(width: 8),
                            Text(
                              'Найдено: ${filteredProjects.length} ${_getProjectsWord(filteredProjects.length)}',
                              style: TextStyle(
                                fontSize: 12,
                                color: Colors.grey[300],
                                fontWeight: FontWeight.w500,
                              ),
                            ),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
              // Список проектов
              Expanded(
                child: RefreshIndicator(
                  onRefresh: () => provider.loadProjects(),
                  child: GridView.builder(
                    padding: const EdgeInsets.all(8),
                    gridDelegate: const SliverGridDelegateWithFixedCrossAxisCount(
                      crossAxisCount: 2,
                      crossAxisSpacing: 8,
                      mainAxisSpacing: 8,
                      childAspectRatio: 0.75,
                    ),
                    itemCount: filteredProjects.length,
                    itemBuilder: (context, index) {
                      final project = filteredProjects[index];
                      return _ProjectGridCard(project: project);
                    },
                  ),
                ),
              ),
            ],
          );
        },
        ),
      ),
    );
  }

  String _getProjectsWord(int count) {
    if (count % 10 == 1 && count % 100 != 11) {
      return 'проект';
    } else if ([2, 3, 4].contains(count % 10) && ![12, 13, 14].contains(count % 100)) {
      return 'проекта';
    } else {
      return 'проектов';
    }
  }
}

class _ProjectGridCard extends StatelessWidget {
  final Project project;

  const _ProjectGridCard({required this.project});

  // Вычисляем прогресс волонтеров
  double get _volunteerProgress {
    if (project.maxVolunteers <= 0) return 0.0;
    return (project.volunteersCount / project.maxVolunteers * 100).clamp(0.0, 100.0);
  }

  @override
  Widget build(BuildContext context) {
    return Card(
      clipBehavior: Clip.antiAlias,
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
              child: Stack(
                fit: StackFit.expand,
                children: [
                  project.imageUrls != null &&
                          project.imageUrls!.isNotEmpty
                      ? ClipRRect(
                          borderRadius: const BorderRadius.vertical(top: Radius.circular(16)),
                          child: CachedNetworkImage(
                            imageUrl: project.imageUrls!.first.startsWith('http')
                                ? project.imageUrls!.first
                                : '${Env.apiBaseUrl}${project.imageUrls!.first.startsWith('/') ? '' : '/'}${project.imageUrls!.first}',
                            fit: BoxFit.cover,
                            placeholder: (context, url) => Container(
                              decoration: BoxDecoration(
                                gradient: LinearGradient(
                                  colors: [Colors.grey[300]!, Colors.grey[200]!],
                                ),
                              ),
                              child: const Center(
                                child: LoadingAnimation(size: 30),
                              ),
                            ),
                            errorWidget: (context, url, error) => Container(
                              decoration: BoxDecoration(
                                gradient: LinearGradient(
                                  colors: [Colors.grey[300]!, Colors.grey[200]!],
                                ),
                              ),
                              child: const Icon(Icons.error, color: Colors.grey),
                            ),
                          ),
                        )
                      : Container(
                              decoration: BoxDecoration(
                                gradient: const LinearGradient(
                                  colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                                  begin: Alignment.topLeft,
                                  end: Alignment.bottomRight,
                                ),
                              ),
                          child: const Icon(Icons.image, size: 50, color: Colors.white70),
                        ),
                  // Градиент снизу для читаемости
                  Positioned(
                    bottom: 0,
                    left: 0,
                    right: 0,
                    child: Container(
                      height: 60,
                      decoration: BoxDecoration(
                        gradient: LinearGradient(
                          begin: Alignment.bottomCenter,
                          end: Alignment.topCenter,
                          colors: [
                            Colors.black.withOpacity(0.6),
                            Colors.transparent,
                          ],
                        ),
                      ),
                    ),
                  ),
                ],
              ),
            ),
            Padding(
              padding: const EdgeInsets.all(12.0),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    project.title,
                    style: const TextStyle(
                      fontSize: 14,
                      fontWeight: FontWeight.bold,
                      height: 1.3,
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 8),
                  ClipRRect(
                    borderRadius: BorderRadius.circular(4),
                    child: LinearProgressIndicator(
                      value: _volunteerProgress / 100,
                      minHeight: 6,
                      backgroundColor: Colors.grey[200],
                      valueColor: const AlwaysStoppedAnimation<Color>(Color(0xFF33F0FA)),
                    ),
                  ),
                  const SizedBox(height: 6),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.spaceBetween,
                    children: [
                      Text(
                        '${_volunteerProgress.toStringAsFixed(0)}%',
                        style: const TextStyle(
                          fontSize: 12,
                          fontWeight: FontWeight.bold,
                          color: Color(0xFF33F0FA),
                        ),
                      ),
                      Text(
                        '${project.volunteersCount} / ${project.maxVolunteers} волонтеров',
                        style: TextStyle(
                          fontSize: 11,
                          color: Colors.grey[600],
                        ),
                      ),
                    ],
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