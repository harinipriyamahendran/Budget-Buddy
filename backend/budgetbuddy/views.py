from rest_framework import status, generics, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Income, Expense, Budget, SavingsGoal, Notification, Report

from .serializers import (
    RegisterSerializer,
    UserSerializer,
    IncomeSerializer,
    ExpenseSerializer,
    BudgetSerializer,
    SavingsGoalSerializer,
    NotificationSerializer,
    ReportSerializer,
)


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    def validate(self, attrs):
        data = super().validate(attrs)

        role = 'student'

        if hasattr(self.user, 'profile'):
            role = self.user.profile.role

        data['username'] = self.user.username
        data['email'] = self.user.email
        data['role'] = role

        return data


class CustomTokenObtainPairView(TokenObtainPairView):
    serializer_class = CustomTokenObtainPairSerializer


class RegisterView(generics.CreateAPIView):
    permission_classes = [permissions.AllowAny]
    serializer_class = RegisterSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        user = serializer.save()

        refresh = RefreshToken.for_user(user)

        role = 'student'

        if hasattr(user, 'profile'):
            role = user.profile.role

        return Response(
            {
                'message': 'User registered successfully',
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'email': user.email,
                    'role': role,
                },
                'tokens': {
                    'refresh': str(refresh),
                    'access': str(refresh.access_token),
                }
            },
            status=status.HTTP_201_CREATED
        )


class ProtectedView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        user = request.user

        role = 'student'

        if hasattr(user, 'profile'):
            role = user.profile.role

        return Response(
            {
                'message': 'Authentication successful',
                'username': user.username,
                'role': role,
                'email': user.email,
            }
        )


# ---------------------------------------------------------
# INCOME
# ---------------------------------------------------------

class IncomeListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = IncomeSerializer

    def get_queryset(self):
        return Income.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class IncomeDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = IncomeSerializer

    def get_queryset(self):
        return Income.objects.filter(user=self.request.user)


# ---------------------------------------------------------
# EXPENSE
# ---------------------------------------------------------

class ExpenseListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ExpenseSerializer

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


class ExpenseDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ExpenseSerializer

    def get_queryset(self):
        return Expense.objects.filter(user=self.request.user)


# ---------------------------------------------------------
# BUDGET
# ---------------------------------------------------------

class BudgetListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = BudgetSerializer

    def get_queryset(self):
        return Budget.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ---------------------------------------------------------
# SAVINGS GOALS
# ---------------------------------------------------------

class SavingsGoalListCreateView(generics.ListCreateAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = SavingsGoalSerializer

    def get_queryset(self):
        return SavingsGoal.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        serializer.save(user=self.request.user)


# ---------------------------------------------------------
# NOTIFICATIONS
# ---------------------------------------------------------

class NotificationListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = NotificationSerializer

    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)


# ---------------------------------------------------------
# REPORTS
# ---------------------------------------------------------

class ReportListView(generics.ListAPIView):
    permission_classes = [permissions.IsAuthenticated]
    serializer_class = ReportSerializer

    def get_queryset(self):
        return Report.objects.filter(user=self.request.user)


# ---------------------------------------------------------
# API ROOT
# ---------------------------------------------------------

class ApiRootView(APIView):
    permission_classes = [permissions.AllowAny]

    def get(self, request):
        return Response(
            {
                'name': 'BudgetBuddy API',
                'version': 'Milestone 1',
                'status': 'online',
                'endpoints': {
                    'auth_register': '/api/auth/register/',
                    'auth_login': '/api/auth/login/',
                    'token_refresh': '/api/auth/token/refresh/',
                    'auth_protected': '/api/auth/protected/',
                    'incomes': '/api/incomes/',
                    'income_detail': '/api/incomes/<id>/',
                    'expenses': '/api/expenses/',
                    'expense_detail': '/api/expenses/<id>/',
                    'budgets': '/api/budgets/',
                    'savings_goals': '/api/savings-goals/',
                    'notifications': '/api/notifications/',
                    'reports': '/api/reports/',
                    'admin': '/admin/',
                }
            }
        )