from django.urls import path
from . import views

urlpatterns = [
    path('register/', views.register, name='register'),
    path('login/', views.login_user, name='login'),
    path('account/', views.get_account, name='account'),
    path('send/', views.send_money, name='send'),
    path('history/', views.get_history, name='history'),
    path('verify-account/', views.verify_account, name='verify-account'),
]