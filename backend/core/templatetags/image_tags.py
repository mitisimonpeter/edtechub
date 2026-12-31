"""Responsive, locally hosted images with explicit dimensions and stable markup."""
from django import template
from django.templatetags.static import static
from django.utils.html import format_html

register = template.Library()


@register.inclusion_tag('core/editorial_image.html')
def editorial_image(post, css='', loading='lazy', sizes='(max-width: 700px) 100vw, 400px'):
    from core.editorial_images import cover_sources
    return dict(cover_sources(post), alt=post.cover_image_alt, css=css, loading=loading, sizes=sizes)


@register.simple_tag
def responsive_image(name, alt, sizes='(max-width: 600px) 100vw, 50vw', loading='lazy', priority='auto', deferred=False, kind='photo', css=''):
    folder = 'screenshots' if kind == 'screenshot' else 'programmes'
    base = f'core/images/{folder}/{name}'
    widths = (480, 768, 1024, 1536)
    srcset = ', '.join(f'{static(base + "-" + str(width) + ".webp")} {width}w' for width in widths)
    source = 'data-src' if deferred else 'src'
    sources = 'data-srcset' if deferred else 'srcset'
    height = (810 if name == 'ed-classmonitor' else 1000) if kind == 'screenshot' else 1024
    width = 1440 if kind == 'screenshot' else 1536
    return format_html(
        '<img {}="{}" {}="{}" sizes="{}" alt="{}" width="{}" height="{}" loading="{}" fetchpriority="{}" decoding="async" class="{}">',
        source, static(base + '-768.webp'), sources, srcset, sizes, alt, width, height, loading, priority, css,
    )
