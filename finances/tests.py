from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.test import TestCase

from .templatetags.finance_tags import amount_with_spaces
from .models import Budget, Category, Operation


class AmountFormattingTests(TestCase):
    def test_amount_uses_spaces_for_thousands(self):
        self.assertEqual(amount_with_spaces(Decimal('115000')), '115 000')
        self.assertEqual(amount_with_spaces(Decimal('1000000.50')), '1 000 000.50')
        self.assertEqual(amount_with_spaces(Decimal('-115000')), '-115 000')


class FinanceRulesTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='test', password='Securite123!')
        self.expense = Category.objects.create(
            user=self.user,
            name='Transport',
            type=Category.Type.EXPENSE,
        )
        self.income = Category.objects.create(
            user=self.user,
            name='Salaire',
            type=Category.Type.INCOME,
        )

    def test_positive_amount_is_required(self):
        operation = Operation(
            user=self.user,
            category=self.expense,
            type=Operation.Type.EXPENSE,
            amount=Decimal('-1.00'),
            date=date.today(),
        )
        with self.assertRaises(ValidationError):
            operation.full_clean()

    def test_category_must_match_operation_type(self):
        operation = Operation(
            user=self.user,
            category=self.income,
            type=Operation.Type.EXPENSE,
            amount=Decimal('10.00'),
            date=date.today(),
        )
        with self.assertRaises(ValidationError):
            operation.full_clean()

    def test_user_cannot_view_another_users_operations(self):
        other = User.objects.create_user(username='other', password='Securite123!')
        Operation.objects.create(
            user=other,
            category=Category.objects.create(
                user=other,
                name='Autre',
                type=Category.Type.EXPENSE,
            ),
            type=Operation.Type.EXPENSE,
            amount=Decimal('5.00'),
            date=date.today(),
        )
        self.client.force_login(self.user)
        response = self.client.get('/operations/')
        self.assertContains(response, 'Aucune opération.')

    def test_user_can_create_operation_with_own_category(self):
        self.client.force_login(self.user)
        response = self.client.post('/operations/nouvelle/', {
            'type': Operation.Type.EXPENSE,
            'amount': '12.50',
            'category': self.expense.pk,
            'date': date.today().isoformat(),
            'description': 'Courses',
        })

        self.assertRedirects(response, '/operations/')
        operation = Operation.objects.get(user=self.user)
        self.assertEqual(operation.category, self.expense)
        self.assertEqual(operation.amount, Decimal('12.50'))

    def test_category_list_shows_operation_count_and_category_icon(self):
        Operation.objects.create(
            user=self.user,
            category=self.expense,
            type=Operation.Type.EXPENSE,
            amount=Decimal('25.00'),
            date=date.today(),
        )
        self.client.force_login(self.user)

        response = self.client.get('/categories/')

        self.assertContains(response, 'Transport')
        self.assertContains(response, '1 opération')
        self.assertContains(response, 'bi-truck')
        self.assertContains(response, 'Nouvelle catégorie')
        self.assertContains(response, 'categoryCreateModal')

        response = self.client.post('/categories/', {
            'name': 'Courses',
            'type': Category.Type.EXPENSE,
            'color': '#ff8800',
        })

        self.assertRedirects(response, '/categories/')
        self.assertTrue(Category.objects.filter(user=self.user, name='Courses').exists())

    def test_operation_list_formats_amount_with_thousands_separator(self):
        Operation.objects.create(
            user=self.user,
            category=self.expense,
            type=Operation.Type.EXPENSE,
            amount=Decimal('115000.00'),
            date=date.today(),
        )
        self.client.force_login(self.user)

        response = self.client.get('/operations/')

        self.assertContains(response, '115 000.00 FCFA')

    def test_budget_list_shows_monthly_usage_and_over_budget_state(self):
        month = 5
        year = 2025
        Budget.objects.create(user=self.user, category=self.expense, amount=Decimal('100.00'), month=month, year=year)
        over_budget_category = Category.objects.create(
            user=self.user,
            name='Logement',
            type=Category.Type.EXPENSE,
        )
        Budget.objects.create(
            user=self.user,
            category=over_budget_category,
            amount=Decimal('100.00'),
            month=month,
            year=year,
        )
        Operation.objects.create(
            user=self.user,
            category=self.expense,
            type=Operation.Type.EXPENSE,
            amount=Decimal('60.00'),
            date=date(year, month, 10),
        )
        Operation.objects.create(
            user=self.user,
            category=over_budget_category,
            type=Operation.Type.EXPENSE,
            amount=Decimal('125.00'),
            date=date(year, month, 11),
        )
        self.client.force_login(self.user)

        response = self.client.get('/budgets/', {'month': month, 'year': year})

        self.assertContains(response, '60%')
        self.assertContains(response, '125%')
        self.assertContains(response, 'bg-success')
        self.assertContains(response, 'bg-danger')
        self.assertContains(response, 'style="width: 100%"')

        dashboard_response = self.client.get('/dashboard/', {'month': month, 'year': year})

        self.assertContains(dashboard_response, '60%')
        self.assertContains(dashboard_response, '125%')
        self.assertContains(dashboard_response, 'bg-danger')
        self.assertEqual(dashboard_response.context['budget_count'], 2)
