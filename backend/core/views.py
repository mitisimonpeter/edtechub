from django.contrib import messages
from django.shortcuts import get_object_or_404, render
from django.core.paginator import Paginator
from django.http import HttpResponse, JsonResponse
from django.shortcuts import redirect
from django.urls import reverse
from django.views.decorators.http import require_POST

from .forms import ContactForm, NewsletterSignupForm
from .models import BlogPost, NewsletterSubscriber
from .seo import PUBLIC_PAGES, SITE_URL
from .programmes import PROGRAMMES, GALLERY


def sitemap(request):
    entries = [{'location': SITE_URL + reverse(name)} for name in PUBLIC_PAGES]
    entries.extend({'location': SITE_URL + post.get_absolute_url(), 'lastmod': post.updated_at.isoformat()}
                   for post in BlogPost.objects.published().only('slug', 'updated_at'))
    return render(request, 'core/sitemap.xml', {'entries': entries}, content_type='application/xml')


def robots(request):
    return HttpResponse(
        'User-agent: *\nAllow: /\nDisallow: /admin/\nDisallow: /api/\n'
        'Disallow: /products/ed-classmonitor/login/\nDisallow: /products/ed-classmonitor/dashboard/\n'
        f'\nSitemap: {SITE_URL}/sitemap.xml\n', content_type='text/plain')


def home(request):
    return render(request, 'core/index.html', {'latest_posts': BlogPost.objects.published()[:3], 'programmes': PROGRAMMES, 'gallery': GALLERY})


def blog(request):
    page = Paginator(BlogPost.objects.published(), 9).get_page(request.GET.get('page'))
    return render(request, 'core/blog.html', {'page_obj': page})


def blog_detail(request, slug):
    post = get_object_or_404(BlogPost.objects.published(), slug=slug)
    return render(request, 'core/blog_detail.html', {'post': post})


def contact(request):
    programme = next((item for item in PROGRAMMES if item['slug'] == request.GET.get('programme')), None)
    initial = {'message': f"I would like to learn more about {programme['title']}.\n\n"} if programme else None
    form = ContactForm(request.POST if request.method == 'POST' else None, initial=initial)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Thank you. Your message has been received by Edtech Hub Uganda.')
        return redirect('contact')
    return render(request, 'core/contact.html', {'form': form})


def about(request):
    return render(request, 'core/about.html')


def solutions(request):
    return render(request, 'core/solutions.html', {'programmes': PROGRAMMES})


def products(request):
    return redirect('solutions', permanent=True)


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
