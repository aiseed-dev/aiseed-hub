class FeedItem {
  final String type; // "blog" or "event"
  final FeedMaker maker;
  final String title;
  final String? excerpt;
  final String? url;
  final String? thumbnail;
  final String? date;
  final String? publishedAt;

  FeedItem({
    required this.type,
    required this.maker,
    required this.title,
    this.excerpt,
    this.url,
    this.thumbnail,
    this.date,
    this.publishedAt,
  });

  factory FeedItem.fromJson(Map<String, dynamic> json) {
    return FeedItem(
      type: json['type'] as String,
      maker: FeedMaker.fromJson(json['maker'] as Map<String, dynamic>),
      title: json['title'] as String,
      excerpt: json['excerpt'] as String?,
      url: json['url'] as String?,
      thumbnail: json['thumbnail'] as String?,
      date: json['date'] as String?,
      publishedAt: json['published_at'] as String?,
    );
  }
}

class FeedMaker {
  final String id;
  final String name;
  final String? avatar;

  FeedMaker({required this.id, required this.name, this.avatar});

  factory FeedMaker.fromJson(Map<String, dynamic> json) {
    return FeedMaker(
      id: json['id'] as String,
      name: json['name'] as String,
      avatar: json['avatar'] as String?,
    );
  }
}
