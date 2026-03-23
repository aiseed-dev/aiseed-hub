class Maker {
  final String makerId;
  final String name;
  final String? description;
  final String? avatarUrl;
  final String? region;
  final String? category;
  final String siteUrl;
  final int followerCount;
  final List<Product> products;

  Maker({
    required this.makerId,
    required this.name,
    this.description,
    this.avatarUrl,
    this.region,
    this.category,
    required this.siteUrl,
    this.followerCount = 0,
    this.products = const [],
  });

  factory Maker.fromJson(Map<String, dynamic> json) {
    return Maker(
      makerId: json['maker_id'] as String,
      name: json['name'] as String,
      description: json['description'] as String?,
      avatarUrl: json['avatar_url'] as String?,
      region: json['region'] as String?,
      category: json['category'] as String?,
      siteUrl: json['site_url'] as String,
      followerCount: json['follower_count'] as int? ?? 0,
      products: (json['products'] as List<dynamic>?)
              ?.map((e) => Product.fromJson(e as Map<String, dynamic>))
              .toList() ??
          [],
    );
  }
}

class Product {
  final String id;
  final String name;
  final String? description;
  final String? price;
  final String? season;
  final String? thumbnail;

  Product({
    required this.id,
    required this.name,
    this.description,
    this.price,
    this.season,
    this.thumbnail,
  });

  factory Product.fromJson(Map<String, dynamic> json) {
    return Product(
      id: json['id'] as String,
      name: json['name'] as String,
      description: json['description'] as String?,
      price: json['price'] as String?,
      season: json['season'] as String?,
      thumbnail: json['thumbnail'] as String?,
    );
  }
}
