import 'dart:convert';
import 'package:http/http.dart' as http;
import '../config/config.dart';
import '../models/transaction.dart';
import '../models/category.dart';
import '../models/budget.dart';

class ApiService {
  final String baseUrl = AppConfig.apiEndpoint;
  final http.Client _client = http.Client();

  // Headers
  Map<String, String> get _headers => {
        'Content-Type': 'application/json',
        'Accept': 'application/json',
      };

  // Transactions
  Future<List<Transaction>> getTransactions({
    DateTime? startDate,
    DateTime? endDate,
    String? category,
  }) async {
    try {
      final queryParams = <String, String>{};
      if (startDate != null) queryParams['start_date'] = startDate.toIso8601String();
      if (endDate != null) queryParams['end_date'] = endDate.toIso8601String();
      if (category != null) queryParams['category'] = category;

      final uri = Uri.parse('$baseUrl/budget/transactions').replace(queryParameters: queryParams);
      final response = await _client.get(uri, headers: _headers);

      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);
        return data.map((json) => Transaction.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load transactions: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching transactions: $e');
    }
  }

  Future<Transaction> createTransaction(Transaction transaction) async {
    try {
      final response = await _client.post(
        Uri.parse('$baseUrl/budget/transactions'),
        headers: _headers,
        body: json.encode(transaction.toJson()),
      );

      if (response.statusCode == 201 || response.statusCode == 200) {
        return Transaction.fromJson(json.decode(response.body));
      } else {
        throw Exception('Failed to create transaction: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error creating transaction: $e');
    }
  }

  Future<Transaction> updateTransaction(String id, Transaction transaction) async {
    try {
      final response = await _client.put(
        Uri.parse('$baseUrl/budget/transactions/$id'),
        headers: _headers,
        body: json.encode(transaction.toJson()),
      );

      if (response.statusCode == 200) {
        return Transaction.fromJson(json.decode(response.body));
      } else {
        throw Exception('Failed to update transaction: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error updating transaction: $e');
    }
  }

  Future<void> deleteTransaction(String id) async {
    try {
      final response = await _client.delete(
        Uri.parse('$baseUrl/budget/transactions/$id'),
        headers: _headers,
      );

      if (response.statusCode != 200 && response.statusCode != 204) {
        throw Exception('Failed to delete transaction: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error deleting transaction: $e');
    }
  }

  // Categories
  Future<List<Category>> getCategories() async {
    try {
      final response = await _client.get(
        Uri.parse('$baseUrl/budget/categories'),
        headers: _headers,
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);
        return data.map((json) => Category.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load categories: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching categories: $e');
    }
  }

  // Budgets
  Future<List<Budget>> getBudgets() async {
    try {
      final response = await _client.get(
        Uri.parse('$baseUrl/budget/budgets'),
        headers: _headers,
      );

      if (response.statusCode == 200) {
        final List<dynamic> data = json.decode(response.body);
        return data.map((json) => Budget.fromJson(json)).toList();
      } else {
        throw Exception('Failed to load budgets: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching budgets: $e');
    }
  }

  Future<Budget> createBudget(Budget budget) async {
    try {
      final response = await _client.post(
        Uri.parse('$baseUrl/budget/budgets'),
        headers: _headers,
        body: json.encode(budget.toJson()),
      );

      if (response.statusCode == 201 || response.statusCode == 200) {
        return Budget.fromJson(json.decode(response.body));
      } else {
        throw Exception('Failed to create budget: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error creating budget: $e');
    }
  }

  Future<Budget> updateBudget(String id, Budget budget) async {
    try {
      final response = await _client.put(
        Uri.parse('$baseUrl/budget/budgets/$id'),
        headers: _headers,
        body: json.encode(budget.toJson()),
      );

      if (response.statusCode == 200) {
        return Budget.fromJson(json.decode(response.body));
      } else {
        throw Exception('Failed to update budget: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error updating budget: $e');
    }
  }

  Future<void> deleteBudget(String id) async {
    try {
      final response = await _client.delete(
        Uri.parse('$baseUrl/budget/budgets/$id'),
        headers: _headers,
      );

      if (response.statusCode != 200 && response.statusCode != 204) {
        throw Exception('Failed to delete budget: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error deleting budget: $e');
    }
  }

  // Analytics
  Future<Map<String, dynamic>> getAnalytics({
    DateTime? startDate,
    DateTime? endDate,
  }) async {
    try {
      final queryParams = <String, String>{};
      if (startDate != null) queryParams['start_date'] = startDate.toIso8601String();
      if (endDate != null) queryParams['end_date'] = endDate.toIso8601String();

      final uri = Uri.parse('$baseUrl/budget/analytics').replace(queryParameters: queryParams);
      final response = await _client.get(uri, headers: _headers);

      if (response.statusCode == 200) {
        return json.decode(response.body);
      } else {
        throw Exception('Failed to load analytics: ${response.statusCode}');
      }
    } catch (e) {
      throw Exception('Error fetching analytics: $e');
    }
  }

  void dispose() {
    _client.close();
  }
}
