from pathlib import Path
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.utils import timezone


def blog_image_path(instance, filename):
    return f'blog/{timezone.now():%Y/%m}/{uuid4().hex}{Path(filename).suffix.lower()}'


def validate_image_size(image):
    if image.size > 5 * 1024 * 1024:
        raise ValidationError('Choose an image smaller than 5 MB.')
