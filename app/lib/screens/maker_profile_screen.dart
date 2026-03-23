import 'package:flutter/material.dart';
import 'package:url_launcher/url_launcher.dart';
import 'package:aiseed_hub/models/maker.dart';

class MakerProfileScreen extends StatelessWidget {
  final Maker maker;

  const MakerProfileScreen({super.key, required this.maker});

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(),
      body: SingleChildScrollView(
        padding: const EdgeInsets.all(16),
        child: Column(
          crossAxisAlignment: CrossAxisAlignment.start,
          children: [
            // Avatar and name
            Row(
              children: [
                CircleAvatar(
                  radius: 32,
                  backgroundImage: maker.avatarUrl != null
                      ? NetworkImage(maker.avatarUrl!)
                      : null,
                  child: maker.avatarUrl == null
                      ? Text(maker.name.substring(0, 1))
                      : null,
                ),
                const SizedBox(width: 16),
                Expanded(
                  child: Column(
                    crossAxisAlignment: CrossAxisAlignment.start,
                    children: [
                      Text(
                        maker.name,
                        style: Theme.of(context).textTheme.headlineSmall,
                      ),
                      if (maker.region != null)
                        Text(
                          maker.region!,
                          style: Theme.of(context).textTheme.bodyMedium,
                        ),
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
              child: FilledButton.icon(
                onPressed: () {
                  // TODO: implement follow
                },
                icon: const Icon(Icons.star_outline),
                label: const Text('フォローする'),
              ),
            ),
            const SizedBox(height: 24),

            // Products
            if (maker.products.isNotEmpty) ...[
              Text('商品', style: Theme.of(context).textTheme.titleMedium),
              const SizedBox(height: 8),
              ...maker.products.map((p) => ListTile(
                    leading: const Icon(Icons.inventory_2),
                    title: Text(p.name),
                    subtitle: p.price != null ? Text(p.price!) : null,
                  )),
              const SizedBox(height: 16),
            ],

            // Link to site
            SizedBox(
              width: double.infinity,
              child: OutlinedButton.icon(
                onPressed: () {
                  launchUrl(Uri.parse(maker.siteUrl));
                },
                icon: const Icon(Icons.language),
                label: const Text('サイトを見る'),
              ),
            ),
          ],
        ),
      ),
    );
  }
}
