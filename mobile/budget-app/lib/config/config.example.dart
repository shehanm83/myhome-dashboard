/// API Configuration
/// Copy this file to config.dart and update with your settings
class AppConfig {
  // Backend API URL
  static const String apiBaseUrl = 'http://localhost:8000';
  
  // API Version
  static const String apiVersion = 'v1';
  
  // Full API endpoint
  static String get apiEndpoint => '$apiBaseUrl/api/$apiVersion';
  
  // Timeouts
  static const Duration connectionTimeout = Duration(seconds: 30);
  static const Duration receiveTimeout = Duration(seconds: 30);
  
  // Storage Keys
  static const String storageKeyAuthToken = 'auth_token';
  static const String storageKeyUserId = 'user_id';
  static const String storageKeyThemeMode = 'theme_mode';
  
  // App Settings
  static const String appName = 'Budget App';
  static const String appVersion = '1.0.0';
}
