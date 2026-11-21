import '../config/env.dart';

String _normalizeImageUrl(String url) {
  // Используем ту же логику что и для видео
  return _normalizeVideoUrl(url);
}

String _normalizeVideoUrl(String url) {
  // Извлекаем filename из любого формата URL
  String? filename;

  // Если URL уже полный (начинается с http/https)
  if (url.startsWith('http://') || url.startsWith('https://')) {
    // Извлекаем filename из полного URL
    try {
      final uri = Uri.parse(url);
      final path = uri.path;
      // Ищем filename в пути
      if (path.contains('/uploads/videos/')) {
        filename = path.split('/uploads/videos/').last;
      } else if (path.contains('/videos/')) {
        filename = path.split('/videos/').last;
      } else if (path.contains('/uploads/images/')) {
        filename = path.split('/uploads/images/').last;
      } else if (path.contains('/images/')) {
        filename = path.split('/images/').last;
      } else {
        filename = path.split('/').last;
      }

      // Если filename найден, используем новый API endpoint
      if (filename != null && filename.isNotEmpty && !filename.contains('?')) {
        // Убираем query параметры если есть
        filename = filename.split('?').first;
        return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
      }
    } catch (e) {
      // Если не удалось распарсить, возвращаем как есть
      return url;
    }
  }

  // Если URL начинается с /uploads/videos/, извлекаем filename и конвертируем
  if (url.startsWith('/uploads/videos/')) {
    filename = url.split('/uploads/videos/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  // Если URL начинается с /videos/, извлекаем filename
  if (url.startsWith('/videos/')) {
    filename = url.split('/videos/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  // Если URL начинается с /uploads/images/, извлекаем filename
  if (url.startsWith('/uploads/images/')) {
    filename = url.split('/uploads/images/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  // Если URL начинается с /images/, извлекаем filename
  if (url.startsWith('/images/')) {
    filename = url.split('/images/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  // Если URL просто имя файла, используем новый API
  if (!url.contains('/')) {
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$url';
  }

  // Если URL содержит /uploads/videos/ или /videos/ в середине
  if (url.contains('/uploads/videos/')) {
    filename = url.split('/uploads/videos/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  if (url.contains('/videos/')) {
    filename = url.split('/videos/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  // Если URL содержит /uploads/images/ или /images/ в середине
  if (url.contains('/uploads/images/')) {
    filename = url.split('/uploads/images/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  if (url.contains('/images/')) {
    filename = url.split('/images/').last;
    return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
  }

  // Иначе пытаемся извлечь последнюю часть как filename
  final parts = url.split('/');
  if (parts.isNotEmpty) {
    filename = parts.last;
    if (filename.isNotEmpty && filename.contains('.')) {
      return '${Env.apiBaseUrl}/api/v1/media/by-filename/$filename';
    }
  }

  // Если ничего не подошло, возвращаем как есть (может быть это уже media_id)
  return url.startsWith('http') ? url : '${Env.apiBaseUrl}${url.startsWith('/') ? '' : '/'}$url';
}

class Project {
  final String id;
  final String title;
  final String description;
  // Для волонтерского проекта убраны поля goal, current, currency_code
  // Добавлены поля для волонтерства
  final int maxVolunteers;
  final int volunteersCount;
  final String volunteerType;
  final String? requirements;
  final String category;
  final String? videoUrl;
  final List<String>? imageUrls;
  final String creatorId;
  final String? creatorName;
  final String? creatorAvatar;
  final bool isPublished;
  final String moderationStatus;
  final String? moderationNotes;
  final int likesCount;
  final int commentsCount;
  // supporters_count заменяется на volunteers_count
  final DateTime? deadline;
  final DateTime createdAt;
  final DateTime updatedAt;

  Project({
    required this.id,
    required this.title,
    required this.description,
    required this.maxVolunteers,
    required this.volunteersCount,
    this.volunteerType = 'general',
    this.requirements,
    required this.category,
    this.videoUrl,
    this.imageUrls,
    required this.creatorId,
    this.creatorName,
    this.creatorAvatar,
      required this.isPublished,
      required this.moderationStatus,
      this.moderationNotes,
      required this.likesCount,
    required this.commentsCount,
    this.deadline,
    required this.createdAt,
    required this.updatedAt,
  });

  factory Project.fromJson(Map<String, dynamic> json) {
    return Project(
      id: json['id'] as String,
      title: json['title'] as String,
      description: json['description'] as String,
      maxVolunteers: json['max_volunteers'] as int? ?? 10,
      volunteersCount: json['volunteers_count'] as int? ?? 0,
      volunteerType: json['volunteer_type'] as String? ?? 'general',
      requirements: json['requirements'] as String?,
      category: json['category'] as String,
      videoUrl: json['video_url'] != null && json['video_url'].toString().isNotEmpty
          ? _normalizeVideoUrl(json['video_url'].toString())
          : null,
      imageUrls: json['image_urls'] != null
          ? (json['image_urls'] as List).map((url) => _normalizeImageUrl(url.toString())).toList()
          : null,
      creatorId: json['creator_id'] as String,
      creatorName: json['creator_name'] as String?,
      creatorAvatar: json['creator_avatar'] as String?,
      isPublished: json['is_published'] as bool,
      moderationStatus: json['moderation_status'] as String,
      moderationNotes: json['moderation_notes'] as String?,
      likesCount: json['likes_count'] as int,
      commentsCount: json['comments_count'] as int,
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
      'max_volunteers': maxVolunteers,
      'volunteers_count': volunteersCount,
      'volunteer_type': volunteerType,
      'requirements': requirements,
      'category': category,
      'video_url': videoUrl,
      'image_urls': imageUrls,
      'creator_id': creatorId,
      'creator_name': creatorName,
      'creator_avatar': creatorAvatar,
      'is_published': isPublished,
      'moderation_status': moderationStatus,
      'moderation_notes': moderationNotes,
      'likes_count': likesCount,
      'comments_count': commentsCount,
      'deadline': deadline?.toIso8601String(),
      'created_at': createdAt.toIso8601String(),
      'updated_at': updatedAt.toIso8601String(),
    };
  }

  // Для волонтерского проекта - процент заполнения волонтеров
  double get volunteersProgress => maxVolunteers > 0 ? (volunteersCount / maxVolunteers * 100).clamp(0, 100) : 0;

  bool get isFull => volunteersCount >= maxVolunteers;
}
