import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/maker.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/widgets/maker_card.dart';
import 'package:aiseed_hub/screens/maker_profile_screen.dart';

class DiscoverScreen extends StatefulWidget {
  const DiscoverScreen({super.key});

  @override
  State<DiscoverScreen> createState() => _DiscoverScreenState();
}

class _DiscoverScreenState extends State<DiscoverScreen> {
  final ApiClient _api = ApiClient();
  List<Maker> _makers = [];
  bool _loading = true;
  String? _error;
  String _sort = 'recent';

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

    try {
      final data = await _api.discover(sort: _sort);
      if (!mounted) return;
      setState(() {
        _makers = data
            .map((e) => Maker.fromJson(e as Map<String, dynamic>))
            .toList();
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

  void _onSortChanged(String sort) {
    setState(() => _sort = sort);
    _load();
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(
        title: const Text('発見'),
        actions: [
          PopupMenuButton<String>(
            icon: const Icon(Icons.sort),
            onSelected: _onSortChanged,
            itemBuilder: (context) => [
              CheckedPopupMenuItem(
                value: 'recent',
                checked: _sort == 'recent',
                child: const Text('新着順'),
              ),
              CheckedPopupMenuItem(
                value: 'popular',
                checked: _sort == 'popular',
                child: const Text('人気順'),
              ),
            ],
          ),
        ],
      ),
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

    if (_makers.isEmpty) {
      return const Center(
        child: Column(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Icon(Icons.explore, size: 64, color: Colors.grey),
            SizedBox(height: 16),
            Text('まだ作り手が登録されていません',
                style: TextStyle(fontSize: 16, color: Colors.grey)),
          ],
        ),
      );
    }

    return RefreshIndicator(
      onRefresh: _load,
      child: ListView.builder(
        itemCount: _makers.length,
        itemBuilder: (context, index) {
          final maker = _makers[index];
          return MakerCard(
            maker: maker,
            onTap: () {
              Navigator.of(context).push(
                MaterialPageRoute(
                  builder: (_) => MakerProfileScreen(makerId: maker.makerId),
                ),
              );
            },
          );
        },
      ),
    );
  }
}
