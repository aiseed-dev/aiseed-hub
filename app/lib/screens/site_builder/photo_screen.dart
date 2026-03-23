import 'dart:io';

import 'package:flutter/material.dart';
import 'package:image_picker/image_picker.dart';
import 'package:aiseed_hub/models/site_template.dart';
import 'package:aiseed_hub/services/api_client.dart';
import 'package:aiseed_hub/screens/site_builder/design_screen.dart';

class PhotoScreen extends StatefulWidget {
  final SiteTemplate template;
  final Map<String, dynamic> siteData;

  const PhotoScreen({super.key, required this.template, required this.siteData});

  @override
  State<PhotoScreen> createState() => _PhotoScreenState();
}

class _PhotoScreenState extends State<PhotoScreen> {
  final ImagePicker _picker = ImagePicker();
  File? _heroImage;
  final List<File> _galleryImages = [];
  final List<String> _uploadedImageIds = [];
  bool _uploading = false;

  Future<void> _showImageSourceSheet({required bool isHero}) async {
    final source = await showModalBottomSheet<ImageSource>(
      context: context,
      builder: (context) => SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ListTile(
              leading: const Icon(Icons.camera_alt),
              title: const Text('カメラで撮影'),
              onTap: () => Navigator.pop(context, ImageSource.camera),
            ),
            ListTile(
              leading: const Icon(Icons.photo_library),
              title: const Text('フォトライブラリから選択'),
              onTap: () => Navigator.pop(context, ImageSource.gallery),
            ),
          ],
        ),
      ),
    );

    if (source == null) return;

    final picked = await _picker.pickImage(source: source, maxWidth: 1600);
    if (picked == null) return;

    setState(() {
      if (isHero) {
        _heroImage = File(picked.path);
      } else {
        _galleryImages.add(File(picked.path));
      }
    });
  }

  void _removeHeroImage() {
    setState(() => _heroImage = null);
  }

  void _removeGalleryImage(int index) {
    setState(() => _galleryImages.removeAt(index));
  }

  Future<void> _uploadAndProceed() async {
    setState(() => _uploading = true);

    try {
      if (_heroImage != null) {
        final result = await ApiClient().uploadImage(_heroImage!, purpose: 'hero');
        _uploadedImageIds.add(result.imageId);
      }

      for (final file in _galleryImages) {
        final result = await ApiClient().uploadImage(file, purpose: 'gallery');
        _uploadedImageIds.add(result.imageId);
      }

      if (!mounted) return;

      Navigator.push(
        context,
        MaterialPageRoute(
          builder: (_) => DesignScreen(
            template: widget.template,
            siteData: widget.siteData,
            imageIds: _uploadedImageIds,
          ),
        ),
      );
    } catch (e) {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          const SnackBar(content: Text('画像のアップロードに失敗しました')),
        );
      }
    } finally {
      if (mounted) setState(() => _uploading = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    final theme = Theme.of(context);

    return Scaffold(
      appBar: AppBar(title: const Text('写真を追加')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          // Hero image section
          Text('メイン写真（ヒーロー画像）', style: theme.textTheme.titleMedium),
          const SizedBox(height: 4),
          Text(
            'お店や農園の雰囲気が伝わる写真がおすすめです',
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
          const SizedBox(height: 8),
          GestureDetector(
            onTap: () => _showImageSourceSheet(isHero: true),
            child: Stack(
              children: [
                Container(
                  height: 220,
                  width: double.infinity,
                  decoration: BoxDecoration(
                    color: theme.colorScheme.surfaceContainerHighest,
                    borderRadius: BorderRadius.circular(12),
                    image: _heroImage != null
                        ? DecorationImage(image: FileImage(_heroImage!), fit: BoxFit.cover)
                        : null,
                  ),
                  child: _heroImage == null
                      ? Center(
                          child: Column(
                            mainAxisSize: MainAxisSize.min,
                            children: [
                              Icon(Icons.camera_alt, size: 48, color: theme.colorScheme.primary),
                              const SizedBox(height: 8),
                              Text('撮影する or 選択する',
                                  style: theme.textTheme.bodyMedium?.copyWith(
                                    color: theme.colorScheme.primary,
                                  )),
                            ],
                          ),
                        )
                      : null,
                ),
                if (_heroImage != null)
                  Positioned(
                    top: 8,
                    right: 8,
                    child: IconButton.filled(
                      onPressed: _removeHeroImage,
                      icon: const Icon(Icons.close, size: 18),
                      style: IconButton.styleFrom(
                        backgroundColor: Colors.black54,
                        foregroundColor: Colors.white,
                        minimumSize: const Size(32, 32),
                        padding: EdgeInsets.zero,
                      ),
                    ),
                  ),
              ],
            ),
          ),

          const SizedBox(height: 24),

          // Gallery section
          Row(
            children: [
              Expanded(
                child: Text('その他の写真', style: theme.textTheme.titleMedium),
              ),
              Text(
                '${_galleryImages.length}/20',
                style: theme.textTheme.bodySmall?.copyWith(
                  color: theme.colorScheme.onSurfaceVariant,
                ),
              ),
            ],
          ),
          const SizedBox(height: 4),
          Text(
            '商品・作品・店内の様子など',
            style: theme.textTheme.bodySmall?.copyWith(
              color: theme.colorScheme.onSurfaceVariant,
            ),
          ),
          const SizedBox(height: 8),
          GridView.count(
            crossAxisCount: 3,
            crossAxisSpacing: 8,
            mainAxisSpacing: 8,
            shrinkWrap: true,
            physics: const NeverScrollableScrollPhysics(),
            children: [
              ..._galleryImages.asMap().entries.map((entry) => Stack(
                    children: [
                      ClipRRect(
                        borderRadius: BorderRadius.circular(8),
                        child: Image.file(
                          entry.value,
                          width: double.infinity,
                          height: double.infinity,
                          fit: BoxFit.cover,
                        ),
                      ),
                      Positioned(
                        top: 4,
                        right: 4,
                        child: IconButton.filled(
                          onPressed: () => _removeGalleryImage(entry.key),
                          icon: const Icon(Icons.close, size: 14),
                          style: IconButton.styleFrom(
                            backgroundColor: Colors.black54,
                            foregroundColor: Colors.white,
                            minimumSize: const Size(24, 24),
                            padding: EdgeInsets.zero,
                          ),
                        ),
                      ),
                    ],
                  )),
              if (_galleryImages.length < 20)
                GestureDetector(
                  onTap: () => _showImageSourceSheet(isHero: false),
                  child: Container(
                    decoration: BoxDecoration(
                      color: theme.colorScheme.surfaceContainerHighest,
                      borderRadius: BorderRadius.circular(8),
                      border: Border.all(
                        color: theme.colorScheme.outlineVariant,
                        style: BorderStyle.solid,
                      ),
                    ),
                    child: Column(
                      mainAxisAlignment: MainAxisAlignment.center,
                      children: [
                        Icon(Icons.add_a_photo, size: 28, color: theme.colorScheme.primary),
                        const SizedBox(height: 4),
                        Text('追加', style: theme.textTheme.labelSmall?.copyWith(
                          color: theme.colorScheme.primary,
                        )),
                      ],
                    ),
                  ),
                ),
            ],
          ),

          const SizedBox(height: 32),

          // Action buttons
          FilledButton.icon(
            onPressed: _uploading ? null : _uploadAndProceed,
            icon: _uploading ? null : const Icon(Icons.arrow_forward),
            label: _uploading
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : const Text('次へ'),
          ),
          const SizedBox(height: 8),
          TextButton(
            onPressed: _uploading
                ? null
                : () {
                    Navigator.push(
                      context,
                      MaterialPageRoute(
                        builder: (_) => DesignScreen(
                          template: widget.template,
                          siteData: widget.siteData,
                          imageIds: const [],
                        ),
                      ),
                    );
                  },
            child: const Text('写真なしで進む'),
          ),
        ],
      ),
    );
  }
}
