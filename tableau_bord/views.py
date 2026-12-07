from datetime import date
from decimal import Decimal

from django.contrib.auth.decorators import login_required
from django.db.models import Sum
from django.shortcuts import render

from finances.models import Budget, Operation

MONTH_NAMES_FR = (
    'Janvier', 'Février', 'Mars', 'Avril', 'Mai', 'Juin',
    'Juillet', 'Août', 'Septembre', 'Octobre', 'Novembre', 'Décembre',
)


@login_required
def dashboard(request):
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    operations = Operation.objects.filter(
        user=request.user,
        date__year=year,
        date__month=month,
    )

    income = operations.filter(type=Operation.Type.INCOME).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    expense = operations.filter(type=Operation.Type.EXPENSE).aggregate(total=Sum('amount'))['total'] or Decimal('0')
    balance = income - expense

    expense_by_category = list(
        operations.filter(type=Operation.Type.EXPENSE)
        .values('category__name', 'category__color')
        .annotate(total=Sum('amount'))
        .order_by('-total')
    )

    spent_by_category = dict(
        operations.filter(type=Operation.Type.EXPENSE)
        .values_list('category_id')
        .annotate(total=Sum('amount'))
    )
    budgets = []
    for budget in Budget.objects.filter(user=request.user, month=month, year=year).select_related('category'):
        spent = spent_by_category.get(budget.category_id, Decimal('0'))
        percentage_used = (spent / budget.amount) * 100
        percentage = min(percentage_used, 100)
        budgets.append({
            'category': budget.category,
            'amount': budget.amount,
            'spent': spent,
            'percentage': percentage,
            'percentage_used': percentage_used,
            'color': 'success' if percentage_used < 75 else ('warning' if percentage_used <= 100 else 'danger'),
        })

    context = {
        'month': month,
        'year': year,
        'budget_count': len(budgets),
        'income': income,
        'expense': expense,
        'balance': balance,
        'expense_by_category': expense_by_category,
        'recent_operations': operations.order_by('-date', '-created_at')[:5],
        'budgets': budgets,
        'months': list(enumerate(MONTH_NAMES_FR, start=1)),
        'years': range(today.year - 5, today.year + 2),
        'expense_chart': {
            'labels': [item['category__name'] for item in expense_by_category],
            'values': [float(item['total']) for item in expense_by_category],
            'colors': [item['category__color'] for item in expense_by_category],
        },
    }
    return render(request, 'tableau_bord/dashboard.html', context)


@login_required
def annual(request, year):
    year = int(year)
    monthly = []
    cumulative = Decimal('0')
    income_total = Decimal('0')
    expense_total = Decimal('0')

    operations = Operation.objects.filter(user=request.user, date__year=year)
    for month in range(1, 13):
        month_operations = operations.filter(date__month=month)
        income = month_operations.filter(type=Operation.Type.INCOME).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        expense = month_operations.filter(type=Operation.Type.EXPENSE).aggregate(total=Sum('amount'))['total'] or Decimal('0')
        balance = income - expense
        cumulative += balance
        income_total += income
        expense_total += expense
        monthly.append({
            'month': month,
            'month_name': MONTH_NAMES_FR[month - 1],
            'income': income,
            'expense': expense,
            'balance': balance,
            'cumulative': cumulative,
        })

    today = date.today()
    context = {
        'year': year,
        'monthly': monthly,
        'income_total': income_total,
        'expense_total': expense_total,
        'balance_total': income_total - expense_total,
        'average_income': income_total / 12,
        'average_expense': expense_total / 12,
        'years': range(today.year - 5, today.year + 2),
        'annual_chart': {
            'labels': [item['month_name'] for item in monthly],
            'income': [float(item['income']) for item in monthly],
            'expense': [float(item['expense']) for item in monthly],
            'cumulative': [float(item['cumulative']) for item in monthly],
        },
    }
    return render(request, 'tableau_bord/annual.html', context)
