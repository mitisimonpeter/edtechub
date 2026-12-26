from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model

from .models import BlogPost, ContactMessage, NewsletterSubscriber, SiteSetting
import json
import re
from xml.etree import ElementTree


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


class CompanyPageTests(TestCase):
    def test_public_pages_share_navigation_and_footer(self):
        for name in ('home', 'about', 'solutions', 'products', 'blog', 'contact', 'privacy_policy'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'aria-label="Primary navigation"', count=1)
                self.assertContains(response, 'id="main-content"', count=1)
                self.assertContains(response, 'class="edtech-footer"', count=1)
                for link in ('about', 'solutions', 'products', 'blog', 'contact'):
                    self.assertContains(response, f'href="{reverse(link)}"')

    def test_contact_message_is_saved_and_refresh_does_not_resubmit(self):
        response = self.client.post(reverse('contact'), {
            'name': 'School team', 'email': 'school@example.com', 'message': 'We would like a pilot.'
        }, follow=True)
        self.assertRedirects(response, reverse('contact'))
        self.assertContains(response, 'Your message has been received')
        self.assertEqual(ContactMessage.objects.get().message, 'We would like a pilot.')
        self.client.get(reverse('contact'))
        self.assertEqual(ContactMessage.objects.count(), 1)

    def test_invalid_contact_message_is_not_saved(self):
        response = self.client.post(reverse('contact'), {'name': 'School', 'email': 'invalid', 'message': ''})
        self.assertContains(response, 'Enter a valid email address.')
        self.assertFalse(ContactMessage.objects.exists())


class BlogTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.published = BlogPost.objects.create(
            title='Learning together', slug='learning-together', excerpt='News from our team.',
            body='First paragraph.\n\nSecond paragraph. <script>alert(1)</script>',
            status=BlogPost.Status.PUBLISHED, published_at=timezone.now() - timedelta(days=1),
        )
        cls.draft = BlogPost.objects.create(
            title='Internal draft', slug='internal-draft', excerpt='Not public.', body='Draft body.'
        )
        cls.scheduled = BlogPost.objects.create(
            title='Future announcement', slug='future-announcement', excerpt='Not yet.', body='Future body.',
            status=BlogPost.Status.PUBLISHED, published_at=timezone.now() + timedelta(days=1),
        )

    def test_only_published_posts_appear_on_blog_and_home(self):
        for name in ('blog', 'home'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertContains(response, self.published.title)
                self.assertNotContains(response, self.draft.title)
                self.assertNotContains(response, self.scheduled.title)

    def test_article_renders_paragraphs_and_escapes_html(self):
        response = self.client.get(self.published.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, '<p>First paragraph.</p>', html=True)
        self.assertContains(response, '&lt;script&gt;alert(1)&lt;/script&gt;')
        self.assertNotContains(response, '<script>alert(1)</script>')

    def test_draft_scheduled_and_unknown_articles_return_404(self):
        for slug in (self.draft.slug, self.scheduled.slug, 'missing-post'):
            self.assertEqual(self.client.get(reverse('blog_detail', args=[slug])).status_code, 404)

    def test_blog_pagination_and_home_latest_posts(self):
        for number in range(10):
            BlogPost.objects.create(
                title=f'Update {number}', slug=f'update-{number}', excerpt='Team update.', body='News.',
                status=BlogPost.Status.PUBLISHED,
            )
        response = self.client.get(reverse('blog'))
        self.assertEqual(len(response.context['page_obj']), 9)
        self.assertContains(response, '?page=2')
        response = self.client.get(reverse('blog'), {'page': 2})
        self.assertEqual(len(response.context['page_obj']), 2)
        response = self.client.get(reverse('home'))
        self.assertEqual(len(response.context['latest_posts']), 3)
        self.assertNotContains(response, self.published.title)

    def test_empty_blog_has_helpful_message(self):
        BlogPost.objects.all().delete()
        response = self.client.get(reverse('blog'))
        self.assertContains(response, 'Check back for our first article.')

    def test_staff_can_add_and_publish_a_blog_post(self):
        admin_user = get_user_model().objects.create_superuser('editor', 'editor@example.com', 'test-password')
        self.client.force_login(admin_user)
        response = self.client.post(reverse('admin:core_blogpost_add'), {
            'title': 'New company update', 'slug': 'new-company-update', 'excerpt': 'Company news.',
            'body': 'Published through the admin.', 'author': 'Edtech Hub Uganda',
            'category': 'Company news', 'status': BlogPost.Status.PUBLISHED,
            'published_at_0': '2020-01-01', 'published_at_1': '12:00:00', '_save': 'Save',
        })
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(slug='new-company-update')
        self.assertContains(self.client.get(post.get_absolute_url()), 'Published through the admin.')

    def test_anonymous_users_cannot_access_blog_editor(self):
        response = self.client.get(reverse('admin:core_blogpost_add'))
        self.assertEqual(response.status_code, 302)
        self.assertIn('/admin/login/', response.url)


class SearchEngineTests(TestCase):
    def test_public_pages_have_canonical_unique_metadata_and_valid_json_ld(self):
        descriptions = set()
        for name in ('home', 'about', 'solutions', 'products', 'blog', 'contact', 'privacy_policy', 'classmonitor'):
            response = self.client.get(reverse(name), {'utm_source': 'test'})
            html = response.content.decode()
            self.assertContains(response, f'<link rel="canonical" href="https://edtechub.org{reverse(name)}">')
            self.assertEqual(html.count('<meta name="description"'), 1)
            description = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
            descriptions.add(description)
            data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html).group(1))
            self.assertEqual(data['@graph'][0]['@type'], 'Organization')
        self.assertEqual(len(descriptions), 8)

    def test_sitemap_is_xml_and_excludes_private_and_unpublished_pages(self):
        post = BlogPost.objects.create(title='Public news', slug='public-news', excerpt='News.', body='Article.', status='published')
        draft = BlogPost.objects.create(title='Draft', slug='draft-news', excerpt='Draft.', body='Draft.')
        scheduled = BlogPost.objects.create(title='Later', slug='later-news', excerpt='Later.', body='Later.', status='published', published_at=timezone.now() + timedelta(days=2))
        response = self.client.get(reverse('sitemap'))
        self.assertEqual(response['Content-Type'], 'application/xml')
        root = ElementTree.fromstring(response.content)
        urls = [item.text for item in root.findall('{*}url/{*}loc')]
        self.assertIn('https://edtechub.org' + post.get_absolute_url(), urls)
        self.assertNotIn('https://edtechub.org' + draft.get_absolute_url(), urls)
        self.assertNotIn('https://edtechub.org' + scheduled.get_absolute_url(), urls)
        self.assertFalse(any('/admin/' in url or '/login/' in url or '/dashboard/' in url for url in urls))
        post.status = 'draft'
        post.save()
        self.assertNotContains(self.client.get(reverse('sitemap')), post.get_absolute_url())

    def test_article_structured_data_escapes_script_delimiters(self):
        post = BlogPost.objects.create(title='A </script> title', slug='safe-json', excerpt='An "excerpt".', body='Article.', status='published')
        response = self.client.get(post.get_absolute_url())
        html = response.content.decode()
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html).group(1))
        article = data['@graph'][1]
        self.assertEqual(article['@type'], 'BlogPosting')
        self.assertEqual(article['headline'], post.title)
        self.assertIn('dateModified', article)

    def test_search_console_verification_is_configurable_and_escaped(self):
        SiteSetting.objects.create(key='google_site_verification', value='test-token"/><script>')
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'name="google-site-verification"')
        self.assertContains(response, 'test-token&quot;/&gt;&lt;script&gt;')

    def test_blog_pagination_has_its_own_canonical(self):
        for number in range(10):
            BlogPost.objects.create(title=f'News {number}', slug=f'news-{number}', excerpt='News.', body='Article.', status='published')
        response = self.client.get(reverse('blog'), {'page': 2, 'utm_source': 'test'})
        self.assertContains(response, 'rel="canonical" href="https://edtechub.org/blog/?page=2"')

    def test_robots_lists_sitemap_and_keeps_assets_crawlable(self):
        response = self.client.get(reverse('robots'))
        self.assertContains(response, 'Sitemap: https://edtechub.org/sitemap.xml')
        self.assertContains(response, 'Disallow: /admin/')
        self.assertNotContains(response, 'Disallow: /static/')
        for name in ('classmonitor_login', 'classmonitor_dashboard'):
            self.assertContains(self.client.get(reverse(name)), 'content="noindex, follow"')
