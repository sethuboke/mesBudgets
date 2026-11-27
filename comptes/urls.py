from django.contrib.auth import views as auth_views
from django.urls import path

from . import views


urlpatterns = [
    path('', views.home, name='home'),
    path('inscription/', views.register, name='register'),
    path('connexion/', auth_views.LoginView.as_view(template_name='comptes/login.html'), name='login'),
    path('deconnexion/', auth_views.LogoutView.as_view(), name='logout'),
    path('mot-de-passe/reinitialisation/', auth_views.PasswordResetView.as_view(
        template_name='comptes/password_reset.html',
        email_template_name='comptes/password_reset_email.txt',
        subject_template_name='comptes/password_reset_subject.txt',
    ), name='password_reset'),
    path('mot-de-passe/reinitialisation/envoye/', auth_views.PasswordResetDoneView.as_view(
        template_name='comptes/password_reset_done.html',
    ), name='password_reset_done'),
    path('mot-de-passe/reinitialisation/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(
        template_name='comptes/password_reset_confirm.html',
    ), name='password_reset_confirm'),
    path('mot-de-passe/reinitialisation/termine/', auth_views.PasswordResetCompleteView.as_view(
        template_name='comptes/password_reset_complete.html',
    ), name='password_reset_complete'),
]
