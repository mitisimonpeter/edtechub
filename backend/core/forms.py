from django import forms
from .models import BlogPost, ContactMessage
from urllib.parse import urlparse
from html import unescape
import bleach
from django.core.validators import FileExtensionValidator
from .uploads import validate_image_size
from .richtext import sanitize_body
from .widgets import BlogBodyWidget


class InlineImageUploadForm(forms.Form):
    image = forms.ImageField(validators=[FileExtensionValidator(['jpg', 'jpeg', 'png', 'webp']), validate_image_size])

    def clean_image(self):
        image = self.cleaned_data['image']
        width, height = image.image.size
        if width * height > 24_000_000:
            raise forms.ValidationError('Choose an image with fewer than 24 million pixels.')
        return image


class BlogPostAdminForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = '__all__'
        widgets = {'body': BlogBodyWidget(), 'body_format': forms.HiddenInput()}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['body_format'].required = False

    def clean_cover_image(self):
        image = self.cleaned_data.get('cover_image')
        if image and hasattr(image, 'image'):
            width, height = image.image.size
            if width * height > 24_000_000:
                raise forms.ValidationError('Choose an image with fewer than 24 million pixels.')
        return image

    def clean(self):
        cleaned = super().clean()
        cleaned['body_format'] = cleaned.get('body_format') or 'plain'
        if cleaned['body_format'] == 'html' and cleaned.get('body'):
            cleaned['body'] = sanitize_body(cleaned['body'])
            text = unescape(bleach.clean(cleaned['body'], tags=[], strip=True)).strip()
            if not text and '<img ' not in cleaned['body']:
                self.add_error('body', 'Write some article text or insert an image.')
        link = cleaned.get('cover_image_url') or ''
        if not cleaned.get('cover_image') and urlparse(link).hostname in ('drive.google.com', 'docs.google.com'):
            self.add_error('cover_image_url', 'This is a Google Drive viewing page. Upload the image above, or use a direct link to an image file.')
        return cleaned


class NewsletterSignupForm(forms.Form):
    email = forms.EmailField(max_length=254)


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'message')
        widgets = {
            'name': forms.TextInput(attrs={'autocomplete': 'name'}),
            'email': forms.EmailInput(attrs={'autocomplete': 'email'}),
            'message': forms.Textarea(attrs={'rows': 6}),
        }
