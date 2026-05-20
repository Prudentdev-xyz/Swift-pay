"""
URL configuration for swiftpay project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.urls import path, include
from django.shortcuts import render

def landing(request):     return render(request, 'index.html')
def register(request):    return render(request, 'register.html')
def login_page(request):  return render(request, 'login.html')
def dashboard(request):   return render(request, 'dashboard.html')
def send(request):        return render(request, 'send.html')
def receive(request):     return render(request, 'receive.html')
def transactions(request):return render(request, 'transactions.html')

urlpatterns = [
    path('', landing),
    path('index.html', landing),  # add this too
    path('register.html', register),
    path('login.html', login_page),
    path('dashboard.html', dashboard),
    path('send.html', send),
    path('receive.html', receive),
    path('transactions.html', transactions),
    path('api/auth/', include('api.urls')),
    path('api/transactions/', include('api.urls')),
]