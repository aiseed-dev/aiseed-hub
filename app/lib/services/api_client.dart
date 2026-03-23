import 'package:dio/dio.dart';
import 'package:aiseed_hub/services/database_service.dart';

class ApiClient {
  static const String baseUrl = 'https://hub.aiseed.jp/api/v1';

  // Singleton
  static final ApiClient _instance = ApiClient._internal();
  factory ApiClient() => _instance;

  final Dio _dio;
  String? _sessionToken;
  bool _restored = false;

  ApiClient._internal()
      : _dio = Dio(BaseOptions(
          baseUrl: baseUrl,
          connectTimeout: const Duration(seconds: 10),
          receiveTimeout: const Duration(seconds: 10),
        ));

  bool get isSignedIn => _sessionToken != null;

  Future<void> restoreSession() async {
    if (_restored) return;
    _sessionToken = await DatabaseService.getSession('session_token');
    _restored = true;
  }

  void setSessionToken(String token) {
    _sessionToken = token;
    _restored = true;
    DatabaseService.setSession('session_token', token);
  }

  void clearSessionToken() {
    _sessionToken = null;
    _restored = false;
    DatabaseService.deleteSession('session_token');
  }

  Options get _authHeaders => Options(
        headers: {
          if (_sessionToken != null) 'Authorization': 'Bearer $_sessionToken',
        },
      );

  // --- Auth ---

  Future<Map<String, dynamic>> signIn(String provider, String idToken) async {
    final response = await _dio.post('/auth/signin', data: {
      'provider': provider,
      'id_token': idToken,
    });
    return response.data as Map<String, dynamic>;
  }

  Future<void> registerDeviceToken(String osType, String deviceToken) async {
    await _dio.post('/auth/token',
        data: {'os_type': osType, 'device_token': deviceToken},
        options: _authHeaders);
  }

  // --- Feed ---

  Future<List<dynamic>> getFeed({int limit = 20, String? before}) async {
    final response = await _dio.get(
      '/feed',
      queryParameters: {
        'limit': limit,
        if (before != null) 'before': before,
      },
      options: _authHeaders,
    );
    return (response.data['items'] as List<dynamic>?) ?? [];
  }

  // --- Discover ---

  Future<List<dynamic>> discover({
    String? region,
    String? category,
    String sort = 'recent',
    int limit = 20,
  }) async {
    final response = await _dio.get('/discover', queryParameters: {
      if (region != null) 'region': region,
      if (category != null) 'category': category,
      'sort': sort,
      'limit': limit,
    });
    return response.data as List<dynamic>;
  }

  // --- Makers ---

  Future<Map<String, dynamic>> getMaker(String makerId) async {
    final response = await _dio.get('/makers/$makerId');
    return response.data as Map<String, dynamic>;
  }

  Future<List<dynamic>> listMakers({int limit = 20}) async {
    final response = await _dio.get('/makers', queryParameters: {'limit': limit});
    return response.data as List<dynamic>;
  }

  // --- Follow ---

  Future<bool> isFollowing(String makerId) async {
    try {
      final response = await _dio.get('/follow/$makerId/status',
          options: _authHeaders);
      return response.data['following'] as bool? ?? false;
    } catch (e) {
      return false;
    }
  }

  Future<void> follow(String makerId) async {
    await _dio.post('/follow/$makerId', options: _authHeaders);
  }

  Future<void> unfollow(String makerId) async {
    await _dio.delete('/follow/$makerId', options: _authHeaders);
  }
}
