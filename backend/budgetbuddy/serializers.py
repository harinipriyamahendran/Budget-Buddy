from decimal import Decimal
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from .models import Profile, Income, Expense, Budget, SavingsGoal, Notification, Report


class RegisterSerializer(serializers.ModelSerializer):
    email = serializers.EmailField(required=True)
    password = serializers.CharField(write_only=True, required=True, min_length=6)
    password_confirm = serializers.CharField(write_only=True, required=True, min_length=6)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'password', 'password_confirm')

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError('A user with that username already exists.')
        return value

    def validate_email(self, value):
        if not value:
            raise serializers.ValidationError('Email is required.')
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError('A user with that email already exists.')
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({'password_confirm': 'Passwords do not match.'})
        validate_password(attrs['password'])
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data['email'],
            password=validated_data['password']
        )
        return user


class ProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = Profile
        fields = ('monthly_income', 'financial_preferences', 'role')


class UserSerializer(serializers.ModelSerializer):
    profile = ProfileSerializer(read_only=True)

    class Meta:
        model = User
        fields = ('id', 'username', 'email', 'profile')


class IncomeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Income
        fields = ('id', 'user', 'amount', 'income_type', 'date', 'description', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')

    def validate_amount(self, value):
        if value < Decimal('0.00'):
            raise serializers.ValidationError('Income amount cannot be negative.')
        return value


class ExpenseSerializer(serializers.ModelSerializer):
    class Meta:
        model = Expense
        fields = ('id', 'user', 'amount', 'category', 'date', 'description', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')

    def validate_amount(self, value):
        if value < Decimal('0.00'):
            raise serializers.ValidationError('Expense amount cannot be negative.')
        return value


class BudgetSerializer(serializers.ModelSerializer):
    class Meta:
        model = Budget
        fields = ('id', 'user', 'month', 'category', 'allocated_amount', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')

    def validate_allocated_amount(self, value):
        if value < Decimal('0.00'):
            raise serializers.ValidationError('Budget allocated amount cannot be negative.')
        return value

    def validate(self, attrs):
        request = self.context.get('request')
        user = getattr(request, 'user', None)
        month = attrs.get('month', getattr(self.instance, 'month', None))
        category = attrs.get('category', getattr(self.instance, 'category', None))

        if user and month and category:
            qs = Budget.objects.filter(user=user, month=month, category=category)
            if self.instance:
                qs = qs.exclude(pk=self.instance.pk)
            if qs.exists():
                raise serializers.ValidationError('A budget for this month and category already exists.')
        return attrs


class SavingsGoalSerializer(serializers.ModelSerializer):
    class Meta:
        model = SavingsGoal
        fields = ('id', 'user', 'goal_name', 'target_amount', 'amount_saved', 'target_date', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')

    def validate_target_amount(self, value):
        if value < Decimal('0.00'):
            raise serializers.ValidationError('Target amount cannot be negative.')
        return value

    def validate_amount_saved(self, value):
        if value < Decimal('0.00'):
            raise serializers.ValidationError('Amount saved cannot be negative.')
        return value


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = ('id', 'user', 'title', 'message', 'is_read', 'created_at')
        read_only_fields = ('id', 'user', 'created_at')


class ReportSerializer(serializers.ModelSerializer):
    class Meta:
        model = Report
        fields = ('id', 'user', 'report_type', 'period_start', 'period_end', 'generated_at')
        read_only_fields = ('id', 'user', 'generated_at')
