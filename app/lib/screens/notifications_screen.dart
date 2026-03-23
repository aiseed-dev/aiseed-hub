import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:aiseed_hub/services/api_client.dart';

class NotificationsScreen extends StatefulWidget {
  const NotificationsScreen({super.key});

  @override
  State<NotificationsScreen> createState() => _NotificationsScreenState();
}

class _NotificationsScreenState extends State<NotificationsScreen> {
  final ApiClient _api = ApiClient();
  List<Map<String, dynamic>> _notifications = [];
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    await _api.restoreSession();

    if (!_api.isSignedIn) {
      setState(() => _loading = false);
      return;
    }

    // Notifications come from push / feed for now
    // When a dedicated notifications endpoint is added, use it here
    setState(() {
      _notifications = [];
      _loading = false;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('通知')),
      body: _buildBody(),
    );
  }

  Widget _buildBody() {
    if (_loading) {
      return const Center(child: CircularProgressIndicator());
    }

    if (!_api.isSignedIn) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.notifications_none, size: 64, color: Colors.grey),
            SizedBox(height: 16),
            Text('設定タブからサインインしてください',
                style: TextStyle(color: Colors.grey)),
          ],
        ),
      );
    }

    if (_notifications.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.notifications_none, size: 64, color: Colors.grey),
            SizedBox(height: 16),
            Text('通知はまだありません',
                style: TextStyle(fontSize: 16, color: Colors.grey)),
            SizedBox(height: 8),
            Text('フォロー中の作り手からのお知らせがここに届きます',
                style: TextStyle(color: Colors.grey)),
          ],
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.builder(
        itemCount: _notifications.length,
        itemBuilder: (context, index) {
          final n = _notifications[index];
          return ListTile(
            leading: const Icon(Icons.campaign),
            title: Text(n['title'] as String? ?? ''),
            subtitle: Text(n['body'] as String? ?? ''),
            onTap: () {
              final url = n['url'] as String?;
              if (url != null) launchUrl(Uri.parse(url));
            },
          );
        },
      ),
    );
  }
}
