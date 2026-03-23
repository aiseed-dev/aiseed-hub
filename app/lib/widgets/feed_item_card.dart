import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/feed_item.dart';

class FeedItemCard extends StatelessWidget {
  final FeedItem item;
  final VoidCallback? onTap;

  const FeedItemCard({super.key, required this.item, this.onTap});

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
      child: InkWell(
        onTap: onTap,
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              // Maker info
              Row(
                children: [
                  CircleAvatar(
                    radius: 16,
                    backgroundImage: item.maker.avatar != null
                        ? NetworkImage(item.maker.avatar!)
                        : null,
                    child: item.maker.avatar == null
                        ? Text(item.maker.name.substring(0, 1))
                        : null,
                  ),
                  const SizedBox(width: 8),
                  Text(
                    item.maker.name,
                    style: Theme.of(context).textTheme.bodySmall,
                  ),
                  const Spacer(),
                  Icon(
                    item.type == 'blog' ? Icons.article : Icons.event,
                    size: 16,
                    color: Colors.grey,
                  ),
                ],
              ),
              const SizedBox(height: 8),

              // Title
              Text(
                item.title,
                style: Theme.of(context).textTheme.titleSmall,
                maxLines: 2,
                overflow: TextOverflow.ellipsis,
              ),

              // Excerpt
              if (item.excerpt != null) ...[
                const SizedBox(height: 4),
                Text(
                  item.excerpt!,
                  style: Theme.of(context).textTheme.bodySmall,
                  maxLines: 2,
                  overflow: TextOverflow.ellipsis,
                ),
              ],
            ],
          ),
        ),
      ),
    );
  }
}
