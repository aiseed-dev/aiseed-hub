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

  Future<void> _pickHeroImage() async {
    final picked = await _picker.pickImage(source: ImageSource.gallery, maxWidth: 1600);
    if (picked != null) {
      setState(() => _heroImage = File(picked.path));
    }
  }

  Future<void> _pickGalleryImage() async {
    final picked = await _picker.pickImage(source: ImageSource.gallery, maxWidth: 1600);
    if (picked != null) {
      setState(() => _galleryImages.add(File(picked.path)));
    }
  }

  Future<void> _uploadAndProceed() async {
    setState(() => _uploading = true);

    try {
      // Upload hero image
      if (_heroImage != null) {
        final result = await ApiClient().uploadImage(_heroImage!, purpose: 'hero');
        _uploadedImageIds.add(result.imageId);
      }

      // Upload gallery images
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
    return Scaffold(
      appBar: AppBar(title: const Text('写真を追加')),
      body: ListView(
        padding: const EdgeInsets.all(16),
        children: [
          Text('メイン写真（ヒーロー画像）', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          GestureDetector(
            onTap: _pickHeroImage,
            child: Container(
              height: 200,
              decoration: BoxDecoration(
                color: Theme.of(context).colorScheme.surfaceContainerHighest,
                borderRadius: BorderRadius.circular(12),
                image: _heroImage != null
                    ? DecorationImage(image: FileImage(_heroImage!), fit: BoxFit.cover)
                    : null,
              ),
              child: _heroImage == null
                  ? const Center(
                      child: Column(
                        mainAxisSize: MainAxisSize.min,
                        children: [
                          Icon(Icons.add_a_photo, size: 48),
                          SizedBox(height: 8),
                          Text('タップで選択'),
                        ],
                      ),
                    )
                  : null,
            ),
          ),
          const SizedBox(height: 24),
          Text('その他の写真（任意）', style: Theme.of(context).textTheme.titleMedium),
          const SizedBox(height: 8),
          Wrap(
            spacing: 8,
            runSpacing: 8,
            children: [
              ..._galleryImages.map((file) => ClipRRect(
                    borderRadius: BorderRadius.circular(8),
                    child: Image.file(file, width: 100, height: 100, fit: BoxFit.cover),
                  )),
              if (_galleryImages.length < 6)
                GestureDetector(
                  onTap: _pickGalleryImage,
                  child: Container(
                    width: 100,
                    height: 100,
                    decoration: BoxDecoration(
                      color: Theme.of(context).colorScheme.surfaceContainerHighest,
                      borderRadius: BorderRadius.circular(8),
                    ),
                    child: const Icon(Icons.add_photo_alternate, size: 32),
                  ),
                ),
            ],
          ),
          const SizedBox(height: 32),
          FilledButton(
            onPressed: _uploading ? null : _uploadAndProceed,
            child: _uploading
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
            child: const Text('スキップ'),
          ),
        ],
      ),
    );
  }
}
