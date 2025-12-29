import 'package:shared_preferences/shared_preferences.dart';
import 'dart:convert';

class LocalStorageService {
  static LocalStorageService? _instance;
  static SharedPreferences? _preferences;

  static Future<LocalStorageService> getInstance() async {
    _instance ??= LocalStorageService();
    _preferences ??= await SharedPreferences.getInstance();
    return _instance!;
  }

  // Generic methods
  Future<bool> saveString(String key, String value) async {
    return await _preferences!.setString(key, value);
  }

  String? getString(String key) {
    return _preferences!.getString(key);
  }

  Future<bool> saveBool(String key, bool value) async {
    return await _preferences!.setBool(key, value);
  }

  bool? getBool(String key) {
    return _preferences!.getBool(key);
  }

  Future<bool> saveInt(String key, int value) async {
    return await _preferences!.setInt(key, value);
  }

  int? getInt(String key) {
    return _preferences!.getInt(key);
  }

  Future<bool> saveDouble(String key, double value) async {
    return await _preferences!.setDouble(key, value);
  }

  double? getDouble(String key) {
    return _preferences!.getDouble(key);
  }

  Future<bool> saveJson(String key, Map<String, dynamic> value) async {
    return await _preferences!.setString(key, json.encode(value));
  }

  Map<String, dynamic>? getJson(String key) {
    final jsonString = _preferences!.getString(key);
    if (jsonString == null) return null;
    return json.decode(jsonString);
  }

  Future<bool> remove(String key) async {
    return await _preferences!.remove(key);
  }

  Future<bool> clear() async {
    return await _preferences!.clear();
  }

  // App-specific methods
  Future<bool> saveThemeMode(String mode) async {
    return await saveString('theme_mode', mode);
  }

  String getThemeMode() {
    return getString('theme_mode') ?? 'system';
  }

  Future<bool> saveAuthToken(String token) async {
    return await saveString('auth_token', token);
  }

  String? getAuthToken() {
    return getString('auth_token');
  }

  Future<bool> saveUserId(String userId) async {
    return await saveString('user_id', userId);
  }

  String? getUserId() {
    return getString('user_id');
  }

  Future<bool> clearAuthData() async {
    await remove('auth_token');
    await remove('user_id');
    return true;
  }

  Future<bool> saveLastSyncTime(DateTime time) async {
    return await saveString('last_sync', time.toIso8601String());
  }

  DateTime? getLastSyncTime() {
    final timeString = getString('last_sync');
    if (timeString == null) return null;
    return DateTime.parse(timeString);
  }
}
