import 'dart:io';
import 'package:flutter/services.dart';
import 'package:aiseed_hub/services/api_client.dart';

/// Handles native push notification token retrieval and registration.
///
/// - iOS: Uses MethodChannel to call native Swift code for APNs token.
/// - Android: Uses MethodChannel to call native Kotlin code for FCM token.
///
/// The native side must implement the "aiseed_hub/push" channel with
/// a "getToken" method that returns the device token string.
class PushService {
  static const _channel = MethodChannel('aiseed_hub/push');

  /// Request notification permission, get device token, and register it
  /// with the server. Safe to call multiple times (idempotent on server).
  static Future<void> registerIfSignedIn() async {
    final api = ApiClient();
    if (!api.isSignedIn) return;

    try {
      final token = await _channel.invokeMethod<String>('getToken');
      if (token == null || token.isEmpty) return;

      final osType = Platform.isIOS ? 'ios' : 'android';
      await api.registerDeviceToken(osType, token);
    } on MissingPluginException {
      // Native side not yet implemented; skip silently
    } catch (_) {
      // Token retrieval or registration failed; non-fatal
    }
  }
}
