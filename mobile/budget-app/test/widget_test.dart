import 'package:flutter_test/flutter_test.dart';
import 'package:budget_app/main.dart';

void main() {
  testWidgets('App launches successfully', (WidgetTester tester) async {
    // Build our app and trigger a frame.
    await tester.pumpWidget(const BudgetApp());

    // Verify that the app has a bottom navigation bar
    expect(find.text('Dashboard'), findsOneWidget);
    expect(find.text('Transactions'), findsOneWidget);
    expect(find.text('Budgets'), findsOneWidget);
    expect(find.text('Analytics'), findsOneWidget);
  });

  testWidgets('Navigation works', (WidgetTester tester) async {
    await tester.pumpWidget(const BudgetApp());

    // Tap on Transactions tab
    await tester.tap(find.text('Transactions'));
    await tester.pumpAndSettle();

    // Verify we're on the transactions screen
    expect(find.text('No transactions yet'), findsOneWidget);
  });
}
