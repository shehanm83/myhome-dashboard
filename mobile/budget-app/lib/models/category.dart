import 'package:equatable/equatable.dart';
import 'package:flutter/material.dart';

class Category extends Equatable {
  final String id;
  final String name;
  final String icon;
  final Color color;
  final bool isDefault;

  const Category({
    required this.id,
    required this.name,
    required this.icon,
    required this.color,
    this.isDefault = false,
  });

  factory Category.fromJson(Map<String, dynamic> json) {
    return Category(
      id: json['id'] as String,
      name: json['name'] as String,
      icon: json['icon'] as String,
      color: Color(json['color'] as int),
      isDefault: json['is_default'] as bool? ?? false,
    );
  }

  Map<String, dynamic> toJson() {
    return {
      'id': id,
      'name': name,
      'icon': icon,
      'color': color.value,
      'is_default': isDefault,
    };
  }

  @override
  List<Object?> get props => [id, name, icon, color, isDefault];
}

// Default categories
class DefaultCategories {
  static const List<Map<String, dynamic>> expense = [
    {'name': 'Food & Dining', 'icon': '🍔', 'color': 0xFFFF6B6B},
    {'name': 'Transportation', 'icon': '🚗', 'color': 0xFF4ECDC4},
    {'name': 'Shopping', 'icon': '🛍️', 'color': 0xFFFFE66D},
    {'name': 'Entertainment', 'icon': '🎬', 'color': 0xFF95E1D3},
    {'name': 'Bills & Utilities', 'icon': '💡', 'color': 0xFFF38181},
    {'name': 'Healthcare', 'icon': '🏥', 'color': 0xFFAA96DA},
    {'name': 'Education', 'icon': '📚', 'color': 0xFF3D84A8},
    {'name': 'Other', 'icon': '📦', 'color': 0xFFBDBDBD},
  ];

  static const List<Map<String, dynamic>> income = [
    {'name': 'Salary', 'icon': '💼', 'color': 0xFF48BB78},
    {'name': 'Business', 'icon': '📈', 'color': 0xFF4299E1},
    {'name': 'Investment', 'icon': '💰', 'color': 0xFF9F7AEA},
    {'name': 'Gift', 'icon': '🎁', 'color': 0xFFED8936},
    {'name': 'Other', 'icon': '💵', 'color': 0xFF38B2AC},
  ];
}
