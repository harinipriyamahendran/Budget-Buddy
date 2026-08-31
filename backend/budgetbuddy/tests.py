from decimal import Decimal
from datetime import date
from django.test import TestCase
from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.db.utils import IntegrityError
from rest_framework.test import APITestCase
from rest_framework import status

from .models import (
    Profile,
    Income,
    Expense,
    Budget,
    SavingsGoal,
    Notification,
    Report,
)


class ModelIntegrityTests(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(
            username='testuser',
            email='testuser@example.com',
            password='TestPassword123!'
        )

    def test_profile_auto_created_with_default_student_role(self):
        self.assertTrue(hasattr(self.user, 'profile'))
        self.assertEqual(self.user.profile.role, 'student')

    def test_negative_income_validation(self):
        income = Income(
            user=self.user,
            income_type='Salary',
            amount=Decimal('-100.00'),
            date=date(2026, 8, 1)
        )
        with self.assertRaises((ValidationError, IntegrityError)):
            income.full_clean()
            income.save()

    def test_negative_expense_validation(self):
        expense = Expense(
            user=self.user,
            category='Food',
            amount=Decimal('-50.00'),
            date=date(2026, 8, 1)
        )
        with self.assertRaises((ValidationError, IntegrityError)):
            expense.full_clean()
            expense.save()

    def test_negative_budget_validation(self):
        budget = Budget(
            user=self.user,
            category='Food',
            month=date(2026, 8, 1),
            allocated_amount=Decimal('-200.00')
        )
        with self.assertRaises((ValidationError, IntegrityError)):
            budget.full_clean()
            budget.save()

    def test_negative_savings_target_validation(self):
        goal = SavingsGoal(
            user=self.user,
            goal_name='Car',
            target_amount=Decimal('-5000.00'),
            amount_saved=Decimal('0.00')
        )
        with self.assertRaises((ValidationError, IntegrityError)):
            goal.full_clean()
            goal.save()

    def test_duplicate_budget_prevention(self):
        Budget.objects.create(
            user=self.user,
            month=date(2026, 8, 1),
            category='Food',
            allocated_amount=Decimal('500.00')
        )
        duplicate = Budget(
            user=self.user,
            month=date(2026, 8, 1),
            category='Food',
            allocated_amount=Decimal('800.00')
        )
        with self.assertRaises(IntegrityError):
            duplicate.save()

    def test_cascade_delete_records_when_user_deleted(self):
        Income.objects.create(
            user=self.user,
            income_type='Allowance',
            amount=Decimal('100.00'),
            date=date(2026, 8, 1)
        )
        Expense.objects.create(
            user=self.user,
            category='Transport',
            amount=Decimal('30.00'),
            date=date(2026, 8, 2)
        )
        Budget.objects.create(
            user=self.user,
            month=date(2026, 8, 1),
            category='Transport',
            allocated_amount=Decimal('100.00')
        )
        SavingsGoal.objects.create(
            user=self.user,
            goal_name='Phone',
            target_amount=Decimal('1000.00')
        )
        Notification.objects.create(
            user=self.user,
            title='Alert',
            message='Test Alert'
        )
        Report.objects.create(
            user=self.user,
            report_type='Monthly',
            period_start=date(2026, 8, 1),
            period_end=date(2026, 8, 31)
        )

        user_id = self.user.id
        self.user.delete()

        self.assertEqual(Income.objects.filter(user_id=user_id).count(), 0)
        self.assertEqual(Expense.objects.filter(user_id=user_id).count(), 0)
        self.assertEqual(Budget.objects.filter(user_id=user_id).count(), 0)
        self.assertEqual(SavingsGoal.objects.filter(user_id=user_id).count(), 0)
        self.assertEqual(Notification.objects.filter(user_id=user_id).count(), 0)
        self.assertEqual(Report.objects.filter(user_id=user_id).count(), 0)


class AuthAndAPITests(APITestCase):
    def setUp(self):
        # Create User A
        self.user_a = User.objects.create_user(
            username='user_a',
            email='user_a@example.com',
            password='PasswordA123!'
        )
        # Create User B
        self.user_b = User.objects.create_user(
            username='user_b',
            email='user_b@example.com',
            password='PasswordB123!'
        )

    def test_registration_success(self):
        data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'NewUserPass123!',
            'password_confirm': 'NewUserPass123!'
        }
        res = self.client.post('/api/auth/register/', data)
        self.assertEqual(res.status_code, status.HTTP_201_CREATED)
        self.assertIn('tokens', res.data)
        self.assertIn('access', res.data['tokens'])
        self.assertIn('refresh', res.data['tokens'])
        
        # Verify user password is encrypted and not plain text
        user = User.objects.get(username='newuser')
        self.assertNotEqual(user.password, 'NewUserPass123!')
        self.assertTrue(user.check_password('NewUserPass123!'))

    def test_registration_duplicate_username(self):
        data = {
            'username': 'user_a',
            'email': 'different@example.com',
            'password': 'Password123!',
            'password_confirm': 'Password123!'
        }
        res = self.client.post('/api/auth/register/', data)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_registration_password_mismatch(self):
        data = {
            'username': 'mismatchuser',
            'email': 'mismatch@example.com',
            'password': 'Password123!',
            'password_confirm': 'Different123!'
        }
        res = self.client.post('/api/auth/register/', data)
        self.assertEqual(res.status_code, status.HTTP_400_BAD_REQUEST)

    def test_login_success(self):
        res = self.client.post('/api/auth/login/', {
            'username': 'user_a',
            'password': 'PasswordA123!'
        })
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertIn('access', res.data)
        self.assertIn('refresh', res.data)
        self.assertEqual(res.data['username'], 'user_a')
        self.assertEqual(res.data['role'], 'student')

    def test_login_invalid_credentials(self):
        res = self.client.post('/api/auth/login/', {
            'username': 'user_a',
            'password': 'WrongPassword!'
        })
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_without_token(self):
        res = self.client.get('/api/auth/protected/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_with_invalid_token(self):
        self.client.credentials(HTTP_AUTHORIZATION='Bearer invalidtoken123')
        res = self.client.get('/api/auth/protected/')
        self.assertEqual(res.status_code, status.HTTP_401_UNAUTHORIZED)

    def test_protected_endpoint_with_valid_token(self):
        login_res = self.client.post('/api/auth/login/', {
            'username': 'user_a',
            'password': 'PasswordA123!'
        })
        token = login_res.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token}')
        res = self.client.get('/api/auth/protected/')
        self.assertEqual(res.status_code, status.HTTP_200_OK)
        self.assertEqual(res.data['message'], 'Authentication successful')
        self.assertEqual(res.data['username'], 'user_a')
        self.assertEqual(res.data['role'], 'student')

    def test_user_isolation_for_financial_records(self):
        # Create records for User A
        Income.objects.create(
            user=self.user_a,
            income_type='User A Income',
            amount=Decimal('1000.00'),
            date=date(2026, 8, 1)
        )
        Expense.objects.create(
            user=self.user_a,
            category='User A Expense',
            amount=Decimal('200.00'),
            date=date(2026, 8, 2)
        )

        # Create records for User B
        Income.objects.create(
            user=self.user_b,
            income_type='User B Secret Income',
            amount=Decimal('9999.00'),
            date=date(2026, 8, 1)
        )
        Expense.objects.create(
            user=self.user_b,
            category='User B Secret Expense',
            amount=Decimal('8888.00'),
            date=date(2026, 8, 2)
        )

        # Login as User A
        login_a = self.client.post('/api/auth/login/', {
            'username': 'user_a',
            'password': 'PasswordA123!'
        })
        token_a = login_a.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token_a}')

        # Check incomes
        res_incomes = self.client.get('/api/incomes/')
        self.assertEqual(res_incomes.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_incomes.data), 1)
        self.assertEqual(res_incomes.data[0]['income_type'], 'User A Income')

        # Check expenses
        res_expenses = self.client.get('/api/expenses/')
        self.assertEqual(res_expenses.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_expenses.data), 1)
        self.assertEqual(res_expenses.data[0]['category'], 'User A Expense')

        # Login as User B
        login_b = self.client.post('/api/auth/login/', {
            'username': 'user_b',
            'password': 'PasswordB123!'
        })
        token_b = login_b.data['access']
        self.client.credentials(HTTP_AUTHORIZATION=f'Bearer {token_b}')

        # Check incomes for User B
        res_b_incomes = self.client.get('/api/incomes/')
        self.assertEqual(res_b_incomes.status_code, status.HTTP_200_OK)
        self.assertEqual(len(res_b_incomes.data), 1)
        self.assertEqual(res_b_incomes.data[0]['income_type'], 'User B Secret Income')

        # User B creates an expense
        post_expense = self.client.post('/api/expenses/', {
            'amount': '300.00',
            'category': 'Books',
            'date': '2026-08-05',
            'description': 'DRF study books'
        })
        self.assertEqual(post_expense.status_code, status.HTTP_201_CREATED)

        # Verify new expense is associated with User B, NOT User A
        self.assertEqual(Expense.objects.filter(user=self.user_b).count(), 2)
        self.assertEqual(Expense.objects.filter(user=self.user_a).count(), 1)

