from django.contrib.auth import login
from django.shortcuts import redirect, render

from finances.models import Category
from .forms import RegistrationForm


DEFAULT_CATEGORIES = [
    ('Alimentation', Category.Type.EXPENSE, '#ef4444'),
    ('Transport', Category.Type.EXPENSE, '#f97316'),
    ('Logement', Category.Type.EXPENSE, '#8b5cf6'),
    ('Santé', Category.Type.EXPENSE, '#ec4899'),
    ('Loisirs', Category.Type.EXPENSE, '#14b8a6'),
    ('Salaire', Category.Type.INCOME, '#22c55e'),
    ('Autres recettes', Category.Type.INCOME, '#3b82f6'),
]


def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'home.html')


def register(request):
    if request.user.is_authenticated:
        return redirect('dashboard')

    if request.method == 'POST':
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            Category.objects.bulk_create([
                Category(user=user, name=name, type=category_type, color=color)
                for name, category_type, color in DEFAULT_CATEGORIES
            ])
            login(request, user)
            return redirect('dashboard')
    else:
        form = RegistrationForm()
    return render(request, 'comptes/register.html', {'form': form})
