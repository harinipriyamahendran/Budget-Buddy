from decimal import Decimal
from datetime import date
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from budgetbuddy.models import (
    Profile,
    Income,
    Expense,
    Budget,
    SavingsGoal,
    Notification,
    Report,
)


class Command(BaseCommand):
    help = 'Seed database with realistic initial test data for Milestone 1'

    def handle(self, *args, **kwargs):
        self.stdout.write('Seeding database...')

        # 1. Create or get student1
        user, created = User.objects.get_or_create(
            username='student1',
            defaults={
                'email': 'student1@budgetbuddy.local',
                'first_name': 'Student',
                'last_name': 'One',
            }
        )
        user.set_password('Password123!')
        user.save()

        # Update profile
        profile = user.profile
        profile.role = 'student'
        profile.monthly_income = Decimal('20000.00')
        profile.financial_preferences = {'currency': 'INR', 'alert_threshold': 80}
        profile.save()

        self.stdout.write('User student1 (password: Password123!) ready.')

        # 2. Incomes
        Income.objects.filter(user=user).delete()
        Income.objects.create(
            user=user,
            income_type='Pocket Money',
            amount=Decimal('5000.00'),
            date=date(2026, 8, 1),
            description='Monthly pocket allowance from parents'
        )
        Income.objects.create(
            user=user,
            income_type='Scholarship',
            amount=Decimal('15000.00'),
            date=date(2026, 8, 5),
            description='Infosys Springboard Merit Scholarship stipend'
        )
        self.stdout.write('Incomes created.')

        # 3. Expenses
        Expense.objects.filter(user=user).delete()
        Expense.objects.create(
            user=user,
            category='Food',
            amount=Decimal('2500.00'),
            date=date(2026, 8, 10),
            description='Cafeteria meals and groceries'
        )
        Expense.objects.create(
            user=user,
            category='Travel',
            amount=Decimal('1200.00'),
            date=date(2026, 8, 12),
            description='Monthly campus transit pass'
        )
        Expense.objects.create(
            user=user,
            category='Education',
            amount=Decimal('3500.00'),
            date=date(2026, 8, 15),
            description='Textbooks and online course certificates'
        )
        Expense.objects.create(
            user=user,
            category='Entertainment',
            amount=Decimal('800.00'),
            date=date(2026, 8, 20),
            description='Weekend movie with college friends'
        )
        self.stdout.write('Expenses created.')

        # 4. Budget
        Budget.objects.filter(user=user).delete()
        Budget.objects.create(
            user=user,
            month=date(2026, 8, 1),
            category='Food',
            allocated_amount=Decimal('4000.00')
        )
        self.stdout.write('Budget created.')

        # 5. Savings Goal
        SavingsGoal.objects.filter(user=user).delete()
        SavingsGoal.objects.create(
            user=user,
            goal_name='New Laptop Fund',
            target_amount=Decimal('60000.00'),
            amount_saved=Decimal('15000.00'),
            target_date=date(2026, 12, 31)
        )
        self.stdout.write('Savings Goal created.')

        # 6. Notification
        Notification.objects.filter(user=user).delete()
        Notification.objects.create(
            user=user,
            title='Budget Reminder',
            message='You have spent 2500.00 of your 4000.00 Food monthly budget (62.5%).',
            is_read=False
        )
        self.stdout.write('Notification created.')

        # 7. Report
        Report.objects.filter(user=user).delete()
        Report.objects.create(
            user=user,
            report_type='Monthly Summary',
            period_start=date(2026, 8, 1),
            period_end=date(2026, 8, 31)
        )
        self.stdout.write('Report created.')

        self.stdout.write(self.style.SUCCESS('Database seeding completed successfully!'))
