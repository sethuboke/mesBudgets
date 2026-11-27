from django.contrib.auth.models import User
from django.test import TestCase
from django.urls import reverse


class DashboardNavigationTests(TestCase):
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
