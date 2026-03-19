import 'package:dio/dio.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:firebase_messaging/firebase_messaging.dart';
import '../config/env.dart';

class PushNotificationService {
  PushNotificationService._();
  static final PushNotificationService instance = PushNotificationService._();

  late FirebaseMessaging _messaging;
  String? _fcmToken;

  static Future<void> firebaseBackgroundHandler(RemoteMessage message) async {
    await Firebase.initializeApp();
  }

  Future<void> initialize() async {
    await Firebase.initializeApp();

    _messaging = FirebaseMessaging.instance;

    FirebaseMessaging.onBackgroundMessage(firebaseBackgroundHandler);

    await _messaging.requestPermission(
      alert: true,
      announcement: false,
      badge: true,
      carPlay: false,
      criticalAlert: false,
      provisional: false,
      sound: true,
    );

    _fcmToken = await _messaging.getToken();

    _messaging.onTokenRefresh.listen((token) {
      _fcmToken = token;
    });
  }

  Future<void> syncTokenWithBackend(String authToken) async {
    final token = _fcmToken ?? await _messaging.getToken();
    if (token == null || token.isEmpty) return;

    final dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));
    await dio.post(
      '/api/v1/notifications/device-token',
      queryParameters: {'token': authToken},
      data: {'token': token, 'platform': 'android'},
    );
  }

  Future<void> unregisterTokenFromBackend(String authToken) async {
    final token = _fcmToken ?? await _messaging.getToken();
    if (token == null || token.isEmpty) return;

    final dio = Dio(BaseOptions(baseUrl: Env.apiBaseUrl));
    await dio.delete(
      '/api/v1/notifications/device-token',
      queryParameters: {'token': authToken, 'device_token': token},
    );
  }
}
