from datetime import date
from dateutil.relativedelta import relativedelta
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from django.db.models import Sum
from django.http import JsonResponse

from .models import Transaction, Budget, Category
from .forms import TransactionForm, BudgetForm
from .categorization import categorize


@login_required
def transaction_list(request):
    transactions = Transaction.objects.filter(user=request.user)
    return render(request, "finance/transaction_list.html", {"transactions": transactions})


@login_required
def transaction_add(request):
    if request.method == "POST":
        form = TransactionForm(request.POST)
        if form.is_valid():
            txn = form.save(commit=False)
            txn.user = request.user
            # Auto-categorize if the user didn't pick a category
            if not txn.category:
                category_name = categorize(txn.description)
                category, _ = Category.objects.get_or_create(name=category_name)
                txn.category = category
            txn.save()
            return redirect("transaction_list")
    else:
        form = TransactionForm()
    return render(request, "finance/transaction_form.html", {"form": form})


@login_required
def transaction_edit(request, pk):
    txn = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == "POST":
        form = TransactionForm(request.POST, instance=txn)
        if form.is_valid():
            form.save()
            return redirect("transaction_list")
    else:
        form = TransactionForm(instance=txn)
    return render(request, "finance/transaction_form.html", {"form": form})


@login_required
def transaction_delete(request, pk):
    txn = get_object_or_404(Transaction, pk=pk, user=request.user)
    if request.method == "POST":
        txn.delete()
        return redirect("transaction_list")
    return render(request, "finance/transaction_confirm_delete.html", {"transaction": txn})


@login_required
def budget_list(request):
    budgets = Budget.objects.filter(user=request.user)
    if request.method == "POST":
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            budget.save()
            return redirect("budget_list")
    else:
        form = BudgetForm()
    return render(request, "finance/budget_list.html", {"budgets": budgets, "form": form})


def _month_bounds(offset=0):
    today = date.today().replace(day=1) + relativedelta(months=offset)
    next_month = today + relativedelta(months=1)
    return today, next_month


@login_required
def dashboard(request):
    this_month_start, next_month_start = _month_bounds(0)
    last_month_start, _ = _month_bounds(-1)

    this_month_txns = Transaction.objects.filter(
        user=request.user, type="expense", date__gte=this_month_start, date__lt=next_month_start
    )
    last_month_txns = Transaction.objects.filter(
        user=request.user, type="expense", date__gte=last_month_start, date__lt=this_month_start
    )

    category_totals = (
        this_month_txns.values("category__name")
        .annotate(total=Sum("amount"))
        .order_by("-total")
    )

    this_month_total = this_month_txns.aggregate(total=Sum("amount"))["total"] or 0
    last_month_total = last_month_txns.aggregate(total=Sum("amount"))["total"] or 0

    trend_pct = None
    if last_month_total:
        trend_pct = round(((this_month_total - last_month_total) / last_month_total) * 100, 1)

    # Budget check: flag categories over 80% of their monthly limit
    budget_alerts = []
    for budget in Budget.objects.filter(user=request.user):
        spent = this_month_txns.filter(category=budget.category).aggregate(total=Sum("amount"))["total"] or 0
        pct_used = (spent / budget.monthly_limit) * 100 if budget.monthly_limit else 0
        if pct_used >= 80:
            budget_alerts.append({
                "category": budget.category.name,
                "spent": spent,
                "limit": budget.monthly_limit,
                "pct_used": round(pct_used, 1),
            })

    context = {
        "category_totals": list(category_totals),
        "this_month_total": this_month_total,
        "last_month_total": last_month_total,
        "trend_pct": trend_pct,
        "budget_alerts": budget_alerts,
    }
    return render(request, "finance/dashboard.html", context)


@login_required
def dashboard_chart_data(request):
    """JSON endpoint feeding Chart.js on the dashboard."""
    this_month_start, next_month_start = _month_bounds(0)
    txns = Transaction.objects.filter(
        user=request.user, type="expense", date__gte=this_month_start, date__lt=next_month_start
    )
    data = list(txns.values("category__name").annotate(total=Sum("amount")).order_by("-total"))
    return JsonResponse({
        "labels": [d["category__name"] or "Uncategorized" for d in data],
        "totals": [float(d["total"]) for d in data],
    })
