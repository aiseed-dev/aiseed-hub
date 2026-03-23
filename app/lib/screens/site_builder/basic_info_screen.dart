import 'package:flutter/material.dart';
import 'package:aiseed_hub/models/site_template.dart';
import 'package:aiseed_hub/screens/site_builder/photo_screen.dart';

class BasicInfoScreen extends StatefulWidget {
  final SiteTemplate template;
  final Map<String, dynamic>? existingData;

  const BasicInfoScreen({super.key, required this.template, this.existingData});

  @override
  State<BasicInfoScreen> createState() => _BasicInfoScreenState();
}

class _BasicInfoScreenState extends State<BasicInfoScreen> {
  final _formKey = GlobalKey<FormState>();
  final Map<String, TextEditingController> _controllers = {};

  // Contact fields
  final _addressController = TextEditingController();
  final _phoneController = TextEditingController();
  final _emailController = TextEditingController();
  final _hoursController = TextEditingController();
  final _instagramController = TextEditingController();

  @override
  void initState() {
    super.initState();
    final existing = widget.existingData;
    final basic = existing?['basic'] as Map<String, dynamic>? ?? {};
    final contact = existing?['contact'] as Map<String, dynamic>? ?? {};

    for (final field in widget.template.fields) {
      _controllers[field.key] = TextEditingController(
        text: basic[field.key]?.toString() ?? '',
      );
    }

    _addressController.text = contact['address']?.toString() ?? '';
    _phoneController.text = contact['phone']?.toString() ?? '';
    _emailController.text = contact['email']?.toString() ?? '';
    _hoursController.text = contact['hours']?.toString() ?? '';
    _instagramController.text = contact['instagram']?.toString() ?? '';
  }

  @override
  void dispose() {
    for (final c in _controllers.values) {
      c.dispose();
    }
    _addressController.dispose();
    _phoneController.dispose();
    _emailController.dispose();
    _hoursController.dispose();
    _instagramController.dispose();
    super.dispose();
  }

  Map<String, dynamic> _collectData() {
    final basic = <String, dynamic>{};
    for (final field in widget.template.fields) {
      basic[field.key] = _controllers[field.key]?.text ?? '';
    }

    final contact = <String, dynamic>{};
    if (_addressController.text.isNotEmpty) contact['address'] = _addressController.text;
    if (_phoneController.text.isNotEmpty) contact['phone'] = _phoneController.text;
    if (_emailController.text.isNotEmpty) contact['email'] = _emailController.text;
    if (_hoursController.text.isNotEmpty) contact['hours'] = _hoursController.text;
    if (_instagramController.text.isNotEmpty) contact['instagram'] = _instagramController.text;

    // Preserve existing items if editing
    final items = (widget.existingData?['items'] as List?) ?? [];

    return {'basic': basic, 'contact': contact, 'items': items};
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      appBar: AppBar(title: const Text('基本情報')),
      body: Form(
        key: _formKey,
        child: ListView(
          padding: const EdgeInsets.all(16),
          children: [
            ...widget.template.fields.map((field) => Padding(
                  padding: const EdgeInsets.only(bottom: 16),
                  child: TextFormField(
                    controller: _controllers[field.key],
                    decoration: InputDecoration(
                      labelText: field.label,
                      border: const OutlineInputBorder(),
                    ),
                    maxLines: field.key == 'description' ? 3 : 1,
                    validator: field.required
                        ? (v) => (v == null || v.isEmpty) ? '${field.label}を入力してください' : null
                        : null,
                  ),
                )),
            const Divider(height: 32),
            Text('連絡先（任意）', style: Theme.of(context).textTheme.titleMedium),
            const SizedBox(height: 12),
            _buildTextField(_addressController, '住所'),
            _buildTextField(_phoneController, '電話番号'),
            _buildTextField(_emailController, 'メールアドレス'),
            _buildTextField(_hoursController, '営業時間'),
            _buildTextField(_instagramController, 'Instagram'),
            const SizedBox(height: 24),
            FilledButton(
              onPressed: () {
                if (_formKey.currentState!.validate()) {
                  Navigator.push(
                    context,
                    MaterialPageRoute(
                      builder: (_) => PhotoScreen(
                        template: widget.template,
                        siteData: _collectData(),
                      ),
                    ),
                  );
                }
              },
              child: const Text('次へ'),
            ),
          ],
        ),
      ),
    );
  }

  Widget _buildTextField(TextEditingController controller, String label) {
    return Padding(
      padding: const EdgeInsets.only(bottom: 12),
      child: TextFormField(
        controller: controller,
        decoration: InputDecoration(
          labelText: label,
          border: const OutlineInputBorder(),
        ),
      ),
    );
  }
}
