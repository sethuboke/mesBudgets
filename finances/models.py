from django.contrib.auth.models import User
from django.core.exceptions import ValidationError
from django.core.validators import MinValueValidator
from django.db import models


class Category(models.Model):
    class Type(models.TextChoices):
        EXPENSE = 'DEPENSE', 'Dépense'
        INCOME = 'RECETTE', 'Recette'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='categories')
    name = models.CharField(max_length=100)
    type = models.CharField(max_length=7, choices=Type.choices)
    color = models.CharField(max_length=7, default='#0d6efd')

    class Meta:
        ordering = ['type', 'name']
        constraints = [
            models.UniqueConstraint(fields=['user', 'name', 'type'], name='unique_category_per_user'),
        ]

    def __str__(self):
        return self.name

    def can_delete(self):
        return not self.operations.exists()


class Operation(models.Model):
    class Type(models.TextChoices):
        EXPENSE = 'DEPENSE', 'Dépense'
        INCOME = 'RECETTE', 'Recette'

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='operations')
    category = models.ForeignKey(Category, on_delete=models.PROTECT, related_name='operations')
    type = models.CharField(max_length=7, choices=Type.choices)
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    date = models.DateField()
    description = models.CharField(max_length=255, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date', '-created_at']
        indexes = [
            models.Index(fields=['user', 'date']),
            models.Index(fields=['user', 'type']),
        ]

    def clean(self):
        if self.category_id and self.category.type != self.type:
            raise ValidationError({'category': "La catégorie doit être du même type que l'opération."})
        if self.category_id and self.category.user_id != self.user_id:
            raise ValidationError({'category': "Cette catégorie ne vous appartient pas."})

    def __str__(self):
        return f"{self.category.name} - {self.amount}"


class Budget(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='budgets')
    category = models.ForeignKey(Category, on_delete=models.CASCADE, related_name='budgets')
    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        validators=[MinValueValidator(0.01)],
    )
    month = models.PositiveSmallIntegerField()
    year = models.PositiveSmallIntegerField()

    class Meta:
        ordering = ['-year', '-month', 'category__name']
        constraints = [
            models.UniqueConstraint(
                fields=['user', 'category', 'month', 'year'],
                name='unique_budget_per_category_month',
            ),
        ]
