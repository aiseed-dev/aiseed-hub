import 'dart:math';

import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/site_template.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/screens/site_builder/building_screen.dart';

class DesignScreen extends StatefulWidget {
  final SiteTemplate template;
  final Map<String, dynamic> siteData;
  final List<String> imageIds;

  const DesignScreen({
    super.key,
    required this.template,
    required this.siteData,
    required this.imageIds,
  });

  @override
  State<DesignScreen> createState() => _DesignScreenState();
}

class _DesignScreenState extends State<DesignScreen> {
  late String _selectedStyle;
  late String _selectedColorTheme;
  bool _submitting = false;

  @override
  void initState() {
    super.initState();
    _selectedStyle = widget.template.styles.first.id;
    _selectedColorTheme = widget.template.colorThemes.first.id;
  }

  String _generateMakerId() {
    final name = widget.siteData['basic']?['name'] as String? ?? '';
    // Create a simple slug from the name
    final slug = name
        .toLowerCase()
        .replaceAll(RegExp(r'[^\w\s-]'), '')
        .replaceAll(RegExp(r'\s+'), '-')
        .replaceAll(RegExp(r'-+'), '-');
    if (slug.isNotEmpty) return slug;
    // Fallback to random
    return 'site-${Random().nextInt(999999).toString().padLeft(6, '0')}';
  }

  Future<void> _submit() async {
    setState(() => _submitting = true);

    try {
      final makerId = _generateMakerId();
      final result = await ApiClient().buildSite(
        makerId: makerId,
        template: widget.template.id,
        style: _selectedStyle,
        colorTheme: _selectedColorTheme,
        data: widget.siteData,
        images: widget.imageIds,
      );

      if (!mounted) return;

      // Navigate to building screen, replacing the entire builder flow
      Navigator.pushAndRemoveUntil(
        context,
        MaterialPageRoute(
          builder: (_) => BuildingScreen(
            buildId: result.buildId,
            makerId: makerId,
          ),
        ),
        (route) => route.isFirst,
      );
    } catch (e) {
      if (mounted) {
        final message = e.toString().contains('SITE_LIMIT')
            ? '1ユーザーにつき1サイトまで作成できます'
            : 'サイトの作成に失敗しました';
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(content: Text(message)),
        );
      }
    } finally {
      if (mounted) setState(() => _submitting = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('デザインを選ぶ')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('スタイル', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: widget.template.styles.map((style) {
              final selected = style.id == _selectedStyle;
              return ChoiceChip(
                label: Text(style.name),
                selected: selected,
                onSelected: (_) => setState(() => _selectedStyle = style.id),
              );
            }).toList(),
          ),
          const SizedBox(height: 24),
          Text('カラー', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: widget.template.colorThemes.map((theme) {
              final selected = theme.id == _selectedColorTheme;
              return ChoiceChip(
                label: Text(theme.name),
                selected: selected,
                onSelected: (_) => setState(() => _selectedColorTheme = theme.id),
              );
            }).toList(),
          ),
          const SizedBox(height: 40),
          FilledButton.icon(
            onPressed: _submitting ? null : _submit,
            icon: _submitting
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Icon(Icons.rocket_launch),
            label: const Text('公開する'),
          ),
        ],
      ),
    );
  }
}
