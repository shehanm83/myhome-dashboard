# Budget App Development Setup

## Quick Start Guide

This guide will help you set up the Flutter development environment and initialize the budget app.

## Prerequisites

### 1. Install Flutter

**Linux:**
```bash
# Download Flutter SDK
cd ~
wget https://storage.googleapis.com/flutter_infra_release/releases/stable/linux/flutter_linux_3.16.0-stable.tar.xz
tar xf flutter_linux_3.16.0-stable.tar.xz

# Add to PATH (add this to ~/.bashrc or ~/.zshrc)
export PATH="$PATH:$HOME/flutter/bin"

# Verify installation
flutter doctor
```

**macOS:**
```bash
# Using Homebrew
brew install --cask flutter

# Or download from https://docs.flutter.dev/get-started/install/macos
```

**Windows:**
Download from https://docs.flutter.dev/get-started/install/windows

### 2. Install Dependencies

**Android Development:**
- Install Android Studio: https://developer.android.com/studio
- Install Android SDK and tools via Android Studio
- Accept Android licenses: `flutter doctor --android-licenses`

**iOS Development (macOS only):**
- Install Xcode from App Store
- Install Xcode Command Line Tools: `xcode-select --install`
- Open Xcode once to complete installation
- Install CocoaPods: `sudo gem install cocoapods`

### 3. Verify Setup

```bash
flutter doctor -v
```

Fix any issues reported by flutter doctor.

## Project Initialization

### Option 1: Initialize Platform-Specific Files (Recommended)

Since we have the Dart code but need platform files:

```bash
cd /home/shehan/personal/code/myhome-dashboard/mobile

# Create a temporary Flutter project
flutter create temp_budget_app

# Copy platform directories to our budget-app
cp -r temp_budget_app/android budget-app/
cp -r temp_budget_app/ios budget-app/
cp -r temp_budget_app/linux budget-app/
cp -r temp_budget_app/macos budget-app/
cp -r temp_budget_app/windows budget-app/
cp -r temp_budget_app/web budget-app/

# Copy analysis options
cp temp_budget_app/analysis_options.yaml budget-app/

# Remove temp project
rm -rf temp_budget_app

# Update package name in platform files
cd budget-app
# Edit android/app/build.gradle to set applicationId to "com.homedashboard.budgetapp"
# Edit ios/Runner.xcodeproj to set bundle identifier
```

### Option 2: Full Rebuild (Alternative)

If you want to start fresh with Flutter CLI:

```bash
cd /home/shehan/personal/code/myhome-dashboard/mobile

# Backup our existing code
mv budget-app budget-app-backup

# Create new Flutter project
flutter create budget_app

# Restore our custom code
rm -rf budget_app/lib/*
rm -rf budget_app/test/*
cp -r budget-app-backup/lib/* budget_app/lib/
cp -r budget-app-backup/test/* budget_app/test/
cp budget-app-backup/pubspec.yaml budget_app/
cp budget-app-backup/README.md budget_app/
cp budget-app-backup/.gitignore budget_app/

# Rename directory
rm -rf budget-app-backup
mv budget_app budget-app
```

## Install Dependencies

```bash
cd /home/shehan/personal/code/myhome-dashboard/mobile/budget-app

# Get Flutter packages
flutter pub get

# Verify everything is working
flutter analyze
```

## Running the App

### Development Mode

```bash
# List available devices
flutter devices

# Run on connected device
flutter run

# Run on specific device
flutter run -d <device_id>

# Run with hot reload
flutter run --hot
```

### Platform-Specific Runs

```bash
# Android (emulator or device)
flutter run -d android

# iOS (macOS only, simulator or device)
flutter run -d ios

# Chrome (web)
flutter run -d chrome

# Linux desktop
flutter run -d linux

# macOS desktop
flutter run -d macos
```

## Building the App

### Development Build

```bash
# Android APK
flutter build apk --debug

# iOS (macOS only)
flutter build ios --debug
```

### Release Build

```bash
# Android APK
flutter build apk --release

# Android App Bundle (for Play Store)
flutter build appbundle --release

# iOS (macOS only)
flutter build ios --release
```

## Connecting to Backend

### Local Development

1. **Update API Configuration:**
   ```bash
   cd /home/shehan/personal/code/myhome-dashboard/mobile/budget-app
   # Config file already exists at lib/config/config.dart
   ```

2. **For Android Emulator:**
   - Use `10.0.2.2` instead of `localhost`
   - Edit `lib/config/config.dart`:
     ```dart
     static const String apiBaseUrl = 'http://10.0.2.2:8000';
     ```

3. **For iOS Simulator:**
   - Use `localhost` or your machine's IP
   ```dart
   static const String apiBaseUrl = 'http://localhost:8000';
   ```

4. **For Physical Devices:**
   - Use your machine's local network IP (e.g., `192.168.1.100`)
   ```dart
   static const String apiBaseUrl = 'http://192.168.1.100:8000';
   ```

### Start Backend Server

```bash
# In another terminal
cd /home/shehan/personal/code/myhome-dashboard/backend
python -m uvicorn src.api.main:app --reload --host 0.0.0.0 --port 8000
```

## Testing

```bash
# Run all tests
flutter test

# Run with coverage
flutter test --coverage

# View coverage report
genhtml coverage/lcov.info -o coverage/html
open coverage/html/index.html
```

## Common Issues and Solutions

### Issue: Flutter not found
**Solution:** Add Flutter to PATH:
```bash
export PATH="$PATH:/path/to/flutter/bin"
```

### Issue: Android licenses not accepted
**Solution:**
```bash
flutter doctor --android-licenses
```

### Issue: iOS deployment target too low
**Solution:** Edit `ios/Podfile`:
```ruby
platform :ios, '12.0'
```

### Issue: Can't connect to backend
**Solution:**
- Check backend is running: `curl http://localhost:8000/api/health`
- For Android emulator, use `10.0.2.2` instead of `localhost`
- Check firewall settings
- Verify API URL in `lib/config/config.dart`

### Issue: Build errors after pub get
**Solution:**
```bash
flutter clean
flutter pub get
flutter pub upgrade
```

## Development Workflow

1. **Start Backend:**
   ```bash
   cd backend && python -m uvicorn src.api.main:app --reload --host 0.0.0.0
   ```

2. **Start Flutter App:**
   ```bash
   cd mobile/budget-app && flutter run
   ```

3. **Make Changes:**
   - Edit Dart files in `lib/`
   - Press `r` in terminal for hot reload
   - Press `R` for hot restart

4. **Test Changes:**
   ```bash
   flutter test
   ```

## IDE Setup

### VS Code
1. Install extensions:
   - Flutter
   - Dart
2. Open `mobile/budget-app` folder
3. Press F5 to start debugging

### Android Studio
1. Open `mobile/budget-app` folder
2. Wait for Gradle sync
3. Click Run button

## Next Steps

1. Initialize the Flutter project using Option 1 or 2 above
2. Run `flutter pub get` to install dependencies
3. Configure backend URL in `lib/config/config.dart`
4. Start the backend server
5. Run the app: `flutter run`

## Resources

- [Flutter Documentation](https://docs.flutter.dev)
- [Dart Language Tour](https://dart.dev/guides/language/language-tour)
- [Flutter Cookbook](https://docs.flutter.dev/cookbook)
- [Home Dashboard Backend API](../../../backend/README.md)
