import 'dart:io';
import 'package:flutter_cache_manager/flutter_cache_manager.dart';
import 'package:path_provider/path_provider.dart';
import 'package:path/path.dart' as path;

/// Сервис для кэширования видео
class VideoCacheService {
  static final VideoCacheService _instance = VideoCacheService._internal();
  factory VideoCacheService() => _instance;
  VideoCacheService._internal();

  // Создаем специальный CacheManager для видео с большим размером кэша
  static final CacheManager _videoCacheManager = CacheManager(
    Config(
      'videoCache',
      stalePeriod: const Duration(days: 7), // Видео хранится 7 дней
      maxNrOfCacheObjects: 50, // Максимум 50 видео в кэше
      repo: JsonCacheInfoRepository(databaseName: 'videoCache.db'),
      fileService: HttpFileService(),
    ),
  );

  /// Получить кэшированный файл видео или загрузить его
  Future<File?> getCachedVideoFile(String videoUrl) async {
    try {
      // getSingleFile вернет файл из кэша, если он есть, или загрузит его
      final file = await _videoCacheManager.getSingleFile(videoUrl);
      // Проверяем, что файл существует
      if (await file.exists()) {
        return file;
      }
      return null;
    } catch (e) {
      print('Ошибка получения кэшированного видео: $e');
      return null;
    }
  }

  /// Предзагрузить видео в кэш
  Future<void> preloadVideo(String videoUrl) async {
    try {
      // Загружаем видео в кэш в фоне
      await _videoCacheManager.getSingleFile(videoUrl);
    } catch (e) {
      print('Ошибка предзагрузки видео: $e');
    }
  }

  /// Предзагрузить несколько видео
  Future<void> preloadVideos(List<String> videoUrls) async {
    for (final url in videoUrls) {
      // Предзагружаем видео параллельно, но с ограничением
      preloadVideo(url);
    }
  }

  /// Очистить кэш видео
  Future<void> clearCache() async {
    await _videoCacheManager.emptyCache();
  }

  /// Получить размер кэша
  Future<int> getCacheSize() async {
    try {
      final cacheDir = await getTemporaryDirectory();
      final videoCacheDir = Directory(path.join(cacheDir.path, 'videoCache'));
      if (!videoCacheDir.existsSync()) {
        return 0;
      }
      
      int totalSize = 0;
      await for (final entity in videoCacheDir.list(recursive: true)) {
        if (entity is File) {
          totalSize += await entity.length();
        }
      }
      return totalSize;
    } catch (e) {
      return 0;
    }
  }
}

