import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/maker.dart';

class MakerCard extends StatelessWidget {
  final Maker maker;
  final VoidCallback? onTap;

  const MakerCard({super.key, required this.maker, this.onTap});

  @override
  Widget build(BuildContext context) {
    return Card(
      margin: const EdgeInsets.symmetric(horizontal: 16, vertical: 4),
      child: ListTile(
        leading: CircleAvatar(
          backgroundImage:
              maker.avatarUrl != null ? NetworkImage(maker.avatarUrl!) : null,
          child:
              maker.avatarUrl == null ? Text(maker.name.substring(0, 1)) : null,
        ),
        title: Text(maker.name),
        subtitle: Text(
          [maker.region, maker.category].whereType<String>().join(' / '),
        ),
        trailing: const Icon(Icons.chevron_right),
        onTap: onTap,
      ),
    );
  }
}
