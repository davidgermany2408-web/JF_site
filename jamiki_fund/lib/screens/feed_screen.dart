import 'package:flutter/material.dart';
import 'package:provider/provider.dart';
import 'package:cached_network_image/cached_network_image.dart';
import 'package:video_player/video_player.dart';
import 'dart:io';
import '../providers/project_provider.dart';
import '../providers/auth_provider.dart';
import '../models/project.dart';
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
        _preloadNearbyVideos(0);
        Future.delayed(const Duration(milliseconds: 500), () {
          if (_reelKeys.containsKey(0)) {
            _reelKeys[0]?.currentState?._playVideo();
          }
        });
      });
    });
  }

  void _preloadNearbyVideos(int currentIndex, [List<Project>? projects]) {
    List<Project> projectsList;
    if (projects != null) {
      projectsList = projects;
    } else {
      final provider = Provider.of<ProjectProvider>(context, listen: false);
      projectsList = provider.projects.where((p) => p.isPublished && p.moderationStatus == 'approved').toList();
    }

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
    _stopAllVideos();
    _pageController.dispose();
    super.dispose();
  }

  void _stopAllVideos() {
    for (var key in _reelKeys.values) {
      key.currentState?._pauseVideo();
    }
  }

  void pauseAllVideos() {
    _stopAllVideos();
  }

  void resumeCurrentVideo() {
    if (_reelKeys.containsKey(_currentIndex)) {
      _reelKeys[_currentIndex]?.currentState?._playVideo();
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: const Color(0xFF001B2B),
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

          final publishedProjects = provider.projects
              .where((p) => p.isPublished && p.moderationStatus == 'approved')
              .toList();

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
                PageView.builder(
                  controller: _pageController,
                  scrollDirection: Axis.vertical,
                  itemCount: publishedProjects.length,
                  onPageChanged: (index) {
                    if (_reelKeys.containsKey(_currentIndex)) {
                      _reelKeys[_currentIndex]?.currentState?._pauseVideo();
                    }
                    setState(() {
                      _currentIndex = index;
                    });
                    _preloadNearbyVideos(index, _publishedProjects);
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
  bool _showPauseIcon = false;

  @override
  void initState() {
    super.initState();
  }

  @override
  void didUpdateWidget(_ReelItem oldWidget) {
    super.didUpdateWidget(oldWidget);
    if (widget.isCurrent != oldWidget.isCurrent) {
      if (widget.isCurrent) {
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

    if (!widget.isCurrent) {
      return;
    }

    final videoUrl = widget.project.videoUrl!;

    if (!videoUrl.startsWith('http://') && !videoUrl.startsWith('https://')) {
      if (mounted) {
        setState(() {
          _videoError = true;
        });
      }
      return;
    }

    if (videoUrl.contains('youtube.com') || videoUrl.contains('youtu.be')) {
      if (mounted) {
        setState(() {
          _videoError = true;
        });
      }
      return;
    }

    _isInitializing = true;
    if (mounted) {
      setState(() {});
    }

    try {
      File? cachedFile = await _videoCacheService.getCachedVideoFile(videoUrl);

      VideoPlayerController controller;
      if (cachedFile != null && await cachedFile.exists()) {
        controller = VideoPlayerController.file(
          cachedFile,
          videoPlayerOptions: VideoPlayerOptions(
            mixWithOthers: false,
            allowBackgroundPlayback: false,
          ),
        );
      } else {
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
        _videoCacheService.preloadVideo(videoUrl);
      }

      _videoPlayerController = controller;
      await _videoPlayerController!.initialize();
      _videoPlayerController!.setLooping(true);

      if (mounted) {
        setState(() {
          _isInitializing = false;
        });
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
        setState(() {
          _showPauseIcon = true;
        });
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
    final screenHeight = MediaQuery.of(context).size.height;
    final bottomInset = MediaQuery.of(context).padding.bottom;
    // Capsule nav bar: height 75 + bottom margin 12 + system nav bar inset
    final capsuleBottom = 12.0 + bottomInset;
    final capsuleTop = screenHeight - 75.0 - capsuleBottom;

    return GestureDetector(
      onDoubleTap: _toggleLike,
      onTap: () {
        if (widget.project.videoUrl != null && widget.project.videoUrl!.isNotEmpty) {
          _togglePlayPause();
        }
      },
      child: Stack(
        fit: StackFit.expand,
        children: [
          // Полноэкранное видео/изображение
          _buildMedia(),

          // Иконка паузы при тапе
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

          // ГРАДИЕНТ СВЕРХУ — ~150px для автора/никнейма (под статус-баром)
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: Container(
              height: 150,
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.topCenter,
                  end: Alignment.bottomCenter,
                  colors: [
                    Colors.black.withOpacity(0.6),
                    Colors.black.withOpacity(0.3),
                    Colors.transparent,
                  ],
                  stops: const [0.0, 0.7, 1.0],
                ),
              ),
            ),
          ),

          // ЛОГО JAMIKIFUND СЛЕВА СВЕРХУ (внутри градиента, с учётом статус-бара)
          Positioned(
            top: 0,
            left: 0,
            right: 0,
            child: SafeArea(
              bottom: false,
              child: Padding(
                padding: const EdgeInsets.fromLTRB(16, 8, 16, 0),
                child: Row(
                  children: [
                    // Логотип JamikiFund
                    Container(
                      width: 36,
                      height: 36,
                      decoration: BoxDecoration(
                        gradient: const LinearGradient(
                          colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                          begin: Alignment.topLeft,
                          end: Alignment.bottomRight,
                        ),
                        borderRadius: BorderRadius.circular(10),
                        boxShadow: [
                          BoxShadow(
                            color: const Color(0xFF33F0FA).withOpacity(0.5),
                            blurRadius: 12,
                            offset: const Offset(0, 4),
                          ),
                        ],
                      ),
                      child: const Center(
                        child: Icon(
                          Icons.volunteer_activism,
                          color: Colors.white,
                          size: 20,
                        ),
                      ),
                    ),
                    const SizedBox(width: 10),
                    const Text(
                      'JamikiFund',
                      style: TextStyle(
                        color: Colors.white,
                        fontSize: 20,
                        fontWeight: FontWeight.w700,
                        shadows: [
                          Shadow(color: Colors.black87, blurRadius: 4),
                        ],
                      ),
                    ),
                    const Spacer(),
                  ],
                ),
              ),
            ),
          ),

          // АВТОР СВЕРХУ СЛЕВА (под логотипом) — username + верификация
          Positioned(
            top: 85,
            left: 0,
            right: 0,
            child: Padding(
              padding: const EdgeInsets.fromLTRB(16, 0, 16, 0),
              child: Row(
                children: [
                  // Аватар автора
                  CircleAvatar(
                    radius: 18,
                    backgroundColor: Colors.grey[800],
                    backgroundImage: widget.project.creatorAvatar != null
                        ? CachedNetworkImageProvider(widget.project.creatorAvatar!)
                        : null,
                    child: widget.project.creatorAvatar == null
                        ? const Icon(Icons.person, size: 20, color: Colors.white70)
                        : null,
                  ),
                  const SizedBox(width: 10),
                  // Никнейм + верификация
                  Expanded(
                    child: Column(
                      crossAxisAlignment: CrossAxisAlignment.start,
                      mainAxisSize: MainAxisSize.min,
                      children: [
                        Row(
                          children: [
                            Flexible(
                              child: Text(
                                '@${widget.project.creatorName ?? 'user'}',
                                style: const TextStyle(
                                  color: Colors.white,
                                  fontSize: 15,
                                  fontWeight: FontWeight.w600,
                                  shadows: [
                                    Shadow(color: Colors.black87, blurRadius: 4),
                                  ],
                                ),
                                overflow: TextOverflow.ellipsis,
                              ),
                            ),
                            const SizedBox(width: 6),
                            // Звездочка верификации (как в инсте)
                            Container(
                              padding: const EdgeInsets.all(2),
                              decoration: BoxDecoration(
                                color: Colors.blue,
                                shape: BoxShape.circle,
                              ),
                              child: const Icon(
                                Icons.verified,
                                size: 12,
                                color: Colors.white,
                              ),
                            ),
                          ],
                        ),
                        const SizedBox(height: 2),
                        Text(
                          'JamikiFund • ${_formatDate(widget.project.createdAt)}',
                          style: TextStyle(
                            color: Colors.white.withOpacity(0.7),
                            fontSize: 12,
                            shadows: [
                              Shadow(color: Colors.black87, blurRadius: 2),
                            ],
                          ),
                        ),
                      ],
                    ),
                  ),
                  // Кнопка "Подписаться" / "Following"
                  _buildFollowButton(),
                ],
              ),
            ),
          ),

          // ПРАВАЯ КОЛОНКА ДЕЙСТВИЙ (Like, Comment, Support, Share, More)
          // Темные полупрозрачные круглые кнопки ~52dp каждая
          // Позиционируем относительно верха капсулы (capsuleTop), чтобы не прыгать
          Positioned(
            right: 12,
            top: capsuleTop - 320, // 5 кнопок * 52 + 4 gaps * 20 + 16 + 24(avatar) ≈ 320dp выше капсулы
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                _ReelActionButton(
                  icon: _isLiked ? Icons.favorite : Icons.favorite_border,
                  count: widget.project.likesCount + (_isLiked ? 1 : 0),
                  isActive: _isLiked,
                  activeColor: Colors.red,
                  onTap: _toggleLike,
                ),
                const SizedBox(height: 20),
                _ReelActionButton(
                  icon: Icons.mode_comment_outlined,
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
                _ReelActionButton(
                  icon: Icons.volunteer_activism_outlined,
                  count: widget.project.volunteersCount,
                  label: 'Поддержать',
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
                _ReelActionButton(
                  icon: Icons.share_outlined,
                  onTap: () {
                    // TODO: Share
                  },
                ),
                const SizedBox(height: 20),
                _ReelActionButton(
                  icon: Icons.more_horiz,
                  onTap: () {
                    // TODO: More options
                  },
                ),
                const SizedBox(height: 16),
                // Аватар автора внизу правой колонки (как в Reels)
                CircleAvatar(
                  radius: 24,
                  backgroundColor: Colors.grey[800],
                  backgroundImage: widget.project.creatorAvatar != null
                      ? CachedNetworkImageProvider(widget.project.creatorAvatar!)
                      : null,
                  child: widget.project.creatorAvatar == null
                      ? const Icon(Icons.person, size: 26, color: Colors.white70)
                      : null,
                ),
              ],
            ),
          ),

          // НИЖНИЙ ГРАДИЕНТ (40% высоты экрана) для читаемости текста
          // Начинается от capsuleTop и идёт вверх на 40% экрана
          Positioned(
            bottom: capsuleBottom + 75.0, // capsuleBottom + capsuleHeight = top of capsule
            left: 0,
            right: 0,
            height: screenHeight * 0.4,
            child: Container(
              decoration: BoxDecoration(
                gradient: LinearGradient(
                  begin: Alignment.bottomCenter,
                  end: Alignment.topCenter,
                  colors: [
                    Colors.black.withOpacity(0.85),
                    Colors.black.withOpacity(0.5),
                    Colors.transparent,
                  ],
                  stops: const [0.0, 0.5, 1.0],
                ),
              ),
            ),
          ),

          // НИЖНИЙ БЛОК ИНФОРМАЦИИ (как в Instagram Reels)
          // Слева: author (@handle), title, description, progress card
          // Позиционируем над капсулой с отступом
          Positioned(
            left: 16,
            right: 80, // отступ под правую колонку
            bottom: capsuleBottom + 75.0 + 16, // capsule top + small gap
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              mainAxisSize: MainAxisSize.min,
              children: [
                // Автор + заголовок проекта
                Row(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Expanded(
                      child: Column(
                        crossAxisAlignment: CrossAxisAlignment.start,
                        children: [
                          // Никнейм + название проекта
                          RichText(
                            text: TextSpan(
                              style: const TextStyle(
                                color: Colors.white,
                                fontSize: 15,
                                height: 1.3,
                                shadows: [Shadow(color: Colors.black87, blurRadius: 4)],
                              ),
                              children: [
                                TextSpan(
                                  text: '@${widget.project.creatorName ?? 'user'} ',
                                  style: const TextStyle(fontWeight: FontWeight.w600),
                                ),
                                TextSpan(
                                  text: widget.project.title,
                                  style: const TextStyle(fontWeight: FontWeight.w400),
                                ),
                              ],
                            ),
                            maxLines: 2,
                            overflow: TextOverflow.ellipsis,
                          ),
                          const SizedBox(height: 8),
                          // Описание
                          Text(
                            widget.project.description,
                            style: TextStyle(
                              color: Colors.white.withOpacity(0.9),
                              fontSize: 14,
                              height: 1.4,
                              shadows: [Shadow(color: Colors.black87, blurRadius: 3)],
                            ),
                            maxLines: 3,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: 12),
                // Прогресс волонтеров (карточка)
                _buildVolunteerProgressCard(),
                const SizedBox(height: 8),
                // Хэштеги / категория (как в Reels)
                if (widget.project.category != null)
                  _buildCategoryTag(),
              ],
            ),
          ),

          // ИНДИКАТОР ПРОГРЕССА ВИДЕО (тонкая линия снизу экрана, над капсулой)
          if (widget.project.videoUrl != null && widget.project.videoUrl!.isNotEmpty)
            Positioned(
              bottom: capsuleBottom + 75.0, // top of capsule
              left: 0,
              right: 0,
              child: _VideoProgressIndicator(
                controller: _videoPlayerController,
              ),
            ),
        ],
      ),
    );
  }

  Widget _buildMedia() {
    if (widget.project.videoUrl != null && widget.project.videoUrl!.isNotEmpty) {
      if (_videoError) {
        return _buildImageFallback();
      }

      if (_videoPlayerController != null && _videoPlayerController!.value.isInitialized) {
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
        return Stack(
          fit: StackFit.expand,
          children: [
            if (widget.project.imageUrls != null && widget.project.imageUrls!.isNotEmpty)
              CachedNetworkImage(
                imageUrl: widget.project.imageUrls!.first,
                fit: BoxFit.cover,
                placeholder: (context, url) => Container(
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(
                      colors: [Color(0xFF003650), Color(0xFF001F2E)],
                    ),
                  ),
                  child: const Center(child: LoadingAnimation(size: 30, color: Colors.white)),
                ),
                errorWidget: (context, url, error) => Container(
                  decoration: const BoxDecoration(
                    gradient: LinearGradient(colors: [Color(0xFF003650), Color(0xFF001F2E)]),
                  ),
                  child: const Icon(Icons.error, color: Colors.white),
                ),
              )
            else
              Container(
                decoration: const BoxDecoration(
                  gradient: LinearGradient(colors: [Color(0xFF003650), Color(0xFF001F2E)]),
                ),
              ),
            Container(
              color: Colors.black54,
              child: const Center(
                child: LoadingAnimation(message: 'Загрузка видео...', color: Colors.white, size: 40),
              ),
            ),
          ],
        );
      }
    }
    return _buildImageFallback();
  }

  Widget _buildImageFallback() {
    if (widget.project.imageUrls != null && widget.project.imageUrls!.isNotEmpty) {
      return CachedNetworkImage(
        imageUrl: widget.project.imageUrls!.first,
        fit: BoxFit.cover,
        placeholder: (context, url) => Container(
          color: Colors.grey[900],
          child: const Center(child: LoadingAnimation(size: 30, color: Colors.white)),
        ),
        errorWidget: (context, url, error) => Container(
          color: Colors.grey[900],
          child: const Icon(Icons.error, color: Colors.white),
        ),
      );
    }
    return Container(
      decoration: BoxDecoration(
        gradient: LinearGradient(
          begin: Alignment.topLeft,
          end: Alignment.bottomRight,
          colors: [Colors.blue[900]!, Colors.purple[900]!],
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
              style: const TextStyle(color: Colors.white, fontSize: 24, fontWeight: FontWeight.bold),
              textAlign: TextAlign.center,
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildFollowButton() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 16, vertical: 6),
      decoration: BoxDecoration(
        color: Colors.white,
        borderRadius: BorderRadius.circular(8),
      ),
      child: const Text(
        'Подписаться',
        style: TextStyle(
          color: Colors.black,
          fontSize: 13,
          fontWeight: FontWeight.w600,
        ),
      ),
    );
  }

  Widget _buildVolunteerProgressCard() {
    final progress = widget.project.maxVolunteers > 0
        ? widget.project.volunteersCount / widget.project.maxVolunteers
        : 0.0;
    final percent = (progress * 100).toStringAsFixed(1);

    return Container(
      padding: const EdgeInsets.all(12),
      decoration: BoxDecoration(
        color: Colors.black.withOpacity(0.5),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.white.withOpacity(0.1)),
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
                '$percent%',
                style: const TextStyle(
                  color: Colors.green,
                  fontSize: 14,
                  fontWeight: FontWeight.w600,
                ),
              ),
            ],
          ),
          const SizedBox(height: 8),
          ClipRRect(
            borderRadius: BorderRadius.circular(4),
            child: LinearProgressIndicator(
              value: progress,
              minHeight: 6,
              backgroundColor: Colors.white.withOpacity(0.2),
              valueColor: const AlwaysStoppedAnimation<Color>(Colors.green),
            ),
          ),
          const SizedBox(height: 4),
          Text(
            'из ${widget.project.maxVolunteers} волонтеров • $percent% заполнено',
            style: TextStyle(
              color: Colors.white.withOpacity(0.7),
              fontSize: 12,
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildCategoryTag() {
    return Container(
      padding: const EdgeInsets.symmetric(horizontal: 10, vertical: 4),
      decoration: BoxDecoration(
        color: Colors.white.withOpacity(0.15),
        borderRadius: BorderRadius.circular(20),
      ),
      child: Row(
        mainAxisSize: MainAxisSize.min,
        children: [
          const Icon(Icons.local_fire_department, size: 14, color: Colors.orange),
          const SizedBox(width: 4),
          Text(
            widget.project.category!,
            style: const TextStyle(
              color: Colors.white,
              fontSize: 12,
              fontWeight: FontWeight.w500,
            ),
          ),
        ],
      ),
    );
  }

  String _formatCount(int count) {
    if (count >= 1000000) return '${(count / 1000000).toStringAsFixed(1)}M';
    if (count >= 1000) return '${(count / 1000).toStringAsFixed(1)}K';
    return count.toString();
  }

  String _formatDate(DateTime? date) {
    if (date == null) return '';
    final now = DateTime.now();
    final diff = now.difference(date);
    if (diff.inDays > 7) {
      return '${date.day}.${date.month}.${date.year}';
    } else if (diff.inDays > 0) {
      return '${diff.inDays}д назад';
    } else if (diff.inHours > 0) {
      return '${diff.inHours}ч назад';
    } else {
      return '${diff.inMinutes}м назад';
    }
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
        await _projectService.likeProject(widget.project.id, authProvider.user!.id);
      } else {
        await _projectService.unlikeProject(widget.project.id, authProvider.user!.id);
      }
    } catch (e) {
      setState(() {
        _isLiked = !_isLiked;
      });
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(SnackBar(content: Text('Ошибка: $e')));
      }
    }
  }
}

// Кнопка действия в правой колонке (как в Instagram Reels)
// Темная полупрозрачная круглая кнопка ~52dp
class _ReelActionButton extends StatelessWidget {
  final IconData icon;
  final int count;
  final bool isActive;
  final Color? activeColor;
  final String? label;
  final VoidCallback onTap;

  const _ReelActionButton({
    required this.icon,
    this.count = 0,
    this.isActive = false,
    this.activeColor,
    this.label,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return GestureDetector(
      onTap: onTap,
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            width: 52,
            height: 52,
            decoration: BoxDecoration(
              shape: BoxShape.circle,
              color: Colors.black.withOpacity(0.4),
              border: Border.all(color: Colors.white.withOpacity(0.1), width: 1),
            ),
            child: Center(
              child: Icon(
                icon,
                color: isActive ? (activeColor ?? Colors.red) : Colors.white,
                size: 28,
              ),
            ),
          ),
          if (count > 0) ...[
            const SizedBox(height: 4),
            Text(
              _formatCount(count),
              style: const TextStyle(
                color: Colors.white,
                fontSize: 12,
                fontWeight: FontWeight.w600,
                shadows: [Shadow(color: Colors.black87, blurRadius: 3)],
              ),
            ),
          ],
          if (label != null) ...[
            const SizedBox(height: 4),
            Text(
              label!,
              style: const TextStyle(
                color: Colors.white,
                fontSize: 12,
                fontWeight: FontWeight.w500,
                shadows: [Shadow(color: Colors.black87, blurRadius: 3)],
              ),
            ),
          ],
        ],
      ),
    );
  }

  String _formatCount(int count) {
    if (count >= 1000000) return '${(count / 1000000).toStringAsFixed(1)}M';
    if (count >= 1000) return '${(count / 1000).toStringAsFixed(1)}K';
    return count.toString();
  }
}

// Индикатор прогресса видео (тонкая линия как в Reels)
class _VideoProgressIndicator extends StatefulWidget {
  final VideoPlayerController? controller;

  const _VideoProgressIndicator({required this.controller});

  @override
  State<_VideoProgressIndicator> createState() => _VideoProgressIndicatorState();
}

class _VideoProgressIndicatorState extends State<_VideoProgressIndicator> {
  @override
  Widget build(BuildContext context) {
    if (widget.controller == null || !widget.controller!.value.isInitialized) {
      return const SizedBox(height: 2);
    }
    return AnimatedBuilder(
      animation: widget.controller!,
      builder: (context, child) {
        final progress = widget.controller!.value.position.inMilliseconds /
            (widget.controller!.value.duration.inMilliseconds > 0
                ? widget.controller!.value.duration.inMilliseconds
                : 1);
        return Container(
          height: 2,
          color: Colors.white.withOpacity(0.3),
          child: FractionallySizedBox(
            alignment: Alignment.centerLeft,
            widthFactor: progress.clamp(0.0, 1.0),
            child: Container(
              height: 2,
              decoration: BoxDecoration(
                gradient: const LinearGradient(
                  colors: [Color(0xFF33F0FA), Color(0xFF003650)],
                ),
                borderRadius: BorderRadius.circular(1),
              ),
            ),
          ),
        );
      },
    );
  }
}