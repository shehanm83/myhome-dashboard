# Budget App

A Flutter-based mobile budget tracking application that integrates with the Home Dashboard ecosystem.

## Overview

The Budget App helps you track your personal finances by managing income, expenses, and budgets. It syncs with the home dashboard backend to provide a unified financial view across devices.

## Features

- 📊 **Transaction Tracking**: Record income and expenses with categories
- 💰 **Budget Management**: Set monthly budgets for different categories
- 📈 **Visual Analytics**: View spending trends and insights
- 🔄 **Backend Sync**: Seamless integration with dashboard API
- 📱 **Cross-Platform**: Native support for Android and iOS
- 🌙 **Dark Mode**: Automatic theme switching
- 🔐 **Secure**: PIN/biometric authentication support

## Prerequisites

Before running this app, ensure you have:

- Flutter SDK 3.0.0 or higher
- Dart SDK 3.0.0 or higher
- Android Studio (for Android development)
- Xcode (for iOS development, macOS only)
- Running instance of the home dashboard backend

## Installation

1. **Install Flutter** (if not already installed):
   ```bash
   # Visit https://flutter.dev/docs/get-started/install
   flutter doctor
   ```

2. **Navigate to the app directory**:
   ```bash
   cd mobile/budget-app
   ```

3. **Install dependencies**:
   ```bash
   flutter pub get
   ```

4. **Configure backend URL**:
   - Copy `lib/config/config.example.dart` to `lib/config/config.dart`
   - Update the API base URL to point to your backend

5. **Run the app**:
   ```bash
   # Development mode
   flutter run
   
   # Specific device
   flutter run -d android
   flutter run -d ios
   ```

## Project Structure

```
budget-app/
├── lib/
│   ├── main.dart                 # App entry point
│   ├── config/
│   │   ├── config.dart          # Configuration (gitignored)
│   │   ├── config.example.dart  # Configuration template
│   │   └── theme.dart           # App theme definitions
│   ├── models/
│   │   ├── transaction.dart     # Transaction data model
│   │   ├── category.dart        # Category data model
│   │   └── budget.dart          # Budget data model
│   ├── screens/
│   │   ├── home_screen.dart     # Main dashboard screen
│   │   ├── transactions_screen.dart
│   │   ├── budget_screen.dart
│   │   └── analytics_screen.dart
│   ├── widgets/
│   │   ├── transaction_card.dart
│   │   ├── category_chip.dart
│   │   └── chart_widget.dart
│   ├── services/
│   │   ├── api_service.dart     # Backend API integration
│   │   ├── local_storage.dart   # Local data persistence
│   │   └── auth_service.dart    # Authentication
│   └── utils/
│       ├── constants.dart
│       ├── formatters.dart
│       └── validators.dart
├── test/                         # Unit tests
├── integration_test/             # Integration tests
├── android/                      # Android-specific code
├── ios/                         # iOS-specific code
├── pubspec.yaml                 # Dependencies
└── README.md
```

## Configuration

### Backend API

Configure the backend URL in `lib/config/config.dart`:

```dart
class AppConfig {
  static const String apiBaseUrl = 'http://localhost:8000';
  static const String apiVersion = 'v1';
}
```

### Environment Variables

For different environments (dev/staging/prod), use build flavors:

```bash
flutter run --flavor dev
flutter run --flavor prod
```

## Development

### Running Tests

```bash
# Unit tests
flutter test

# Integration tests
flutter test integration_test/

# Test coverage
flutter test --coverage
```

### Code Quality

```bash
# Format code
flutter format .

# Analyze code
flutter analyze

# Run linter
dart analyze
```

### Debugging

```bash
# Run in debug mode
flutter run

# Run in profile mode (performance testing)
flutter run --profile

# Run in release mode
flutter run --release
```

## Building

### Android

```bash
# Debug APK
flutter build apk --debug

# Release APK
flutter build apk --release

# App Bundle (for Google Play)
flutter build appbundle --release
```

### iOS

```bash
# Debug build
flutter build ios --debug

# Release build
flutter build ios --release
```

## API Integration

The app communicates with these backend endpoints:

- `GET /api/budget/transactions` - Fetch transactions
- `POST /api/budget/transactions` - Create transaction
- `PUT /api/budget/transactions/{id}` - Update transaction
- `DELETE /api/budget/transactions/{id}` - Delete transaction
- `GET /api/budget/categories` - Fetch categories
- `GET /api/budget/budgets` - Fetch budgets
- `POST /api/budget/budgets` - Create budget
- `GET /api/budget/analytics` - Fetch analytics

## Contributing

1. Create a feature branch
2. Make your changes
3. Write/update tests
4. Format and analyze code
5. Submit a pull request

## Troubleshooting

### Common Issues

**Flutter not found:**
```bash
export PATH="$PATH:`pwd`/flutter/bin"
```

**Android build fails:**
- Update Android SDK in Android Studio
- Check `android/app/build.gradle` for compatibility

**iOS build fails:**
- Run `pod install` in `ios/` directory
- Update Xcode to latest version

**Backend connection fails:**
- Verify backend is running
- Check API URL in config
- For Android emulator, use `10.0.2.2` instead of `localhost`

## License

Part of the Home Dashboard project.
