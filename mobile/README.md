# Mobile Apps

This directory contains Flutter mobile applications for the Home Dashboard ecosystem.

## Apps

### Budget App (`budget-app/`)
A personal budget tracking application that integrates with the home dashboard backend.

**Features:**
- Track income and expenses
- Categorize transactions
- View spending trends
- Sync with dashboard backend
- Support for Android and iOS

## Prerequisites

- Flutter SDK (3.0.0 or higher)
- Android Studio (for Android development)
- Xcode (for iOS development on macOS)
- Dart SDK (included with Flutter)

## Setup

1. Install Flutter:
   ```bash
   # Visit https://flutter.dev/docs/get-started/install
   ```

2. Verify installation:
   ```bash
   flutter doctor
   ```

3. Navigate to an app directory:
   ```bash
   cd budget-app
   ```

4. Get dependencies:
   ```bash
   flutter pub get
   ```

5. Run the app:
   ```bash
   # For Android
   flutter run -d android
   
   # For iOS (macOS only)
   flutter run -d ios
   
   # For development
   flutter run
   ```

## Development Guidelines

### Project Structure
Each Flutter app follows this structure:
```
app-name/
├── lib/
│   ├── main.dart
│   ├── models/
│   ├── screens/
│   ├── widgets/
│   ├── services/
│   └── config/
├── android/
├── ios/
├── test/
├── pubspec.yaml
└── README.md
```

### Code Style
- Follow [Effective Dart](https://dart.dev/guides/language/effective-dart) guidelines
- Use meaningful variable and function names
- Add comments for complex logic
- Format code: `flutter format .`
- Analyze code: `flutter analyze`

### API Integration
All apps communicate with the home dashboard backend at:
- Local: `http://localhost:8000`
- Production: (Configure in app settings)

### Testing
```bash
# Run unit tests
flutter test

# Run integration tests
flutter test integration_test/
```

## Building for Production

### Android
```bash
flutter build apk --release
flutter build appbundle --release
```

### iOS
```bash
flutter build ios --release
```

## Adding New Apps

When creating a new Flutter app in this directory:

1. Create the app:
   ```bash
   cd mobile
   flutter create app-name
   ```

2. Update this README with app information

3. Configure backend API endpoints

4. Add app-specific documentation in the app's README
