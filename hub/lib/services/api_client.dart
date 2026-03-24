import 'dart:io';

import 'package:dio/dio.dart';
import 'package:hub/models/site_build.dart';
import 'package:hub/models/site_template.dart';
import 'package:hub/services/database_service.dart';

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
    return (response.data['makers'] as List<dynamic>?) ?? [];
  }

  // --- Makers ---

  Future<Map<String, dynamic>> getMaker(String makerId) async {
    final response = await _dio.get('/makers/$makerId');
    return response.data as Map<String, dynamic>;
  }

  Future<List<dynamic>> listMakers({int limit = 20}) async {
    final response = await _dio.get('/makers', queryParameters: {'limit': limit});
    return (response.data['makers'] as List<dynamic>?) ?? [];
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

  // --- Site Builder ---

  Future<List<SiteTemplate>> getTemplates() async {
    final response = await _dio.get('/sites/templates');
    final templates = response.data['templates'] as List;
    return templates
        .map((e) => SiteTemplate.fromJson(e as Map<String, dynamic>))
        .toList();
  }

  Future<SiteBuildResult> buildSite({
    required String makerId,
    required String template,
    required String style,
    required String colorTheme,
    required Map<String, dynamic> data,
    List<String> images = const [],
  }) async {
    final response = await _dio.post(
      '/sites/build',
      data: {
        'maker_id': makerId,
        'template': template,
        'style': style,
        'color_theme': colorTheme,
        'data': data,
        'images': images,
      },
      options: _authHeaders,
    );
    return SiteBuildResult.fromJson(response.data as Map<String, dynamic>);
  }

  Future<SiteBuildResult> getBuildStatus(String buildId) async {
    final response = await _dio.get(
      '/sites/builds/$buildId',
      options: _authHeaders,
    );
    return SiteBuildResult.fromJson(response.data as Map<String, dynamic>);
  }

  Future<SiteData?> getSiteData(String makerId) async {
    try {
      final response = await _dio.get(
        '/sites/$makerId/data',
        options: _authHeaders,
      );
      return SiteData.fromJson(response.data as Map<String, dynamic>);
    } on DioException catch (e) {
      if (e.response?.statusCode == 404) return null;
      rethrow;
    }
  }

  Future<SiteBuildResult> updateSite({
    required String makerId,
    required String template,
    required String style,
    required String colorTheme,
    required Map<String, dynamic> data,
    List<String> images = const [],
  }) async {
    final response = await _dio.put(
      '/sites/$makerId',
      data: {
        'maker_id': makerId,
        'template': template,
        'style': style,
        'color_theme': colorTheme,
        'data': data,
        'images': images,
      },
      options: _authHeaders,
    );
    return SiteBuildResult.fromJson(response.data as Map<String, dynamic>);
  }

  Future<void> deleteSite(String makerId) async {
    await _dio.delete('/sites/$makerId', options: _authHeaders);
  }

  Future<ImageUploadResult> uploadImage(File file, {String purpose = 'gallery'}) async {
    final formData = FormData.fromMap({
      'file': await MultipartFile.fromFile(file.path),
      'purpose': purpose,
    });
    final response = await _dio.post(
      '/sites/images/upload',
      data: formData,
      options: _authHeaders,
    );
    return ImageUploadResult.fromJson(response.data as Map<String, dynamic>);
  }
}
