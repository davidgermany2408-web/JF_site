import '../config/env.dart';

String _normalizeVideoUrl(String url) {
  // Если URL уже полный (начинается с http), возвращаем как есть
  if (url.startsWith('http://') || url.startsWith('https://')) {
    return url;
  }
  
  // Если URL начинается с /videos/, заменяем на /uploads/videos/
  if (url.startsWith('/videos/')) {
    return '${Env.apiBaseUrl}/uploads/videos/${url.split('/').last}';
  }
  
  // Если URL начинается с /uploads/videos/, добавляем base URL
  if (url.startsWith('/uploads/videos/')) {
    return '${Env.apiBaseUrl}$url';
  }
  
  // Если URL просто имя файла, добавляем полный путь
  if (!url.contains('/')) {
    return '${Env.apiBaseUrl}/uploads/videos/$url';
  }
  
  // Если URL содержит /videos/ в середине, заменяем на /uploads/videos/
  if (url.contains('/videos/')) {
    return url.replaceAll('/videos/', '/uploads/videos/').replaceFirst(RegExp(r'^/'), '${Env.apiBaseUrl}/');
  }
  
  // Иначе добавляем base URL
  return '${Env.apiBaseUrl}${url.startsWith('/') ? '' : '/'}$url';
}

class Project {
  final String id;
  final String title;
  final String description;
  final double goal;
  final double current;
  final String category;
  final String? videoUrl;
  final List<String>? imageUrls;
  final String creatorId;
  final String? creatorName;
  final String? creatorAvatar;
  final bool isPublished;
  final String moderationStatus;
  final int likesCount;
  final int commentsCount;
  final int supportersCount;
  final DateTime? deadline;
  final DateTime createdAt;
  final DateTime updatedAt;

  Project({
    required this.id,
    required this.title,
    required this.description,
    required this.goal,
    required this.current,
    required this.category,
    this.videoUrl,
    this.imageUrls,
    required this.creatorId,
    this.creatorName,
    this.creatorAvatar,
    required this.isPublished,
    required this.moderationStatus,
    required this.likesCount,
    required this.commentsCount,
    required this.supportersCount,
    this.deadline,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Project.fromJson(Map<String, dynamic> json) {
    return Project(
      id: json['id'] as String,
      title: json['title'] as String,
      description: json['description'] as String,
      goal: (json['goal'] as num).toDouble(),
      current: (json['current'] as num).toDouble(),
      category: json['category'] as String,
      videoUrl: json['video_url'] != null && json['video_url'].toString().isNotEmpty 
          ? _normalizeVideoUrl(json['video_url'].toString())
          : null,
      imageUrls: json['image_urls'] != null 
          ? List<String>.from(json['image_urls'] as List) 
          : null,
      creatorId: json['creator_id'] as String,
      creatorName: json['creator_name'] as String?,
      creatorAvatar: json['creator_avatar'] as String?,
      isPublished: json['is_published'] as bool,
      moderationStatus: json['moderation_status'] as String,
      likesCount: json['likes_count'] as int,
      commentsCount: json['comments_count'] as int,
      supportersCount: json['supporters_count'] as int,
      deadline: json['deadline'] != null ? DateTime.parse(json['deadline'] as String) : null,
      createdAt: DateTime.parse(json['created_at'] as String),
      updatedAt: DateTime.parse(json['updated_at'] as String),
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'title': title,
      'description': description,
      'goal': goal,
      'current': current,
      'category': category,
      'video_url': videoUrl,
      'image_urls': imageUrls,
      'creator_id': creatorId,
      'creator_name': creatorName,
      'creator_avatar': creatorAvatar,
      'is_published': isPublished,
      'moderation_status': moderationStatus,
      'likes_count': likesCount,
      'comments_count': commentsCount,
      'supporters_count': supportersCount,
      'deadline': deadline?.toIso8601String(),
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
    };
  }

  double get progress => goal > 0 ? (current / goal * 100).clamp(0, 100) : 0;
}

