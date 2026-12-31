from django.test import TestCase
from django.urls import reverse
from django.utils.html import escape
from django.utils import timezone
from datetime import timedelta
from django.contrib.auth import get_user_model

from .models import BlogPost, ContactMessage, NewsletterSubscriber, SiteSetting
import json
import re
from xml.etree import ElementTree
from io import BytesIO
from tempfile import TemporaryDirectory
from django.test import override_settings
from django.core.files.uploadedfile import SimpleUploadedFile
from PIL import Image

from .forms import BlogPostAdminForm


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
        for name in ('home', 'about', 'solutions', 'blog', 'contact', 'privacy_policy'):
            with self.subTest(page=name):
                response = self.client.get(reverse(name))
                self.assertEqual(response.status_code, 200)
                self.assertContains(response, 'aria-label="Primary navigation"', count=1)
                self.assertContains(response, 'id="main-content"', count=1)
                self.assertContains(response, 'class="edtech-footer"', count=1)
                for link in ('about', 'solutions', 'blog', 'contact'):
                    self.assertContains(response, f'href="{reverse(link)}"')

    def test_products_redirects_to_solutions(self):
        self.assertRedirects(self.client.get(reverse('products')), reverse('solutions'), status_code=301)
        self.assertNotContains(self.client.get(reverse('home')), 'href="/products/"')
        self.assertNotContains(self.client.get(reverse('sitemap')), '<loc>https://edtechub.org/products/</loc>')

    def test_programmes_and_platforms_are_present_on_home_and_solutions(self):
        from .programmes import PROGRAMMES
        for name in ('home', 'solutions'):
            response = self.client.get(reverse(name))
            for programme in PROGRAMMES:
                self.assertContains(response, escape(programme['title']))
            for title in ('Technology for the Girl Child', 'School Institutional Needs and Digital Readiness Assessment', 'Teacher Ade', 'ED ClassMonitor', 'Gronera', 'EDSACCO'):
                self.assertContains(response, title)

    def test_contact_address_is_consistent(self):
        for name in ('home', 'contact'):
            response = self.client.get(reverse(name))
            for part in ('Namaliga West', 'Bombo Town Council', 'Katikamu South Constituency', 'Luweero District', 'Central Region'):
                self.assertContains(response, part)
            self.assertNotContains(response, 'Kampala')

    def test_programme_images_exist_and_carousel_is_available(self):
        from django.contrib.staticfiles import finders
        from .programmes import GALLERY
        for scene in GALLERY:
            self.assertIsNotNone(finders.find(f"core/images/programmes/{scene['image']}.webp"))
        response = self.client.get(reverse('home'))
        self.assertContains(response, 'aria-roledescription="slide"', count=len(GALLERY))
        self.assertContains(response, 'aria-label="Pause slideshow"')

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
        for name in ('home', 'about', 'solutions', 'blog', 'contact', 'privacy_policy'):
            response = self.client.get(reverse(name), {'utm_source': 'test'})
            html = response.content.decode()
            self.assertContains(response, f'<link rel="canonical" href="https://edtechub.org{reverse(name)}">')
            self.assertEqual(html.count('<meta name="description"'), 1)
            description = re.search(r'<meta name="description" content="([^"]+)"', html).group(1)
            descriptions.add(description)
            data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', html).group(1))
            self.assertEqual(data['@graph'][0]['@type'], 'Organization')
        self.assertEqual(len(descriptions), 6)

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
            response = self.client.get(reverse(name))
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response.url, 'https://classmonitor.edtechub.org/')


class BlogImageUploadTests(TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        media = override_settings(MEDIA_ROOT=directory.name, MEDIA_URL='/media/')
        media.enable()
        self.addCleanup(media.disable)
        self.data = {'title': 'Image article', 'slug': 'image-article', 'excerpt': 'An image.',
                     'body': 'Article text.', 'author': 'Edtech Hub Uganda', 'category': 'Company news',
                     'status': 'published', 'published_at': '2020-01-01 12:00:00'}

    def image(self):
        buffer = BytesIO()
        Image.new('RGB', (4, 4), color='teal').save(buffer, format='PNG')
        return SimpleUploadedFile('cover.png', buffer.getvalue(), content_type='image/png')

    def test_admin_accepts_upload_and_public_pages_prefer_it_over_link(self):
        user = get_user_model().objects.create_superuser('uploader', '', 'test-password')
        self.client.force_login(user)
        data = {**self.data, 'cover_image': self.image(),
                'cover_image_url': 'https://drive.google.com/file/d/example/view',
                'published_at_0': '2020-01-01', 'published_at_1': '12:00:00'}
        response = self.client.post(reverse('admin:core_blogpost_add'), data)
        self.assertEqual(response.status_code, 302)
        post = BlogPost.objects.get(slug='image-article')
        self.assertTrue(post.cover_image.storage.exists(post.cover_image.name))
        self.assertTrue(post.cover_image_src.startswith('/media/blog/'))
        for url in (reverse('blog'), post.get_absolute_url()):
            self.assertContains(self.client.get(url), f'src="{post.cover_image.url}"')
        self.assertContains(self.client.get(post.get_absolute_url()), 'https://edtechub.org' + post.cover_image.url)
        editor = self.client.get(reverse('admin:core_blogpost_change', args=[post.pk]))
        self.assertContains(editor, 'enctype="multipart/form-data"')

    def test_non_image_file_is_rejected(self):
        form = BlogPostAdminForm(self.data, {'cover_image': SimpleUploadedFile('fake.png', b'not an image', content_type='image/png')})
        self.assertFalse(form.is_valid())
        self.assertIn('cover_image', form.errors)

    def test_image_over_size_limit_is_rejected(self):
        content = self.image().read() + b'0' * (5 * 1024 * 1024)
        form = BlogPostAdminForm(self.data, {'cover_image': SimpleUploadedFile('large.png', content, content_type='image/png')})
        self.assertFalse(form.is_valid())
        self.assertIn('Choose an image smaller than 5 MB.', form.errors['cover_image'])

    def test_drive_view_link_without_upload_has_clear_error(self):
        form = BlogPostAdminForm({**self.data, 'cover_image_url': 'https://drive.google.com/file/d/example/view'})
        self.assertFalse(form.is_valid())
        self.assertIn('cover_image_url', form.errors)

    def test_direct_image_link_still_works(self):
        form = BlogPostAdminForm({**self.data, 'cover_image_url': 'https://example.com/cover.jpg'})
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save().cover_image_src, 'https://example.com/cover.jpg')


class RichTextBlogTests(TestCase):
    def setUp(self):
        folder = TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        storage = override_settings(MEDIA_ROOT=folder.name, MEDIA_URL='/media/')
        storage.enable()
        self.addCleanup(storage.disable)
        self.editor = get_user_model().objects.create_superuser('rich-editor', '', 'test-password')
        self.data = {'title': 'Formatted article', 'slug': 'formatted-article', 'excerpt': 'News.',
                     'body': '<h2>A heading</h2><p>Some <strong>bold</strong> words.</p>',
                     'body_format': 'html', 'author': 'Edtech Hub Uganda', 'category': 'Company news',
                     'status': 'published', 'published_at': '2020-01-01 12:00:00'}

    def test_formatted_body_renders_headings_bold_and_inline_images(self):
        form = BlogPostAdminForm({**self.data, 'body': self.data['body'] + '<p><img src="/media/blog/photo.png" alt="Classroom"></p><p>After the image.</p>'})
        self.assertTrue(form.is_valid(), form.errors)
        post = form.save()
        response = self.client.get(post.get_absolute_url())
        self.assertContains(response, '<h2>A heading</h2>', html=True)
        self.assertContains(response, '<strong>bold</strong>', html=True)
        self.assertContains(response, 'src="/media/blog/photo.png"')
        self.assertContains(response, 'After the image.')

    def test_existing_plain_text_is_preserved_and_escaped(self):
        post = BlogPost.objects.create(title='Legacy', slug='legacy', excerpt='News.', body='First paragraph.\n\n<h2>Literal text</h2>', status='published')
        response = self.client.get(post.get_absolute_url())
        self.assertContains(response, '<p>First paragraph.</p>', html=True)
        self.assertContains(response, '&lt;h2&gt;Literal text&lt;/h2&gt;')

    def test_rich_body_removes_scripts_event_handlers_and_dangerous_urls(self):
        post = BlogPost.objects.create(title='Safe', slug='safe', excerpt='News.', body_format='html',
            body='<p onclick="alert(1)">Text</p><script>alert(2)</script><img src="data:image/svg+xml,evil" onerror="alert(3)"><a href="javascript:alert(4)">Link</a>')
        rendered = str(post.rendered_body)
        for unsafe in ('<script', 'onclick', 'onerror', 'javascript:', 'data:image'):
            self.assertNotIn(unsafe, rendered)
        self.assertIn('<p>Text</p>', rendered)

    def test_uploaded_inline_image_is_stored_and_invalid_files_rejected(self):
        self.client.force_login(self.editor)
        url = reverse('admin:core_blogpost_upload_image')
        response = self.client.post(url, {'image': BlogImageUploadTests.image(self)})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(response.json()['url'].startswith('/media/blog/'))
        from django.core.files.storage import default_storage
        self.assertTrue(default_storage.exists(response.json()['url'].removeprefix('/media/')))
        response = self.client.post(url, {'image': SimpleUploadedFile('bad.png', b'not an image')})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(self.client.get(url).status_code, 405)

    def test_inline_upload_requires_blog_permissions_and_csrf(self):
        url = reverse('admin:core_blogpost_upload_image')
        self.assertEqual(self.client.post(url).status_code, 302)
        staff = get_user_model().objects.create_user('staff', is_staff=True)
        self.client.force_login(staff)
        self.assertEqual(self.client.post(url).status_code, 403)
        from django.test import Client
        protected = Client(enforce_csrf_checks=True)
        protected.force_login(self.editor)
        self.assertEqual(protected.post(url).status_code, 403)

    def test_admin_loads_self_hosted_visual_editor(self):
        self.client.force_login(self.editor)
        response = self.client.get(reverse('admin:core_blogpost_add'))
        self.assertContains(response, 'core/vendor/quill/quill.js')
        self.assertContains(response, 'class="blog-body-widget"')
        self.assertContains(response, 'name="body_format"')
        self.assertContains(response, reverse('admin:core_blogpost_upload_image'))
