import json

from django import template
from django.core.serializers.json import DjangoJSONEncoder
from django.utils.safestring import mark_safe

from core.models import SiteSetting
from core.seo import COMPANY_NAME, PAGES, SITE_URL

register = template.Library()


@register.inclusion_tag('core/seo_metadata.html', takes_context=True)
def seo_metadata(context):
    request = context['request']
    name = request.resolver_match.url_name
    post = context.get('post')
    title, description = PAGES.get(name, (COMPANY_NAME, 'Digital education and learning opportunities in Uganda.'))
    canonical = SITE_URL + request.path
    page = context.get('page_obj')
    if name == 'blog' and page and page.number > 1:
        canonical += f'?page={page.number}'
        title = f'Blog - Page {page.number} | {COMPANY_NAME}'
    image = SITE_URL + '/static/core/images/programmes/digital-learning.webp'
    organization = {
        '@type': 'Organization', '@id': SITE_URL + '/#organization',
        'name': COMPANY_NAME, 'url': SITE_URL + '/',
        'logo': SITE_URL + '/static/core/images/edtech-hub-logo.png',
        'email': 'info@edtechub.org', 'telephone': '+256787574464',
        'address': {'@type': 'PostalAddress', 'streetAddress': 'Namaliga West, Katikamu South Constituency', 'addressLocality': 'Bombo Town Council', 'addressRegion': 'Luweero District, Central Uganda', 'addressCountry': 'UG'},
    }
    graph = [organization]
    if post and name == 'blog_detail':
        title = f'{post.title} | {COMPANY_NAME}'
        description = post.excerpt
        cover = post.cover_image_src
        image = (SITE_URL + cover if cover.startswith('/') else cover) if cover else image
        graph.append({
            '@type': 'BlogPosting', '@id': canonical + '#article',
            'headline': post.title, 'description': description, 'image': [image],
            'datePublished': post.published_at, 'dateModified': post.updated_at,
            'author': {'@type': 'Organization' if post.author == COMPANY_NAME else 'Person', 'name': post.author},
            'publisher': {'@id': organization['@id']}, 'mainEntityOfPage': canonical,
        })
    else:
        graph.append({'@type': 'WebPage', '@id': canonical, 'url': canonical, 'name': title,
                      'description': description, 'publisher': {'@id': organization['@id']}})
    # Escape script delimiters before marking the serialized JSON safe for HTML.
    structured = json.dumps({'@context': 'https://schema.org', '@graph': graph}, cls=DjangoJSONEncoder)
    structured = structured.replace('<', '\\u003c').replace('>', '\\u003e').replace('&', '\\u0026')
    verification = SiteSetting.objects.filter(key='google_site_verification').values_list('value', flat=True).first()
    return {'seo_title': title, 'seo_description': description, 'canonical_url': canonical,
            'seo_image': image, 'seo_type': 'article' if post else 'website',
            'structured_data': mark_safe(structured), 'google_site_verification': verification}
