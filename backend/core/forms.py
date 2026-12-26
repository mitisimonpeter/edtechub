from django import forms
from .models import BlogPost, ContactMessage
from urllib.parse import urlparse


class BlogPostAdminForm(forms.ModelForm):
    class Meta:
        model = BlogPost
        fields = '__all__'

    def clean_cover_image(self):
        image = self.cleaned_data.get('cover_image')
        if image and hasattr(image, 'image'):
            width, height = image.image.size
            if width * height > 24_000_000:
                raise forms.ValidationError('Choose an image with fewer than 24 million pixels.')
        return image

    def clean(self):
        cleaned = super().clean()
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
        widgets = {'message': forms.Textarea(attrs={'rows': 6})}
