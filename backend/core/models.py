from django.db import models
from django.urls import reverse
from django.utils import timezone
from django.core.validators import FileExtensionValidator
from .uploads import blog_image_path, validate_image_size
from django.utils.html import linebreaks
from django.utils.safestring import mark_safe
from .richtext import sanitize_body


class ContactMessage(models.Model):
    name = models.CharField(max_length=200)
    email = models.EmailField()
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} <{self.email}>"


class NewsletterSubscriber(models.Model):
    email = models.EmailField(max_length=254, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email


class SiteSetting(models.Model):
    key = models.CharField(max_length=100, unique=True)
    value = models.TextField(blank=True)

    def __str__(self):
        return self.key


class BlogPostQuerySet(models.QuerySet):
    def published(self):
        return self.filter(status='published', published_at__lte=timezone.now())


class BlogPost(models.Model):
    class Status(models.TextChoices):
        DRAFT = 'draft', 'Draft'
        PUBLISHED = 'published', 'Published'

    title = models.CharField(max_length=200)
    slug = models.SlugField(max_length=220, unique=True, help_text='Unique address for this post. Keep it unchanged after publishing.')
    excerpt = models.TextField(max_length=350, help_text='A short introduction shown on the blog page.')
    body = models.TextField(help_text='Format your article and insert images with the editor toolbar.')
    body_format = models.CharField(max_length=10, choices=[('plain', 'Plain text'), ('html', 'Formatted text')], default='plain')
    author = models.CharField(max_length=150, default='Edtech Hub Uganda')
    category = models.CharField(max_length=80, default='Company news')
    cover_image = models.ImageField(upload_to=blog_image_path, blank=True,
        validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']), validate_image_size],
        help_text='Upload a JPG, PNG, or WebP image, up to 5 MB. Takes priority over the image link.')
    cover_image_url = models.URLField(blank=True, help_text='Optional direct HTTPS image URL. Google Drive viewing pages cannot be used as image links.')
    cover_image_alt = models.CharField(max_length=200, blank=True)
    status = models.CharField(max_length=10, choices=Status.choices, default=Status.DRAFT)
    published_at = models.DateTimeField(default=timezone.now, help_text='A future date schedules a published post for later.')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    objects = BlogPostQuerySet.as_manager()

    class Meta:
        ordering = ['-published_at', '-pk']
        indexes = [models.Index(fields=['status', 'published_at'])]

    def __str__(self):
        return self.title

    def get_absolute_url(self):
        return reverse('blog_detail', kwargs={'slug': self.slug})

    @property
    def cover_image_src(self):
        return self.cover_image.url if self.cover_image else self.cover_image_url

    @property
    def rendered_body(self):
        if self.body_format == 'html':
            return mark_safe(sanitize_body(self.body))
        return mark_safe(linebreaks(self.body, autoescape=True))
