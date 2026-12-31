from django.urls import path
from django.views.generic import TemplateView
from .views import classmonitor, classmonitor_dashboard, classmonitor_login, health, home, about, products, solutions, subscribe
from .views import blog, blog_detail, contact, robots, sitemap, solution_detail

urlpatterns = [
    path('robots.txt', robots, name='robots'),
    path('sitemap.xml', sitemap, name='sitemap'),
    path('', home, name='home'),
    path('blog/', blog, name='blog'),
    path('blog/<slug:slug>/', blog_detail, name='blog_detail'),
    path('contact/', contact, name='contact'),
    path('privacy-policy/', TemplateView.as_view(template_name='core/privacy_policy.html'), name='privacy_policy'),
    path('about/', about, name='about'),
    path('solutions/', solutions, name='solutions'),
    path('solutions/<slug:slug>/', solution_detail, name='solution_detail'),
    path('products/', products, name='products'),
    path('products/ed-classmonitor/', classmonitor, name='classmonitor'),
    path('products/ed-classmonitor/login/', classmonitor_login, name='classmonitor_login'),
    path('products/ed-classmonitor/dashboard/', classmonitor_dashboard, name='classmonitor_dashboard'),
    path('subscribe/', subscribe, name='subscribe'),
    path('health/', health, name='health'),
]
