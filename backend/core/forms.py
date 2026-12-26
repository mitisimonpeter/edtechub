from django import forms
from .models import ContactMessage


class NewsletterSignupForm(forms.Form):
    email = forms.EmailField(max_length=254)


class ContactForm(forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ('name', 'email', 'message')
        widgets = {'message': forms.Textarea(attrs={'rows': 6})}
