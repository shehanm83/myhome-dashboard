class Validators {
  static String? validateAmount(String? value) {
    if (value == null || value.isEmpty) {
      return 'Amount is required';
    }

    final amount = double.tryParse(value);
    if (amount == null) {
      return 'Please enter a valid number';
    }

    if (amount <= 0) {
      return 'Amount must be greater than 0';
    }

    return null;
  }

  static String? validateTitle(String? value) {
    if (value == null || value.isEmpty) {
      return 'Title is required';
    }

    if (value.length < 3) {
      return 'Title must be at least 3 characters';
    }

    if (value.length > 50) {
      return 'Title must be less than 50 characters';
    }

    return null;
  }

  static String? validateDescription(String? value) {
    if (value != null && value.length > 200) {
      return 'Description must be less than 200 characters';
    }
    return null;
  }

  static String? validateCategory(String? value) {
    if (value == null || value.isEmpty) {
      return 'Please select a category';
    }
    return null;
  }

  static String? validateDate(DateTime? date) {
    if (date == null) {
      return 'Date is required';
    }

    final now = DateTime.now();
    final futureLimit = now.add(const Duration(days: 365));

    if (date.isAfter(futureLimit)) {
      return 'Date cannot be more than a year in the future';
    }

    return null;
  }

  static String? validateBudgetAmount(String? value, double? spent) {
    final amountError = validateAmount(value);
    if (amountError != null) return amountError;

    if (spent != null) {
      final amount = double.parse(value!);
      if (amount < spent) {
        return 'Budget cannot be less than spent amount (\$${spent.toStringAsFixed(2)})';
      }
    }

    return null;
  }

  static String? validateEmail(String? value) {
    if (value == null || value.isEmpty) {
      return 'Email is required';
    }

    final emailRegex = RegExp(r'^[\w-\.]+@([\w-]+\.)+[\w-]{2,4}$');
    if (!emailRegex.hasMatch(value)) {
      return 'Please enter a valid email';
    }

    return null;
  }

  static String? validatePassword(String? value) {
    if (value == null || value.isEmpty) {
      return 'Password is required';
    }

    if (value.length < 8) {
      return 'Password must be at least 8 characters';
    }

    return null;
  }
}
