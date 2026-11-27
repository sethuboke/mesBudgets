from django.contrib import admin

from .models import Budget, Category, Operation


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'user', 'type', 'color')
    list_filter = ('type',)
    search_fields = ('name', 'user__username')


@admin.register(Operation)
class OperationAdmin(admin.ModelAdmin):
    list_display = ('date', 'user', 'category', 'type', 'amount')
    list_filter = ('type', 'date')
    search_fields = ('description', 'category__name', 'user__username')


@admin.register(Budget)
class BudgetAdmin(admin.ModelAdmin):
    list_display = ('user', 'category', 'amount', 'month', 'year')
    list_filter = ('year', 'month')
