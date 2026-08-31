from django.urls import path

from rest_framework_simplejwt.views import TokenRefreshView

from .views import (
    RegisterView,
    CustomTokenObtainPairView,
    ProtectedView,

    IncomeListCreateView,
    IncomeDetailView,

    ExpenseListCreateView,
    ExpenseDetailView,

    BudgetListCreateView,
    SavingsGoalListCreateView,
    NotificationListView,
    ReportListView,
    ApiRootView,
)


urlpatterns = [

    # API Root
    path('', ApiRootView.as_view(), name='api_root'),

    # Authentication
    path(
        'auth/register/',
        RegisterView.as_view(),
        name='auth_register'
    ),

    path(
        'auth/login/',
        CustomTokenObtainPairView.as_view(),
        name='auth_login'
    ),

    path(
        'auth/token/refresh/',
        TokenRefreshView.as_view(),
        name='token_refresh'
    ),

    path(
        'auth/protected/',
        ProtectedView.as_view(),
        name='auth_protected'
    ),

    # Income
    path(
        'incomes/',
        IncomeListCreateView.as_view(),
        name='income_list_create'
    ),

    path(
        'incomes/<int:pk>/',
        IncomeDetailView.as_view(),
        name='income_detail'
    ),

    # Expenses
    path(
        'expenses/',
        ExpenseListCreateView.as_view(),
        name='expense_list_create'
    ),

    path(
        'expenses/<int:pk>/',
        ExpenseDetailView.as_view(),
        name='expense_detail'
    ),

    # Budgets
    path(
        'budgets/',
        BudgetListCreateView.as_view(),
        name='budget_list_create'
    ),

    # Savings Goals
    path(
        'savings-goals/',
        SavingsGoalListCreateView.as_view(),
        name='savings_goal_list_create'
    ),

    # Notifications
    path(
        'notifications/',
        NotificationListView.as_view(),
        name='notification_list'
    ),

    # Reports
    path(
        'reports/',
        ReportListView.as_view(),
        name='report_list'
    ),
]