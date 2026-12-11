from django.urls import path
from django.views.generic import TemplateView
from .views import classmonitor, classmonitor_dashboard, classmonitor_login, health, home, about, products, solutions, subscribe

urlpatterns = [
    path('', home, name='home'),
    path('privacy-policy/', TemplateView.as_view(template_name='core/privacy_policy.html'), name='privacy_policy'),
    path('about/', about, name='about'),
    path('solutions/', solutions, name='solutions'),
    path('products/', products, name='products'),
    path('products/ed-classmonitor/', classmonitor, name='classmonitor'),
    path('products/ed-classmonitor/login/', classmonitor_login, name='classmonitor_login'),
    path('products/ed-classmonitor/dashboard/', classmonitor_dashboard, name='classmonitor_dashboard'),
    path('subscribe/', subscribe, name='subscribe'),
    path('health/', health, name='health'),
]
