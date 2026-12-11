from django.test import TestCase
from django.urls import reverse

from .models import NewsletterSubscriber


class NewsletterSignupTests(TestCase):
    def test_homepage_renders_with_subscribe_form(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'action="/subscribe/"')

    def test_signup_saves_email_once_and_confirms(self):
        response = self.client.post(
            reverse('subscribe'),
            {'email': 'Reader@Example.com'},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Thanks — your email has been saved for updates.')
        self.assertEqual(
            NewsletterSubscriber.objects.values_list('email', flat=True).get(),
            'reader@example.com',
        )

        self.client.post(reverse('subscribe'), {'email': 'reader@example.com'})
        self.assertEqual(NewsletterSubscriber.objects.count(), 1)

    def test_invalid_email_is_not_saved(self):
        response = self.client.post(
            reverse('subscribe'),
            {'email': 'not-an-email'},
            follow=True,
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Enter a valid email address to subscribe.')
        self.assertEqual(NewsletterSubscriber.objects.count(), 0)
