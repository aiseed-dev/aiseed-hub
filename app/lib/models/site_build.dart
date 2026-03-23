class SiteBuildResult {
  final String buildId;
  final String status; // building | complete | failed
  final String? siteUrl;
  final List<String>? pages;
  final String? error;

  SiteBuildResult({
    required this.buildId,
    required this.status,
    this.siteUrl,
    this.pages,
    this.error,
  });

  factory SiteBuildResult.fromJson(Map<String, dynamic> json) {
    return SiteBuildResult(
      buildId: json['build_id'] as String,
      status: json['status'] as String,
      siteUrl: json['site_url'] as String?,
      pages: (json['pages'] as List<dynamic>?)?.cast<String>(),
      error: json['error'] as String?,
    );
  }

  bool get isBuilding => status == 'building';
  bool get isComplete => status == 'complete';
  bool get isFailed => status == 'failed';
}

class SiteData {
  final String makerId;
  final String template;
  final String style;
  final String colorTheme;
  final Map<String, dynamic> data;
  final String? siteUrl;

  SiteData({
    required this.makerId,
    required this.template,
    required this.style,
    required this.colorTheme,
    required this.data,
    this.siteUrl,
  });

  factory SiteData.fromJson(Map<String, dynamic> json) {
    return SiteData(
      makerId: json['maker_id'] as String,
      template: json['template'] as String,
      style: json['style'] as String,
      colorTheme: json['color_theme'] as String,
      data: json['data'] as Map<String, dynamic>,
      siteUrl: json['site_url'] as String?,
    );
  }
}

class ImageUploadResult {
  final String imageId;
  final String url;
  final int width;
  final int height;

  ImageUploadResult({
    required this.imageId,
    required this.url,
    required this.width,
    required this.height,
  });

  factory ImageUploadResult.fromJson(Map<String, dynamic> json) {
    return ImageUploadResult(
      imageId: json['image_id'] as String,
      url: json['url'] as String,
      width: json['width'] as int,
      height: json['height'] as int,
    );
  }
}
