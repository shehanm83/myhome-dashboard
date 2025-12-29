import 'package:flutter/material.dart';

class AppConstants {
  // App Info
  static const String appName = 'Budget App';
  static const String appVersion = '1.0.0';

  // Pagination
  static const int defaultPageSize = 20;
  static const int maxPageSize = 100;

  // Timeouts
  static const Duration apiTimeout = Duration(seconds: 30);
  static const Duration cacheTimeout = Duration(hours: 1);

  // Date Ranges
  static const int maxDateRangeDays = 365;
  static const int defaultHistoryDays = 30;

  // Animations
  static const Duration shortAnimationDuration = Duration(milliseconds: 200);
  static const Duration mediumAnimationDuration = Duration(milliseconds: 300);
  static const Duration longAnimationDuration = Duration(milliseconds: 500);

  // Layout
  static const double defaultPadding = 16.0;
  static const double smallPadding = 8.0;
  static const double largePadding = 24.0;
  static const double borderRadius = 12.0;
  static const double smallBorderRadius = 8.0;

  // Icons
  static const IconData incomeIcon = Icons.arrow_upward;
  static const IconData expenseIcon = Icons.arrow_downward;
  static const IconData budgetIcon = Icons.account_balance_wallet;
  static const IconData analyticsIcon = Icons.bar_chart;

  // Colors (complementing theme colors)
  static const Color incomeColor = Color(0xFF48BB78);
  static const Color expenseColor = Color(0xFFE53E3E);
  static const Color warningColor = Color(0xFFFD79A8);
  static const Color infoColor = Color(0xFF4299E1);

  // Transaction Limits
  static const double minTransactionAmount = 0.01;
  static const double maxTransactionAmount = 999999999.99;

  // Budget Limits
  static const double minBudgetAmount = 1.0;
  static const double maxBudgetAmount = 999999999.99;

  // Chart Settings
  static const int maxChartDataPoints = 12;
  static const int pieChartMinSlices = 2;
  static const int pieChartMaxSlices = 8;
}

class ErrorMessages {
  static const String networkError = 'Network error. Please check your connection.';
  static const String serverError = 'Server error. Please try again later.';
  static const String unknownError = 'An unknown error occurred.';
  static const String noData = 'No data available.';
  static const String loadingFailed = 'Failed to load data.';
  static const String saveFailed = 'Failed to save data.';
  static const String deleteFailed = 'Failed to delete data.';
  static const String invalidInput = 'Invalid input. Please check your data.';
  static const String authFailed = 'Authentication failed.';
  static const String permissionDenied = 'Permission denied.';
}

class SuccessMessages {
  static const String transactionCreated = 'Transaction created successfully!';
  static const String transactionUpdated = 'Transaction updated successfully!';
  static const String transactionDeleted = 'Transaction deleted successfully!';
  static const String budgetCreated = 'Budget created successfully!';
  static const String budgetUpdated = 'Budget updated successfully!';
  static const String budgetDeleted = 'Budget deleted successfully!';
  static const String syncCompleted = 'Sync completed successfully!';
  static const String settingsSaved = 'Settings saved successfully!';
}
