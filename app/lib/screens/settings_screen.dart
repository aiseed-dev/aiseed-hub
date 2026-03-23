import 'package:flutter/material.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/services/auth_service.dart';
import 'package:aiseed_hub/services/database_service.dart';
import 'package:aiseed_hub/services/push_service.dart';

class SettingsScreen extends StatefulWidget {
  const SettingsScreen({super.key});

  @override
  State<SettingsScreen> createState() => _SettingsScreenState();
}

class _SettingsScreenState extends State<SettingsScreen> {
  final ApiClient _api = ApiClient();
  final AuthService _auth = AuthService();
  String? _displayName;
  bool _signedIn = false;

  @override
  void initState() {
    super.initState();
    _restoreSession();
  }

  Future<void> _restoreSession() async {
    await _api.restoreSession();
    final name = await DatabaseService.getSession('display_name');
    if (!mounted) return;
    setState(() {
      _signedIn = _api.isSignedIn;
      _displayName = name;
    });
  }

  Future<void> _signIn() async {
    final result = await _auth.signIn();
    if (result == null) return;

    try {
      final response = await _api.signIn(result['provider']!, result['id_token']!);
      if (response['ok'] == true) {
        final token = response['session_token'] as String;
        final user = response['user'] as Map<String, dynamic>;
        _api.setSessionToken(token);
        await DatabaseService.setSession(
            'display_name', user['display_name'] as String? ?? '');

        // Register device token for push notifications
        await PushService.registerIfSignedIn();

        if (!mounted) return;
        setState(() {
          _signedIn = true;
          _displayName = user['display_name'] as String?;
        });
      }
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('サインインに失敗しました')),
        );
      }
    }
  }

  Future<void> _signOut() async {
    await _auth.signOut();
    _api.clearSessionToken();
    await DatabaseService.clearAll();
    if (!mounted) return;
    setState(() {
      _signedIn = false;
      _displayName = null;
    });
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('設定')),
      body: ListView(
        children: [
          if (_signedIn) ...[
            ListTile(
              leading: const Icon(Icons.person),
              title: Text(_displayName ?? 'ユーザー'),
              subtitle: const Text('サインイン中'),
            ),
            ListTile(
              leading: const Icon(Icons.logout),
              title: const Text('サインアウト'),
              onTap: _signOut,
            ),
          ] else ...[
            ListTile(
              leading: const Icon(Icons.login),
              title: const Text('サインイン'),
              subtitle: const Text('Google / Apple ID でサインイン'),
              onTap: _signIn,
            ),
          ],
          const Divider(),
          ListTile(
            leading: const Icon(Icons.notifications),
            title: const Text('通知設定'),
            subtitle: const Text('プッシュ通知のオン/オフ'),
            onTap: () {},
          ),
          ListTile(
            leading: const Icon(Icons.people),
            title: const Text('フォロー管理'),
            subtitle: const Text('フォロー中の作り手を管理'),
            onTap: () {},
          ),
          const Divider(),
          ListTile(
            leading: const Icon(Icons.info),
            title: const Text('aiseed hub について'),
            onTap: () {
              showAboutDialog(
                context: context,
                applicationName: 'aiseed hub',
                applicationVersion: '0.1.0',
                applicationLegalese: '作り手を応援するプラットフォーム',
              );
            },
          ),
        ],
      ),
    );
  }
}
