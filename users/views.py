# users/views.py

from django.contrib.auth.views import LoginView as DjangoLoginView
from django.views.generic.edit import CreateView
from django.contrib.messages.views import SuccessMessageMixin
from django.urls import reverse_lazy
from django.contrib.auth.decorators import login_required
from django.shortcuts import render

from .forms import RegisterForm


class LoginView(DjangoLoginView):
    template_name = 'users/login.html'
    redirect_authenticated_user = False
    #success_url = reverse_lazy('home') 

class RegisterView(SuccessMessageMixin, CreateView):
    form_class = RegisterForm
    template_name = 'users/register.html'
    success_url = reverse_lazy('users:login')     # после регистрации → на логин
    success_message = "Регистрация прошла успешно! Теперь вы можете войти."
def custom_logout(request):
    logout(request)
    return request('login')

@login_required
def home(request):
    return render(request, 'home.html')     # лучше создать users/templates/users/home.html