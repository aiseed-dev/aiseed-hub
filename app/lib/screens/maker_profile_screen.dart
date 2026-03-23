import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:aiseed_hub/models/maker.dart';
import 'package:aiseed_hub/services/api_client.dart';

class MakerProfileScreen extends StatefulWidget {
  final String makerId;

  const MakerProfileScreen({super.key, required this.makerId});

  @override
  State<MakerProfileScreen> createState() => _MakerProfileScreenState();
}

class _MakerProfileScreenState extends State<MakerProfileScreen> {
  final ApiClient _api = ApiClient();
  Maker? _maker;
  bool _loading = true;
  bool _following = false;
  bool _followLoading = false;

  @override
  void initState() {
    super.initState();
    _load();
  }

  Future<void> _load() async {
    await _api.restoreSession();
    try {
      final data = await _api.getMaker(widget.makerId);
      final following = _api.isSignedIn
          ? await _api.isFollowing(widget.makerId)
          : false;
      if (!mounted) return;
      setState(() {
        _maker = Maker.fromJson(data);
        _following = following;
        _loading = false;
      });
    } catch (e) {
      if (!mounted) return;
      setState(() => _loading = false);
    }
  }

  Future<void> _toggleFollow() async {
    if (!_api.isSignedIn || _followLoading) return;

    setState(() => _followLoading = true);
    try {
      if (_following) {
        await _api.unfollow(widget.makerId);
      } else {
        await _api.follow(widget.makerId);
      }
      if (!mounted) return;
      setState(() => _following = !_following);
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('操作に失敗しました')),
        );
      }
    } finally {
      if (mounted) setState(() => _followLoading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _maker == null
              ? const Center(child: Text('作り手が見つかりません'))
              : _buildProfile(),
    );
  }

  Widget _buildProfile() {
    final maker = _maker!;
    final initial = maker.name.isNotEmpty ? maker.name.substring(0, 1) : '?';
    return SingleChildScrollView(
      padding: const EdgeInsets.all(16),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Row(
            children: [
              CircleAvatar(
                radius: 32,
                backgroundImage: maker.avatarUrl != null
                    ? NetworkImage(maker.avatarUrl!)
                    : null,
                child: maker.avatarUrl == null ? Text(initial) : null,
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Text(maker.name,
                        style: Theme.of(context).textTheme.headlineSmall),
                    if (maker.region != null)
                      Text(maker.region!,
                          style: Theme.of(context).textTheme.bodyMedium),
                    Text('${maker.followerCount}人がフォロー',
                        style: Theme.of(context).textTheme.bodySmall),
                  ],
                ),
              ),
            ],
          ),
          const SizedBox(height: 16),

          if (maker.description != null) ...[
            Text(maker.description!),
            const SizedBox(height: 16),
          ],

          // Follow button
          SizedBox(
            width: double.infinity,
            child: _api.isSignedIn
                ? FilledButton.icon(
                    onPressed: _followLoading ? null : _toggleFollow,
                    icon: Icon(_following ? Icons.star : Icons.star_outline),
                    label: Text(_following ? 'フォロー中' : 'フォローする'),
                    style: _following
                        ? FilledButton.styleFrom(
                            backgroundColor:
                                Theme.of(context).colorScheme.surfaceContainerHighest,
                            foregroundColor:
                                Theme.of(context).colorScheme.onSurface,
                          )
                        : null,
                  )
                : const FilledButton.tonal(
                    onPressed: null,
                    child: Text('サインインしてフォロー'),
                  ),
          ),
          const SizedBox(height: 24),

          // Products
          if (maker.products.isNotEmpty) ...[
            Text('商品', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 8),
            ...maker.products.map((p) => ListTile(
                  leading: p.thumbnail != null
                      ? ClipRRect(
                          borderRadius: BorderRadius.circular(4),
                          child: Image.network(p.thumbnail!, width: 48,
                              height: 48, fit: BoxFit.cover),
                        )
                      : const Icon(Icons.inventory_2),
                  title: Text(p.name),
                  subtitle: p.price != null ? Text(p.price!) : null,
                )),
            const SizedBox(height: 16),
          ],

          // Link to site
          SizedBox(
            width: double.infinity,
            child: OutlinedButton.icon(
              onPressed: () => launchUrl(Uri.parse(maker.siteUrl)),
              icon: const Icon(Icons.language),
              label: const Text('サイトを見る'),
            ),
          ),
        ],
      ),
    );
  }
}
