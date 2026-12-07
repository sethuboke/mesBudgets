import re
from datetime import date
from decimal import Decimal

from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse

from finances.models import Category, Operation


class DashboardNavigationTests(TestCase):
    def test_annual_chart_has_monthly_income_and_expense_on_shared_axis(self):
        user = User.objects.create_user(username='annual-test', password='Securite123!')
        income_category = Category.objects.create(
            user=user,
            name='Salaire test',
            type=Category.Type.INCOME,
        )
        expense_category = Category.objects.create(
            user=user,
            name='Transport test',
            type=Category.Type.EXPENSE,
        )
        Operation.objects.create(
            user=user,
            category=income_category,
            type=Operation.Type.INCOME,
            amount=Decimal('150000.00'),
            date=date(2026, 3, 10),
        )
        Operation.objects.create(
            user=user,
            category=expense_category,
            type=Operation.Type.EXPENSE,
            amount=Decimal('45000.00'),
            date=date(2026, 3, 12),
        )
        self.client.force_login(user)

        response = self.client.get(reverse('annual', args=[2026]))
        chart_data = response.context['annual_chart']

        self.assertIsInstance(chart_data, dict)
        self.assertEqual(chart_data['income'][2], 150000.0)
        self.assertEqual(chart_data['expense'][2], 45000.0)
        self.assertEqual(chart_data['labels'][2], 'Mars')
        self.assertContains(response, "type: 'line'")
        self.assertEqual(response.content.decode().count("yAxisID: 'y'"), 2)

    def test_dashboard_shows_finance_summary_and_quick_actions(self):
        user = User.objects.create_user(username='summary-test', password='Securite123!')
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Mon Budget')
        self.assertContains(response, 'Recettes totales')
        self.assertContains(response, 'Dépenses totales')
        self.assertContains(response, 'Budgets actifs')
        self.assertContains(response, 'Suivi des budgets')
        self.assertContains(response, 'Accès rapide')
        self.assertEqual(response.content.decode().count('class="dashboard-stat '), 4)
        self.assertIsInstance(response.context['expense_chart'], dict)
        self.assertContains(response, reverse('operation_create'))
        self.assertContains(response, reverse('budget_list'))
        self.assertContains(response, reverse('annual', args=[response.context['year']]))

    def test_dashboard_selects_the_requested_year_only(self):
        user = User.objects.create_user(username='year-test', password='Securite123!')
        self.client.force_login(user)
        selected_year = date.today().year - 1

        response = self.client.get(reverse('dashboard'), {'year': selected_year})

        self.assertEqual(response.context['year'], selected_year)
        selected_year_options = re.findall(
            r'<option value="(\d+)" selected>(\d+)</option>',
            response.content.decode(),
        )
        self.assertEqual(selected_year_options, [(str(selected_year), str(selected_year))])

    def test_dashboard_highlights_all_main_modules(self):
        user = User.objects.create_user(username='test', password='Securite123!')
        self.client.force_login(user)

        response = self.client.get(reverse('dashboard'))

        self.assertEqual(response.status_code, 200)
        for label, url_name in (
            ('Tableau de bord', 'dashboard'),
            ('Opérations', 'operation_list'),
            ('Catégories', 'category_list'),
            ('Budgets', 'budget_list'),
        ):
            with self.subTest(module=label):
                self.assertContains(response, label)
                self.assertContains(response, reverse(url_name))
