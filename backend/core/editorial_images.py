"""Presentation-only derivatives for uploaded editorial covers; originals stay intact."""
from hashlib import sha256
from io import BytesIO
from PIL import Image, ImageOps
from django.core.files.base import ContentFile


def cover_sources(post):
    field = post.cover_image
    if not field:
        return {'src': post.cover_image_url, 'srcset': '', 'width': 600, 'height': 400}
    storage = field.storage
    key = sha256(field.name.encode()).hexdigest()[:20]
    try:
        widths = [size for size in (480, 768, 1024, 1536) if size <= field.width]
        if not widths:
            return {'src': field.url, 'srcset': '', 'width': field.width, 'height': field.height}
        paths = [f'blog/derived/{key}-{width}.webp' for width in widths]
        if not all(storage.exists(name) for name in paths):
            with storage.open(field.name, 'rb') as stream:
                original = ImageOps.exif_transpose(Image.open(stream)).convert('RGB')
                for width, name in zip(widths, paths):
                    if storage.exists(name):
                        continue
                    image = original.resize((width, round(width * original.height / original.width)), Image.Resampling.LANCZOS)
                    buffer = BytesIO()
                    image.save(buffer, 'WEBP', quality=84, method=6)
                    storage.save(name, ContentFile(buffer.getvalue()))
        with storage.open(paths[-1], 'rb') as stream:
            width, height = Image.open(stream).size
        return {'src': field.url, 'srcset': ', '.join(f'{storage.url(name)} {size}w' for name, size in zip(paths,widths)), 'width': width, 'height': height}
    except (OSError, ValueError, TypeError):
        return {'src': field.url, 'srcset': '', 'width': 600, 'height': 400}
