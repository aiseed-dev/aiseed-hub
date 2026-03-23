import 'dart:async';

import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/site_build.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/screens/site_builder/complete_screen.dart';

class BuildingScreen extends StatefulWidget {
  final String buildId;
  final String makerId;

  const BuildingScreen({super.key, required this.buildId, required this.makerId});

  @override
  State<BuildingScreen> createState() => _BuildingScreenState();
}

class _BuildingScreenState extends State<BuildingScreen> {
  Timer? _pollTimer;
  bool _failed = false;
  String? _errorMessage;

  @override
  void initState() {
    super.initState();
    // Poll every 5 seconds as fallback for push notification
    _pollTimer = Timer.periodic(const Duration(seconds: 5), (_) => _checkStatus());
  }

  @override
  void dispose() {
    _pollTimer?.cancel();
    super.dispose();
  }

  Future<void> _checkStatus() async {
    try {
      final result = await ApiClient().getBuildStatus(widget.buildId);
      if (!mounted) return;

      if (result.isComplete) {
        _pollTimer?.cancel();
        Navigator.pushReplacement(
          context,
          MaterialPageRoute(
            builder: (_) => CompleteScreen(
              siteUrl: result.siteUrl ?? '',
              makerId: widget.makerId,
            ),
          ),
        );
      } else if (result.isFailed) {
        _pollTimer?.cancel();
        setState(() {
          _failed = true;
          _errorMessage = result.error;
        });
      }
    } catch (_) {
      // Polling failure — keep trying
    }
  }

  Future<void> _retry() async {
    setState(() {
      _failed = false;
      _errorMessage = null;
    });
    // Return to the create tab to retry
    Navigator.popUntil(context, (route) => route.isFirst);
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      body: Center(
        child: Padding(
          padding: const EdgeInsets.all(32),
          child: _failed
              ? Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    Icon(Icons.error_outline,
                        size: 64, color: Theme.of(context).colorScheme.error),
                    const SizedBox(height: 16),
                    const Text('サイトの作成に\n失敗しました',
                        textAlign: TextAlign.center,
                        style: TextStyle(fontSize: 20)),
                    if (_errorMessage != null) ...[
                      const SizedBox(height: 8),
                      Text(_errorMessage!, style: Theme.of(context).textTheme.bodySmall),
                    ],
                    const SizedBox(height: 24),
                    FilledButton(
                      onPressed: _retry,
                      child: const Text('もう一度試す'),
                    ),
                  ],
                )
              : Column(
                  mainAxisSize: MainAxisSize.min,
                  children: [
                    const SizedBox(
                      width: 64,
                      height: 64,
                      child: CircularProgressIndicator(strokeWidth: 4),
                    ),
                    const SizedBox(height: 24),
                    const Text('AI と一緒にサイトを作っています',
                        style: TextStyle(fontSize: 20)),
                    const SizedBox(height: 16),
                    Text(
                      '完成したら通知で\nお知らせします',
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.bodyMedium,
                    ),
                    const SizedBox(height: 8),
                    Text(
                      'このまま待つことも\nアプリを閉じることもできます',
                      textAlign: TextAlign.center,
                      style: Theme.of(context).textTheme.bodySmall,
                    ),
                  ],
                ),
        ),
      ),
    );
  }
}
