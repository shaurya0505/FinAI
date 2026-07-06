from django import forms
from .models import Transaction, Budget, Category


class TransactionForm(forms.ModelForm):
    class Meta:
        model = Transaction
        fields = ["amount", "description", "type", "category", "date"]
        widgets = {
            "date": forms.DateInput(attrs={"type": "date"}),
        }


class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = ["category", "monthly_limit"]
