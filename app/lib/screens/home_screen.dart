import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:aiseed_hub/models/feed_item.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/widgets/feed_item_card.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen> {
  final ApiClient _api = ApiClient();
  List<FeedItem> _items = [];
  bool _loading = true;
  String? _error;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    setState(() {
      _loading = true;
      _error = null;
    });

    await _api.restoreSession();

    if (!_api.isSignedIn) {
      if (!mounted) return;
      setState(() {
        _loading = false;
        _items = [];
      });
      return;
    }

    try {
      final data = await _api.getFeed();
      if (!mounted) return;
      setState(() {
        _items = data.map((e) => FeedItem.fromJson(e as Map<String, dynamic>)).toList();
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() {
        _error = '読み込みに失敗しました';
        _loading = false;
      });
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('aiseed hub')),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (_error != null) {
      return Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(_error!, style: const TextStyle(color: Colors.grey)),
            const SizedBox(height: 8),
            TextButton(onPressed: _load, child: const Text('再試行')),
          ],
        ),
      );
    }

    if (!_api.isSignedIn) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.rss_feed, size: 64, color: Colors.grey),
            SizedBox(height: 16),
            Text('フォロー中の作り手の新着情報',
                style: TextStyle(fontSize: 16, color: Colors.grey)),
            SizedBox(height: 8),
            Text('設定タブからサインインしてください',
                style: TextStyle(color: Colors.grey)),
          ],
        ),
      );
    }

    if (_items.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.rss_feed, size: 64, color: Colors.grey),
            SizedBox(height: 16),
            Text('まだ新着情報がありません',
                style: TextStyle(fontSize: 16, color: Colors.grey)),
            SizedBox(height: 8),
            Text('発見タブから作り手をフォローしましょう',
                style: TextStyle(color: Colors.grey)),
          ],
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.builder(
        itemCount: _items.length,
        itemBuilder: (context, index) {
          final item = _items[index];
          return FeedItemCard(
            item: item,
            onTap: () {
              if (item.url != null) {
                launchUrl(Uri.parse(item.url!));
              }
            },
          );
        },
      ),
    );
  }
}
