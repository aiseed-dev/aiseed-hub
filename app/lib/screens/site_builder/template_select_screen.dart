import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/site_template.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/screens/site_builder/basic_info_screen.dart';

class TemplateSelectScreen extends StatefulWidget {
  const TemplateSelectScreen({super.key});

  @override
  State<TemplateSelectScreen> createState() => _TemplateSelectScreenState();
}

class _TemplateSelectScreenState extends State<TemplateSelectScreen> {
  List<SiteTemplate>? _templates;
  bool _loading = true;

  @override
  void initState() {
    super.initState();
    _loadTemplates();
  }

  Future<void> _loadTemplates() async {
    try {
      final templates = await ApiClient().getTemplates();
      setState(() {
        _templates = templates;
        _loading = false;
      });
    } catch (e) {
      setState(() => _loading = false);
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('テンプレートの読み込みに失敗しました')),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('どんなサイトを作る？')),
      body: _loading
          ? const Center(child: CircularProgressIndicator())
          : _templates == null || _templates!.isEmpty
              ? const Center(child: Text('テンプレートが見つかりません'))
              : ListView.builder(
                  padding: const EdgeInsets.all(16),
                  itemCount: _templates!.length,
                  itemBuilder: (context, index) {
                    final t = _templates![index];
                    return Card(
                      margin: const EdgeInsets.only(bottom: 12),
                      child: ListTile(
                        leading: Text(t.icon, style: const TextStyle(fontSize: 32)),
                        title: Text(t.name),
                        subtitle: Text(t.description),
                        trailing: const Icon(Icons.chevron_right),
                        onTap: () {
                          Navigator.push(
                            context,
                            MaterialPageRoute(
                              builder: (_) => BasicInfoScreen(template: t),
                            ),
                          );
                        },
                      ),
                    );
                  },
                ),
    );
  }
}
