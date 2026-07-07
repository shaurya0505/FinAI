from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("dashboard/data/", views.dashboard_chart_data, name="dashboard_chart_data"),
    path("transactions/", views.transaction_list, name="transaction_list"),
    path("transactions/export/", views.transaction_export_csv, name="transaction_export_csv"),
    path("transactions/uncategorized/", views.uncategorized_review, name="uncategorized_review"),
    path("transactions/add/", views.transaction_add, name="transaction_add"),
    path("transactions/<int:pk>/edit/", views.transaction_edit, name="transaction_edit"),
    path("transactions/<int:pk>/delete/", views.transaction_delete, name="transaction_delete"),
    path("budgets/", views.budget_list, name="budget_list"),
    path("login/", auth_views.LoginView.as_view(template_name="finance/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(next_page="login"), name="logout"),
]