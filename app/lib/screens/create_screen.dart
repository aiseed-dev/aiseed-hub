import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:aiseed_hub/models/site_build.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/screens/site_builder/template_select_screen.dart';
import 'package:aiseed_hub/screens/site_builder/basic_info_screen.dart';

class CreateScreen extends StatefulWidget {
  const CreateScreen({super.key});

  @override
  State<CreateScreen> createState() => _CreateScreenState();
}

class _CreateScreenState extends State<CreateScreen> {
  SiteData? _siteData;
  bool _loading = true;
  bool _signedIn = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    await ApiClient().restoreSession();
    _signedIn = ApiClient().isSignedIn;

    if (!_signedIn) {
      setState(() => _loading = false);
      return;
    }

    // Try to find existing site
    // We need maker_id — check via templates or a discovery method
    // For now, we'll try a known pattern
    try {
      // The server will find the site by follower_id internally
      // We need to get the user's site data somehow
      // Let's assume the API handles this
      setState(() {
        _loading = false;
      });
    } catch (e) {
      setState(() => _loading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    if (_loading) {
      return const Scaffold(
        body: Center(child: CircularProgressIndicator()),
      );
    }

    if (!_signedIn) {
      return Scaffold(
        appBar: AppBar(title: const Text('作る')),
        body: Center(
          child: Padding(
            padding: const EdgeInsets.all(32),
            child: Column(
              mainAxisSize: MainAxisSize.min,
              children: [
                Icon(Icons.web, size: 64, color: Theme.of(context).colorScheme.primary),
                const SizedBox(height: 16),
                const Text('サインインして AI と一緒に作る', style: TextStyle(fontSize: 18)),
                const SizedBox(height: 8),
                Text(
                  '設定タブからサインインしてください',
                  style: Theme.of(context).textTheme.bodySmall,
                ),
              ],
            ),
          ),
        ),
      );
    }

    if (_siteData != null) {
      return _buildDashboard();
    }

    return _buildCreateCTA();
  }

  Widget _buildCreateCTA() {
    return Scaffold(
      appBar: AppBar(title: const Text('作る')),
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: Column(
            mainAxisSize: MainAxisSize.min,
            children: [
              Icon(Icons.web, size: 80, color: Theme.of(context).colorScheme.primary),
              const SizedBox(height: 24),
              const Text(
                'AI と一緒に\nホームページを作ろう',
                textAlign: TextAlign.center,
                style: TextStyle(fontSize: 22, fontWeight: FontWeight.bold),
              ),
              const SizedBox(height: 12),
              Text(
                '写真を撮って情報を入力するだけ\nAI が一緒にサイトを作ります',
                textAlign: TextAlign.center,
                style: Theme.of(context).textTheme.bodyMedium,
              ),
              const SizedBox(height: 32),
              FilledButton.icon(
                onPressed: () {
                  Navigator.push(
                    context,
                    MaterialPageRoute(builder: (_) => const TemplateSelectScreen()),
                  );
                },
                icon: const Icon(Icons.add),
                label: const Text('AI と一緒に作る'),
              ),
            ],
          ),
        ),
      ),
    );
  }

  Widget _buildDashboard() {
    final site = _siteData!;
    return Scaffold(
      appBar: AppBar(title: const Text('作る')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Card(
            child: Padding(
              padding: const EdgeInsets.all(16),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(
                    site.data['basic']?['name'] ?? 'マイサイト',
                    style: const TextStyle(fontSize: 18, fontWeight: FontWeight.bold),
                  ),
                  if (site.siteUrl != null) ...[
                    const SizedBox(height: 4),
                    Text(
                      site.siteUrl!,
                      style: TextStyle(
                        color: Theme.of(context).colorScheme.primary,
                        fontSize: 13,
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
          const SizedBox(height: 16),
          FilledButton.icon(
            onPressed: () {
              if (site.siteUrl != null) {
                launchUrl(Uri.parse(site.siteUrl!));
              }
            },
            icon: const Icon(Icons.open_in_browser),
            label: const Text('サイトを見る'),
          ),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: () async {
              final templates = await ApiClient().getTemplates();
              final template = templates.firstWhere((t) => t.id == site.template);
              if (!mounted) return;
              Navigator.push(
                context,
                MaterialPageRoute(
                  builder: (_) => BasicInfoScreen(
                    template: template,
                    existingData: site.data,
                  ),
                ),
              );
            },
            icon: const Icon(Icons.edit),
            label: const Text('編集する'),
          ),
          const SizedBox(height: 8),
          OutlinedButton.icon(
            onPressed: () {
              launchUrl(Uri.parse('https://hub.aiseed.jp/api/v1/qr/${site.makerId}?size=512'));
            },
            icon: const Icon(Icons.qr_code),
            label: const Text('QR コード'),
          ),
          const SizedBox(height: 24),
          const Divider(),
          const SizedBox(height: 8),
          ListTile(
            leading: const Icon(Icons.desktop_mac),
            title: const Text('デスクトップ版で本格編集'),
            subtitle: const Text('独自ドメイン・プラグイン・自由なカスタマイズ'),
            trailing: const Icon(Icons.chevron_right),
            onTap: () {
              // TODO: Link to web cowork download page
            },
          ),
        ],
      ),
    );
  }
}
