import 'package:dio/dio.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import 'package:flutter/foundation.dart';
import 'package:flutter_local_notifications/flutter_local_notifications.dart';
import '../config/env.dart';

class PushNotificationService {
  PushNotificationService._();
  static final PushNotificationService instance = PushNotificationService._();

  FirebaseMessaging? _messaging;
  final FlutterLocalNotificationsPlugin _localNotifications =
      FlutterLocalNotificationsPlugin();
  String? _fcmToken;

  static Future<void> firebaseBackgroundHandler(RemoteMessage message) async {
    await Firebase.initializeApp();
  }

  Future<void> initialize() async {
    if (kIsWeb) return;

    await Firebase.initializeApp();

    _messaging = FirebaseMessaging.instance;
    await _initializeLocalNotifications();

    FirebaseMessaging.onBackgroundMessage(firebaseBackgroundHandler);

    final messaging = _messaging;
    if (messaging == null) return;

    await messaging.requestPermission(
      alert: true,
      announcement: false,
      badge: true,
      carPlay: false,
      criticalAlert: false,
      provisional: false,
      sound: true,
    );

    _fcmToken = await messaging.getToken();

    messaging.onTokenRefresh.listen((token) {
      _fcmToken = token;
    });

    // Show heads-up notification when app is in foreground.
    FirebaseMessaging.onMessage.listen((RemoteMessage message) async {
      await _showForegroundNotification(message);
    });
  }

  Future<void> _initializeLocalNotifications() async {
    const androidSettings = AndroidInitializationSettings('@mipmap/ic_launcher');
    const settings = InitializationSettings(android: androidSettings);
    await _localNotifications.initialize(settings);

    const channel = AndroidNotificationChannel(
      'jamiki_push_channel',
      'Jamiki Push Notifications',
      description: 'Push notifications from JamikiFund',
      importance: Importance.high,
    );

    final androidImpl = _localNotifications
        .resolvePlatformSpecificImplementation<AndroidFlutterLocalNotificationsPlugin>();
    await androidImpl?.createNotificationChannel(channel);
  }

  Future<void> _showForegroundNotification(RemoteMessage message) async {
    final notification = message.notification;
    if (notification == null) return;

    const androidDetails = AndroidNotificationDetails(
      'jamiki_push_channel',
      'Jamiki Push Notifications',
      channelDescription: 'Push notifications from JamikiFund',
      importance: Importance.high,
      priority: Priority.high,
    );

    const details = NotificationDetails(android: androidDetails);
    await _localNotifications.show(
      notification.hashCode,
      notification.title ?? 'JamikiFund',
      notification.body ?? '',
      details,
    );
  }

  Future<void> syncTokenWithBackend(String authToken) async {
    final messaging = _messaging;
    final token = _fcmToken ?? (messaging != null ? await messaging.getToken() : null);
    if (token == null || token.isEmpty) return;

    final dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));
    await dio.post(
      '/api/v1/notifications/device-token',
      queryParameters: {'token': authToken},
      data: {'token': token, 'platform': 'android'},
    );
  }

  Future<void> unregisterTokenFromBackend(String authToken) async {
    final messaging = _messaging;
    final token = _fcmToken ?? (messaging != null ? await messaging.getToken() : null);
    if (token == null || token.isEmpty) return;

    final dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));
    await dio.delete(
      '/api/v1/notifications/device-token',
      queryParameters: {'token': authToken, 'device_token': token},
    );
  }
}
