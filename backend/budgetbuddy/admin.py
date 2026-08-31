from django.contrib import admin
from .models import (
    Profile,
    Income,
    Expense,
    Budget,
    SavingsGoal,
    Notification,
    Report,
)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'role', 'monthly_income')
    search_fields = ('user__username', 'user__email')
    list_filter = ('role',)


@admin.register(Income)
class IncomeAdmin(admin.ModelAdmin):
    list_display = ('user', 'income_type', 'amount', 'date', 'created_at')
    search_fields = ('user__username', 'income_type', 'description')
    list_filter = ('date', 'income_type')


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'amount', 'date', 'created_at')
    search_fields = ('user__username', 'category', 'description')
    list_filter = ('date', 'category')


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'month', 'allocated_amount', 'created_at')
    search_fields = ('user__username', 'category')
    list_filter = ('month', 'category')


@admin.register(SavingsGoal)
class SavingsGoalAdmin(admin.ModelAdmin):
    list_display = ('user', 'goal_name', 'target_amount', 'amount_saved', 'target_date', 'created_at')
    search_fields = ('user__username', 'goal_name')
    list_filter = ('target_date',)


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'is_read', 'created_at')
    search_fields = ('user__username', 'title', 'message')
    list_filter = ('is_read', 'created_at')


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ('user', 'report_type', 'period_start', 'period_end', 'generated_at')
    search_fields = ('user__username', 'report_type')
    list_filter = ('report_type', 'period_start', 'period_end')

