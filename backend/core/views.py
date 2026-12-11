from django.contrib import messages
from django.shortcuts import render
from django.http import JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import NewsletterSignupForm
from .models import NewsletterSubscriber


def home(request):
    return render(request, 'core/index.html')


def about(request):
    return render(request, 'core/about.html')


def solutions(request):
    return render(request, 'core/solutions.html')


def products(request):
    return render(request, 'core/products.html')


def classmonitor(request):
    return render(request, 'core/classmonitor.html')


def classmonitor_login(request):
    return render(request, 'core/classmonitor_login.html')


def classmonitor_dashboard(request):
    return render(request, 'core/classmonitor_dashboard.html')


def health(request):
    return JsonResponse({'status': 'ok', 'service': 'Edtech Hub Uganda API'})


@require_POST
def subscribe(request):
    form = NewsletterSignupForm(request.POST)
    if form.is_valid():
        email = form.cleaned_data['email'].lower()
        NewsletterSubscriber.objects.get_or_create(email=email)
        messages.success(request, 'Thanks — your email has been saved for updates.')
    else:
        messages.error(request, 'Enter a valid email address to subscribe.')

    return redirect(f"{reverse('home')}#contact")
