from datetime import date

from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.paginator import Paginator
from django.db.models import Q
from django.shortcuts import get_object_or_404, redirect, render

from .forms import BudgetForm, CategoryForm, OperationForm
from .models import Budget, Category, Operation


@login_required
def operation_list(request):
    operations = Operation.objects.filter(user=request.user)

    start = request.GET.get('start')
    end = request.GET.get('end')
    operation_type = request.GET.get('type')
    category_id = request.GET.get('category')
    min_amount = request.GET.get('min_amount')
    max_amount = request.GET.get('max_amount')
    search = request.GET.get('q')

    if start:
        operations = operations.filter(date__gte=start)
    if end:
        operations = operations.filter(date__lte=end)
    if operation_type in ('RECETTE', 'DEPENSE'):
        operations = operations.filter(type=operation_type)
    if category_id:
        operations = operations.filter(category_id=category_id)
    if min_amount:
        operations = operations.filter(amount__gte=min_amount)
    if max_amount:
        operations = operations.filter(amount__lte=max_amount)
    if search:
        operations = operations.filter(
            Q(description__icontains=search) | Q(category__name__icontains=search)
        )

    page = Paginator(operations, 20).get_page(request.GET.get('page'))
    return render(request, 'finances/operation_list.html', {
        'page': page,
        'operations': page.object_list,
        'categories': Category.objects.filter(user=request.user),
    })


@login_required
def operation_create(request):
    if request.method == 'POST':
        form = OperationForm(request.POST, user=request.user)
        if form.is_valid():
            operation = form.save(commit=False)
            operation.user = request.user
            operation.save()
            messages.success(request, 'Opération ajoutée.')
            return redirect('operation_list')
    else:
        form = OperationForm(user=request.user)
    return render(request, 'finances/operation_form.html', {'form': form, 'title': 'Nouvelle opération'})


@login_required
def operation_update(request, pk):
    operation = get_object_or_404(Operation, pk=pk, user=request.user)
    if request.method == 'POST':
        form = OperationForm(request.POST, instance=operation, user=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Opération modifiée.')
            return redirect('operation_list')
    else:
        form = OperationForm(instance=operation, user=request.user)
    return render(request, 'finances/operation_form.html', {'form': form, 'title': 'Modifier l’opération'})


@login_required
def operation_delete(request, pk):
    operation = get_object_or_404(Operation, pk=pk, user=request.user)
    if request.method == 'POST':
        operation.delete()
        messages.success(request, 'Opération supprimée.')
        return redirect('operation_list')
    return render(request, 'finances/operation_confirm_delete.html', {'operation': operation})


@login_required
def category_list(request):
    if request.method == 'POST':
        form = CategoryForm(request.POST)
        if form.is_valid():
            category = form.save(commit=False)
            category.user = request.user
            try:
                category.save()
                messages.success(request, 'Catégorie ajoutée.')
                return redirect('category_list')
            except Exception:
                form.add_error('name', 'Cette catégorie existe déjà pour ce type.')
    else:
        form = CategoryForm()
    return render(request, 'finances/category_list.html', {
        'form': form,
        'categories': Category.objects.filter(user=request.user),
    })


@login_required
def category_update(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if request.method == 'POST':
        form = CategoryForm(request.POST, instance=category)
        if form.is_valid():
            form.save()
            messages.success(request, 'Catégorie modifiée.')
            return redirect('category_list')
    else:
        form = CategoryForm(instance=category)
    return render(request, 'finances/category_form.html', {'form': form, 'category': category})


@login_required
def category_delete(request, pk):
    category = get_object_or_404(Category, pk=pk, user=request.user)
    if not category.can_delete():
        messages.error(request, 'Cette catégorie contient des opérations. Supprimez-les ou réaffectez-les avant de la supprimer.')
        return redirect('category_list')
    if request.method == 'POST':
        category.delete()
        messages.success(request, 'Catégorie supprimée.')
        return redirect('category_list')
    return render(request, 'finances/category_confirm_delete.html', {'category': category})


@login_required
def budget_list(request):
    today = date.today()
    month = int(request.GET.get('month', today.month))
    year = int(request.GET.get('year', today.year))
    if request.method == 'POST':
        form = BudgetForm(request.POST, user=request.user)
        if form.is_valid():
            budget = form.save(commit=False)
            budget.user = request.user
            try:
                budget.save()
                messages.success(request, 'Budget enregistré.')
                return redirect(f"{request.path}?month={budget.month}&year={budget.year}")
            except Exception:
                form.add_error(None, 'Un budget existe déjà pour cette catégorie et cette période.')
    else:
        form = BudgetForm(initial={'month': month, 'year': year}, user=request.user)

    budgets = Budget.objects.filter(user=request.user, month=month, year=year).select_related('category')
    return render(request, 'finances/budget_list.html', {
        'form': form,
        'budgets': budgets,
        'month': month,
        'year': year,
    })
