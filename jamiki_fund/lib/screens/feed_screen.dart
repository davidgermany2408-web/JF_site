import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import 'package:video_player/video_player.dart';
import 'dart:io';
import '../providers/project_provider.dart';
import '../providers/auth_provider.dart';
import '../models/project.dart';
import 'project_detail_screen.dart';
import 'volunteer_join_screen.dart';
import 'comments_screen.dart';
import '../services/project_service.dart';
import '../services/video_cache_service.dart';
import '../widgets/loading_animation.dart';

class FeedScreen extends StatefulWidget {
  const FeedScreen({super.key});

  @override
  State<FeedScreen> createState() => FeedScreenState();
}

class FeedScreenState extends State<FeedScreen> {
  final PageController _pageController = PageController();
  int _currentIndex = 0;
  final Map<int, GlobalKey<_ReelItemState>> _reelKeys = {};
  List<Project> _publishedProjects = [];

  @override
  void initState() {
    super.initState();
    WidgetsBinding.instance.addPostFrameCallback((_) {
      context.read<ProjectProvider>().loadProjects().then((_) {
        // Предзагружаем первые несколько видео после загрузки проектов
        _preloadNearbyVideos(0);
        // Запускаем первое видео после загрузки проектов
        Future.delayed(const Duration(milliseconds: 500), () {
          if (_reelKeys.containsKey(0)) {
            _reelKeys[0]?.currentState?._playVideo();
          }
        });
      });
    });
  }

  void _preloadNearbyVideos(int currentIndex, [List<Project>? projects]) {
    // Если projects не передан, получаем из Provider
    List<Project> projectsList;
    if (projects != null) {
      projectsList = projects;
    } else {
      final provider = Provider.of<ProjectProvider>(context, listen: false);
      projectsList = provider.projects.where((p) => p.isPublished && p.moderationStatus == 'approved').toList();
    }
    
    // Предзагружаем текущее видео и соседние (следующие 2)
    final videoCacheService = VideoCacheService();
    for (int i = currentIndex; i < currentIndex + 3 && i < projectsList.length; i++) {
      final project = projectsList[i];
      if (project.videoUrl != null && project.videoUrl!.isNotEmpty) {
        videoCacheService.preloadVideo(project.videoUrl!);
      }
    }
  }

  @override
  void dispose() {
    // Останавливаем все видео перед dispose
    _stopAllVideos();
    _pageController.dispose();
    super.dispose();
  }

  void _stopAllVideos() {
    for (var key in _reelKeys.values) {
      key.currentState?._pauseVideo();
    }
  }

  // Метод для остановки видео при переключении страниц (вызывается из MainScreen)
  void pauseAllVideos() {
    _stopAllVideos();
  }

  // Метод для возобновления текущего видео при возврате на ленту
  void resumeCurrentVideo() {
    if (_reelKeys.containsKey(_currentIndex)) {
      _reelKeys[_currentIndex]?.currentState?._playVideo();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Consumer<ProjectProvider>(
        builder: (context, provider, child) {
          if (provider.isLoading && provider.projects.isEmpty) {
            return const Center(
              child: LoadingAnimation(
                message: 'Загрузка проектов...',
                color: Colors.white,
              ),
            );
          }

          if (provider.error != null && provider.projects.isEmpty) {
            return Center(
              child: Column(
                mainAxisAlignment: MainAxisAlignment.center,
                children: [
                  Text(
                    'Ошибка: ${provider.error}',
                    style: const TextStyle(color: Colors.white),
                  ),
                  const SizedBox(height: 16),
                  ElevatedButton(
                    onPressed: () => provider.loadProjects(),
                    child: const Text('Повторить'),
                  ),
                ],
              ),
            );
          }

          if (provider.projects.isEmpty) {
            return RefreshIndicator(
              onRefresh: () async {
                await provider.loadProjects();
              },
              child: SingleChildScrollView(
                physics: const AlwaysScrollableScrollPhysics(),
                child: SizedBox(
                  height: MediaQuery.of(context).size.height,
                  child: const Center(
                    child: Text(
                      'Нет проектов',
                      style: TextStyle(color: Colors.white),
                    ),
                  ),
                ),
              ),
            );
          }

          // Фильтруем только опубликованные проекты
          final publishedProjects = provider.projects
              .where((p) => p.isPublished && p.moderationStatus == 'approved')
              .toList();
          
          // Сохраняем список для предзагрузки
          _publishedProjects = publishedProjects;

          if (publishedProjects.isEmpty) {
            return RefreshIndicator(
              onRefresh: () async {
                await provider.loadProjects();
              },
              child: SingleChildScrollView(
                physics: const AlwaysScrollableScrollPhysics(),
                child: SizedBox(
                  height: MediaQuery.of(context).size.height,
                  child: const Center(
                    child: Text(
                      'Нет опубликованных проектов',
                      style: TextStyle(color: Colors.white),
                    ),
                  ),
                ),
              ),
            );
          }

          return RefreshIndicator(
            onRefresh: () async {
              await provider.loadProjects();
            },
            child: Stack(
              children: [
                // Вертикальный PageView для полноэкранных проектов (Reels формат)
                PageView.builder(
                  controller: _pageController,
                  scrollDirection: Axis.vertical,
                  itemCount: publishedProjects.length,
                  onPageChanged: (index) {
                    // Останавливаем предыдущее видео
                    if (_reelKeys.containsKey(_currentIndex)) {
                      _reelKeys[_currentIndex]?.currentState?._pauseVideo();
                    }
                    setState(() {
                      _currentIndex = index;
                    });
                    // Предзагружаем соседние видео
                    _preloadNearbyVideos(index, _publishedProjects);
                    // Запускаем новое видео
                    if (_reelKeys.containsKey(index)) {
                      WidgetsBinding.instance.addPostFrameCallback((_) {
                        _reelKeys[index]?.currentState?._playVideo();
                      });
                    }
                  },
                  itemBuilder: (context, index) {
                    final project = publishedProjects[index];
                    if (!_reelKeys.containsKey(index)) {
                      _reelKeys[index] = GlobalKey<_ReelItemState>();
                    }
                    return _ReelItem(
                      key: _reelKeys[index],
                      project: project,
                      index: index,
                      isCurrent: index == _currentIndex,
                    );
                  },
                ),
              // Верхняя панель с логотипом и градиентом — логотип смещен на MediaQuery.padding.top
              Positioned(
                top: 0,
                left: 0,
                right: 0,
                child: Container(
                  height: 160, // Высота градиента 160px
                  decoration: BoxDecoration(
                    gradient: LinearGradient(
                      begin: Alignment.topCenter,
                      end: Alignment.bottomCenter,
                      colors: [
                        Colors.black.withOpacity(0.4), // 40% непрозрачности вверху
                        Colors.black.withOpacity(0.2),
                        Colors.transparent,
                      ],
                      stops: const [0.0, 0.5, 1.0],
                    ),
                  ),
                  child: SafeArea(
                    bottom: false,
                    child: Padding(
                      padding: const EdgeInsets.symmetric(horizontal: 16),
                      child: ShaderMask(
                        shaderCallback: (bounds) => const LinearGradient(
                          colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                        ).createShader(bounds),
                        child: const Text(
                          'JamikiFund',
                          style: TextStyle(
                            color: Colors.white,
                            fontSize: 24,
                            fontWeight: FontWeight.bold,
                            shadows: [
                              Shadow(
                                color: Colors.black54,
                                blurRadius: 8,
                              ),
                            ],
                          ),
                        ),
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        );
        },
      ),
    );
  }
}

class _ReelItem extends StatefulWidget {
  final Project project;
  final int index;
  final bool isCurrent;

  const _ReelItem({
    super.key,
    required this.project,
    required this.index,
    required this.isCurrent,
  });

  @override
  State<_ReelItem> createState() => _ReelItemState();
}

class _ReelItemState extends State<_ReelItem> {
  bool _isLiked = false;
  final ProjectService _projectService = ProjectService();
  final VideoCacheService _videoCacheService = VideoCacheService();
  VideoPlayerController? _videoPlayerController;
  bool _videoError = false;
  bool _isInitializing = false;
  bool _showPauseIcon = false; // Для анимированной иконки паузы
  
  @override
  void initState() {
    super.initState();
    // НЕ инициализируем видео сразу - только при переключении на ленту
    // Видео будет инициализировано в didUpdateWidget когда элемент станет текущим
  }
  
  @override
  void didUpdateWidget(_ReelItem oldWidget) {
    super.didUpdateWidget(oldWidget);
    // Если элемент стал текущим и видео еще не инициализировано
    if (widget.isCurrent != oldWidget.isCurrent) {
      if (widget.isCurrent) {
        // Если видео есть, но не инициализировано - инициализируем
        if (widget.project.videoUrl != null && 
            widget.project.videoUrl!.isNotEmpty &&
            _videoPlayerController == null &&
            !_isInitializing &&
            !_videoError) {
          _initializeVideoPlayer();
        } else if (_videoPlayerController != null && 
                   _videoPlayerController!.value.isInitialized) {
          _videoPlayerController!.play();
        }
      } else {
        // Пауза при скролле
        if (_videoPlayerController != null && 
            _videoPlayerController!.value.isInitialized) {
          _videoPlayerController!.pause();
        }
      }
    }
  }
  
  void _initializeVideoPlayer() async {
    if (_isInitializing || _videoError) {
      return;
    }

    // Инициализируем только если это текущий элемент
    if (!widget.isCurrent) {
      return;
    }

    // videoUrl уже нормализован в модели Project
    final videoUrl = widget.project.videoUrl!;

    // Проверяем URL
    if (!videoUrl.startsWith('http://') && !videoUrl.startsWith('https://')) {
      if (mounted) {
        setState(() {
          _videoError = true;
        });
      }
      return;
    }

    // YouTube URLs не могут быть воспроизведены напрямую VideoPlayerController
    // Показываем изображение вместо видео для YouTube ссылок
    if (videoUrl.contains('youtube.com') || videoUrl.contains('youtu.be')) {
      if (mounted) {
        setState(() {
          _videoError = true; // Will show image fallback
        });
      }
      return;
    }

    _isInitializing = true;
    if (mounted) {
      setState(() {});
    }

    try {
      // Пытаемся получить кэшированный файл
      File? cachedFile = await _videoCacheService.getCachedVideoFile(videoUrl);

      VideoPlayerController controller;
      if (cachedFile != null && await cachedFile.exists()) {
        // Используем кэшированный файл - загрузка будет мгновенной
        controller = VideoPlayerController.file(
          cachedFile,
          videoPlayerOptions: VideoPlayerOptions(
            mixWithOthers: false,
            allowBackgroundPlayback: false,
          ),
        );
      } else {
        // Если кэша нет, загружаем из сети
        controller = VideoPlayerController.networkUrl(
          Uri.parse(videoUrl),
          videoPlayerOptions: VideoPlayerOptions(
            mixWithOthers: false,
            allowBackgroundPlayback: false,
          ),
          httpHeaders: {
            'Range': 'bytes=0-',
          },
        );
        // Предзагружаем видео в кэш в фоне
        _videoCacheService.preloadVideo(videoUrl);
      }

      _videoPlayerController = controller;
      await _videoPlayerController!.initialize();
      _videoPlayerController!.setLooping(true);

      if (mounted) {
        setState(() {
          _isInitializing = false;
        });
        // Автоматически запускаем видео если текущий элемент виден
        if (widget.isCurrent) {
          _videoPlayerController!.play();
        }
      }
    } catch (e) {
      print('Ошибка инициализации видео: $e');
      if (mounted) {
        setState(() {
          _videoError = true;
          _isInitializing = false;
        });
      }
      _videoPlayerController?.dispose();
      _videoPlayerController = null;
    }
  }
  
  void _pauseVideo() {
    if (_videoPlayerController != null && _videoPlayerController!.value.isInitialized) {
      _videoPlayerController!.pause();
    }
  }

  void _playVideo() {
    if (_videoPlayerController != null && _videoPlayerController!.value.isInitialized) {
      _videoPlayerController!.play();
    } else if (widget.project.videoUrl != null && 
               widget.project.videoUrl!.isNotEmpty &&
               !_isInitializing &&
               !_videoError) {
      _initializeVideoPlayer();
    }
  }

  void _togglePlayPause() {
    if (_videoPlayerController != null && _videoPlayerController!.value.isInitialized) {
      if (_videoPlayerController!.value.isPlaying) {
        _videoPlayerController!.pause();
        // Показываем анимированную иконку паузы
        setState(() {
          _showPauseIcon = true;
        });
        // Скрываем через 1 секунду
        Future.delayed(const Duration(milliseconds: 1000), () {
          if (mounted) {
            setState(() {
              _showPauseIcon = false;
            });
          }
        });
      } else {
        _videoPlayerController!.play();
        setState(() {
          _showPauseIcon = false;
        });
      }
    }
  }

  @override
  void dispose() {
    _videoPlayerController?.pause();
    _videoPlayerController?.dispose();
    super.dispose();
  }

  @override
  Widget build(BuildContext context) {
    final bottomInset = MediaQuery.of(context).padding.bottom;
    // Высота плавающего меню (капсула 60 + отступ 12) + системный bottom inset
    final navBarOverlayHeight = 60.0 + 12.0 + bottomInset;

    return GestureDetector(
      onDoubleTap: _toggleLike,
      onTap: () {
        // Пауза/воспроизведение по одному нажатию на видео
        if (widget.project.videoUrl != null && widget.project.videoUrl!.isNotEmpty) {
          _togglePlayPause();
        }
      },
      // Убираем фиксированный Container — Stack с fit: StackFit.expand сам заполнит viewport PageView
      child: Stack(
        fit: StackFit.expand,
        children: [
            // Основное медиа (видео или изображение)
            _buildMedia(),

            // Анимированная иконка паузы
            if (_showPauseIcon && widget.project.videoUrl != null && widget.project.videoUrl!.isNotEmpty)
              Center(
                child: AnimatedOpacity(
                  opacity: _showPauseIcon ? 1.0 : 0.0,
                  duration: const Duration(milliseconds: 200),
                  child: AnimatedScale(
                    scale: _showPauseIcon ? 1.0 : 0.8,
                    duration: const Duration(milliseconds: 200),
                    child: const Icon(
                      Icons.pause_circle_filled,
                      size: 80,
                      color: Colors.white,
                    ),
                  ),
                ),
              ),

            // Градиент снизу для читаемости текста — 40% высоты экрана, 70% непрозрачности внизу
            Positioned(
              bottom: 0,
              left: 0,
              right: 0,
              child: LayoutBuilder(
                builder: (context, constraints) {
                  final screenHeight = MediaQuery.of(context).size.height;
                  final gradientHeight = screenHeight * 0.4; // 40% высоты экрана
                  return Container(
                    height: gradientHeight,
                    decoration: BoxDecoration(
                      gradient: LinearGradient(
                        begin: Alignment.bottomCenter,
                        end: Alignment.topCenter,
                        colors: [
                          Colors.black.withOpacity(0.7), // 70% внизу
                          Colors.black.withOpacity(0.35),
                          Colors.transparent,
                        ],
                        stops: const [0.0, 0.6, 1.0],
                      ),
                    ),
                  );
                },
              ),
            ),

            // Информация о проекте справа
            Positioned(
              right: 12,
              bottom: 116 + navBarOverlayHeight, // отступ под плавающим меню (поднято выше)
              child: Column(
                mainAxisSize: MainAxisSize.min,
                children: [
                  // Аватар создателя
                  _buildCreatorAvatar(),
                  const SizedBox(height: 20),

                  // Лайк
                  _buildActionButton(
                    icon: _isLiked ? Icons.favorite : Icons.favorite_border,
                    color: _isLiked ? Colors.red : Colors.white,
                    count: widget.project.likesCount + (_isLiked ? 1 : 0),
                    onTap: _toggleLike,
                  ),
                  const SizedBox(height: 20),

                  // Комментарии
                  _buildActionButton(
                    icon: Icons.comment,
                    count: widget.project.commentsCount,
                    onTap: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (context) => CommentsScreen(
                            projectId: widget.project.id,
                          ),
                        ),
                      );
                    },
                  ),
                  const SizedBox(height: 20),

                  // Волонтерство
                  _buildActionButton(
                    icon: Icons.volunteer_activism,
                    count: widget.project.volunteersCount,
                    onTap: () {
                      Navigator.push(
                        context,
                        MaterialPageRoute(
                          builder: (context) => VolunteerJoinScreen(
                            projectId: widget.project.id,
                          ),
                        ),
                      );
                    },
                  ),
                  const SizedBox(height: 20),

                  // Поделиться
                  _buildActionButton(
                    icon: Icons.share,
                    onTap: () {
                      // TODO: Реализовать шаринг
                    },
                  ),
                ],
              ),
            ),

            // Информация о проекте снизу
            Positioned(
              left: 12,
              bottom: 28 + navBarOverlayHeight, // отступ под плавающим меню (поднято выше)
              right: 80,
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                mainAxisSize: MainAxisSize.min,
                children: [
                  // Название создателя
                  if (widget.project.creatorName != null)
                    Row(
                      children: [
                        Text(
                          '@${widget.project.creatorName}',
                          style: const TextStyle(
                            color: Colors.white,
                            fontSize: 16,
                            fontWeight: FontWeight.bold,
                            shadows: [
                              Shadow(
                                color: Colors.black87,
                                blurRadius: 4,
                              ),
                            ],
                          ),
                        ),
                      ],
                    ),
                  const SizedBox(height: 8),

                  // Название проекта
                  Text(
                    widget.project.title,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                      shadows: [
                        Shadow(
                          color: Colors.black87,
                          blurRadius: 4,
                        ),
                      ],
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 8),

                  // Описание (сокращенное)
                  Text(
                    widget.project.description,
                    style: const TextStyle(
                      color: Colors.white,
                      fontSize: 14,
                      shadows: [
                        Shadow(
                          color: Colors.black87,
                          blurRadius: 4,
                        ),
                      ],
                    ),
                    maxLines: 2,
                    overflow: TextOverflow.ellipsis,
                  ),
                  const SizedBox(height: 12),

                  // Прогресс волонтеров
                  Container(
                    padding: const EdgeInsets.all(12),
                    decoration: BoxDecoration(
                      color: Colors.black54,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      children: [
                        Row(
                          mainAxisAlignment: MainAxisAlignment.spaceBetween,
                          children: [
                            Text(
                              '${widget.project.volunteersCount}',
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 18,
                                fontWeight: FontWeight.bold,
                              ),
                            ),
                            Text(
                              'из ${widget.project.maxVolunteers} волонтеров',
                              style: const TextStyle(
                                color: Colors.white70,
                                fontSize: 14,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 8),
                        ClipRRect(
                          borderRadius: BorderRadius.circular(4),
                          child: LinearProgressIndicator(
                            value: widget.project.maxVolunteers > 0
                                ? widget.project.volunteersCount / widget.project.maxVolunteers
                                : 0,
                            minHeight: 6,
                            backgroundColor: Colors.white24,
                            valueColor: const AlwaysStoppedAnimation<Color>(
                              Colors.green,
                            ),
                          ),
                        ),
                        const SizedBox(height: 4),
                        Text(
                          '${widget.project.maxVolunteers > 0 ? ((widget.project.volunteersCount / widget.project.maxVolunteers) * 100).toStringAsFixed(1) : 0}% заполнено',
                          style: const TextStyle(
                            color: Colors.white70,
                            fontSize: 12,
                          ),
                        ),
                      ],
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
    );
  }

  Widget _buildMedia() {
    // ПРИОРИТЕТ: Если есть видео - всегда показываем видео (как в Reels)
    print('=== BUILD MEDIA ===');
    print('Project ID: ${widget.project.id}');
    print('Project videoUrl: ${widget.project.videoUrl}');
    print('Project imageUrls: ${widget.project.imageUrls}');
    print('Video controller exists: ${_videoPlayerController != null}');
    print('Video initialized: ${_videoPlayerController?.value.isInitialized ?? false}');
    print('Video error: $_videoError');
    print('Is initializing: $_isInitializing');

    if (widget.project.videoUrl != null && widget.project.videoUrl!.isNotEmpty) {
      print('>>> VIDEO URL DETECTED: ${widget.project.videoUrl}');

      // Если ошибка загрузки видео - показываем изображение как fallback
      if (_videoError) {
        print('Video error, showing image fallback');
        return _buildImageFallback();
      }

      // Если видео инициализировано - показываем видео
      if (_videoPlayerController != null && _videoPlayerController!.value.isInitialized) {
        print('Showing video player - initialized');
        // Полноэкранное видео как в Reels
        return SizedBox.expand(
          child: FittedBox(
            fit: BoxFit.cover,
            child: SizedBox(
              width: _videoPlayerController!.value.size.width,
              height: _videoPlayerController!.value.size.height,
              child: VideoPlayer(_videoPlayerController!),
            ),
          ),
        );
      } else {
        // Пока загружается видео - показываем placeholder с индикатором загрузки
        print('Video loading, showing placeholder. isInitializing: $_isInitializing');
        return Stack(
          fit: StackFit.expand,
          children: [
            // Фоновое изображение (thumbnail) если есть
            if (widget.project.imageUrls != null &&
                widget.project.imageUrls!.isNotEmpty)
              CachedNetworkImage(
                imageUrl: widget.project.imageUrls!.first,
                fit: BoxFit.cover,
                placeholder: (context, url) => Container(
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(
                      colors: [Color(0xFF003650), Color(0xFF001F2E)],
                    ),
                  ),
                  child: const Center(
                    child: LoadingAnimation(size: 30, color: Colors.white),
                  ),
                ),
                errorWidget: (context, url, error) => Container(
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(
                      colors: [Color(0xFF003650), Color(0xFF001F2E)],
                    ),
                  ),
                  child: const Icon(Icons.error, color: Colors.white),
                ),
              )
            else
              Container(
                decoration: const BoxDecoration(
                  gradient: LinearGradient(
                    colors: [Color(0xFF003650), Color(0xFF001F2E)],
                  ),
                ),
              ),
            // Индикатор загрузки видео поверх
            Container(
              color: Colors.black54,
              child: const Center(
                child: LoadingAnimation(
                  message: 'Загрузка видео...',
                  color: Colors.white,
                  size: 40,
                ),
              ),
            ),
          ],
        );
      }
    }

    // Если нет видео - показываем изображения
    return _buildImageFallback();
  }

  Widget _buildImageFallback() {
    if (widget.project.imageUrls != null &&
        widget.project.imageUrls!.isNotEmpty) {
      return CachedNetworkImage(
        imageUrl: widget.project.imageUrls!.first,
        fit: BoxFit.cover,
        placeholder: (context, url) => Container(
          color: Colors.grey[900],
          child: const Center(
            child: LoadingAnimation(size: 30, color: Colors.white),
          ),
        ),
        errorWidget: (context, url, error) => Container(
          color: Colors.grey[900],
          child: const Icon(Icons.error, color: Colors.white),
        ),
      );
    }

    // Если нет медиа - показываем градиент с текстом
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [
            Colors.blue[900]!,
            Colors.purple[900]!,
          ],
        ),
      ),
      child: Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            const Icon(Icons.image, size: 80, color: Colors.white54),
            const SizedBox(height: 16),
            Text(
              widget.project.title,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 24,
                fontWeight: FontWeight.bold,
              ),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildCreatorAvatar() {
    return GestureDetector(
      onTap: () {
        Navigator.push(
          context,
          MaterialPageRoute(
            builder: (context) => ProjectDetailScreen(
              projectId: widget.project.id,
            ),
          ),
        );
      },
      child: Container(
        width: 50,
        height: 50,
        decoration: BoxDecoration(
          shape: BoxShape.circle,
          color: Colors.black54,
          border: Border.all(color: Colors.white, width: 2),
          boxShadow: [
            BoxShadow(
              color: Colors.black.withOpacity(0.3),
              blurRadius: 4,
            ),
          ],
        ),
        child: const Icon(
          Icons.info_outline,
          color: Colors.white,
          size: 28,
        ),
      ),
    );
  }

  Widget _buildActionButton({
    required IconData icon,
    required VoidCallback onTap,
    int count = 0,
    Color color = Colors.white,
  }) {
    return Column(
      mainAxisSize: MainAxisSize.min,
      children: [
        GestureDetector(
          onTap: onTap,
          child: Container(
            padding: const EdgeInsets.all(12),
            decoration: BoxDecoration(
              color: Colors.black54,
              shape: BoxShape.circle,
            ),
            child: Icon(icon, color: color, size: 28),
          ),
        ),
        if (count > 0) ...[
          const SizedBox(height: 4),
          Text(
            _formatCount(count),
            style: const TextStyle(
              color: Colors.white,
              fontSize: 12,
              fontWeight: FontWeight.bold,
              shadows: [
                Shadow(
                  color: Colors.black87,
                  blurRadius: 4,
                ),
              ],
            ),
          ),
        ],
      ],
    );
  }

  String _formatCount(int count) {
    if (count >= 1000000) {
      return '${(count / 1000000).toStringAsFixed(1)}M';
    } else if (count >= 1000) {
      return '${(count / 1000).toStringAsFixed(1)}K';
    }
    return count.toString();
  }

  Future<void> _toggleLike() async {
    final authProvider = context.read<AuthProvider>();
    if (!authProvider.isAuthenticated || authProvider.user == null) {
      ScaffoldMessenger.of(context).showSnackBar(
        const SnackBar(content: Text('Необходима авторизация')),
      );
      return;
    }

    setState(() {
      _isLiked = !_isLiked;
    });

    try {
      if (_isLiked) {
        await _projectService.likeProject(
          widget.project.id,
          authProvider.user!.id,
        );
      } else {
        await _projectService.unlikeProject(
          widget.project.id,
          authProvider.user!.id,
        );
      }
    } catch (e) {
      setState(() {
        _isLiked = !_isLiked;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text('Ошибка: $e')),
        );
      }
    }
  }
}
