class SiteTemplate {
  final String id;
  final String name;
  final String icon;
  final String description;
  final List<TemplateStyle> styles;
  final List<ColorTheme> colorThemes;
  final List<TemplateField> fields;
  final List<TemplateField> itemFields;

  SiteTemplate({
    required this.id,
    required this.name,
    required this.icon,
    required this.description,
    required this.styles,
    required this.colorThemes,
    required this.fields,
    required this.itemFields,
  });

  factory SiteTemplate.fromJson(Map<String, dynamic> json) {
    return SiteTemplate(
      id: json['id'] as String,
      name: json['name'] as String,
      icon: json['icon'] as String,
      description: json['description'] as String,
      styles: (json['styles'] as List)
          .map((e) => TemplateStyle.fromJson(e))
          .toList(),
      colorThemes: (json['color_themes'] as List)
          .map((e) => ColorTheme.fromJson(e))
          .toList(),
      fields: (json['fields'] as List)
          .map((e) => TemplateField.fromJson(e))
          .toList(),
      itemFields: (json['item_fields'] as List)
          .map((e) => TemplateField.fromJson(e))
          .toList(),
    );
  }
}

class TemplateStyle {
  final String id;
  final String name;

  TemplateStyle({required this.id, required this.name});

  factory TemplateStyle.fromJson(Map<String, dynamic> json) {
    return TemplateStyle(
      id: json['id'] as String,
      name: json['name'] as String,
    );
  }
}

class ColorTheme {
  final String id;
  final String name;

  ColorTheme({required this.id, required this.name});

  factory ColorTheme.fromJson(Map<String, dynamic> json) {
    return ColorTheme(
      id: json['id'] as String,
      name: json['name'] as String,
    );
  }
}

class TemplateField {
  final String key;
  final String label;
  final bool required;

  TemplateField({required this.key, required this.label, this.required = false});

  factory TemplateField.fromJson(Map<String, dynamic> json) {
    return TemplateField(
      key: json['key'] as String,
      label: json['label'] as String,
      required: json['required'] as bool? ?? false,
    );
  }
}
