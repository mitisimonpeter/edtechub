import json
import re
from django.test import TestCase
from django.urls import reverse
from django.contrib.staticfiles import finders
from .company import COMPANY
from .solution_catalogue import SOLUTIONS, CATEGORIES
from .models import SiteSetting


class RefinementTests(TestCase):
    def test_missing_editorial_file_does_not_break_page_rendering(self):
        from .models import BlogPost
        from .editorial_images import cover_sources
        post = BlogPost(title='Missing cover', cover_image='blog/missing-file.png')
        self.assertEqual(cover_sources(post)['srcset'], '')

    def test_editorial_derivatives_preserve_original_file_and_database_record(self):
        from tempfile import TemporaryDirectory
        from io import BytesIO
        from PIL import Image
        from django.test import override_settings
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import BlogPost
        from .editorial_images import cover_sources
        image = BytesIO()
        Image.new('RGB', (1600, 900), 'navy').save(image, 'PNG')
        original = image.getvalue()
        with TemporaryDirectory() as directory, override_settings(MEDIA_ROOT=directory):
            post = BlogPost.objects.create(title='Cover test', slug='cover-test', body='Article',
                cover_image=SimpleUploadedFile('cover.png', original, content_type='image/png'))
            name = post.cover_image.name
            sources = cover_sources(post)
            self.assertIn('480w', sources['srcset'])
            self.assertIn('1536w', sources['srcset'])
            self.assertEqual(post.cover_image.storage.open(name, 'rb').read(), original)
            post.refresh_from_db()
            self.assertEqual(post.cover_image.name, name)

    def test_catalogue_contains_all_required_solutions_with_concise_copy(self):
        required = {'teacher-ade', 'ed-classmonitor', 'sindra', 'tech-for-her',
                    'edtech-clubs', 'gronera', 'gronera-bridge', 'edsacco', 'it-managed-services',
                    'ai-machine-learning', 'technology-innovation', 'solar-classrooms',
                    'teacher-support', 'software-development', 'connectivity'}
        self.assertTrue(required.issubset({p['slug'] for p in SOLUTIONS}))
        self.assertEqual(len(CATEGORIES), 5)
        for item in SOLUTIONS:
            with self.subTest(solution=item['slug']):
                self.assertTrue(15 <= len(item['short'].split()) <= 30)
                self.assertTrue(25 <= len(item['description'].split()) <= 50)
                self.assertLessEqual(len(item['features']), 3)

    def test_home_cards_have_one_action_and_no_feature_lists(self):
        html = self.client.get(reverse('home')).content.decode()
        cards = re.findall(r'<article class="programme-card".*?</article>', html, re.S)
        self.assertEqual(len(cards), len(SOLUTIONS))
        for card in cards:
            self.assertNotIn('<ul>', card)
            self.assertEqual(card.count('<a '), 1)
            self.assertIn('srcset=', card)

    def test_each_detail_page_and_related_link_resolves(self):
        for item in SOLUTIONS:
            with self.subTest(solution=item['slug']):
                response = self.client.get(reverse('solution_detail', args=[item['slug']]))
                self.assertContains(response, item['title'])
                self.assertContains(response, f'https://edtechub.org/solutions/{item["slug"]}/')
                self.assertContains(response, COMPANY['alternative_phone'])
                self.assertContains(response, 'name="description"', count=1)
        self.assertEqual(self.client.get('/solutions/not-a-solution/').status_code, 404)

    def test_official_contacts_are_consistent_and_old_number_is_absent(self):
        for page in ('home', 'about', 'solutions', 'contact', 'privacy_policy', 'blog'):
            response = self.client.get(reverse(page))
            self.assertContains(response, COMPANY['name'])
            self.assertContains(response, COMPANY['alternative_phone_href'])
            self.assertContains(response, COMPANY['whatsapp_url'])
            self.assertNotContains(response, '+256742965767')
            self.assertNotContains(response, '+256 742 965 767')
            data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', response.content.decode()).group(1))
            self.assertEqual(data['@graph'][0]['name'], COMPANY['name'])
            self.assertEqual(data['@graph'][0]['contactPoint'][0]['telephone'], COMPANY['alternative_phone_href'])

    def test_site_api_contacts_cannot_be_overridden_by_stale_settings(self):
        SiteSetting.objects.create(key='alternative_phone', value='outdated')
        response = self.client.get('/api/site/')
        self.assertEqual(response.json()['alternative_phone'], COMPANY['alternative_phone'])
        self.assertEqual(SiteSetting.objects.get(key='alternative_phone').value, 'outdated')

    def test_only_first_hero_image_has_a_network_source_on_initial_render(self):
        html = self.client.get(reverse('home')).content.decode()
        hero = html.split('<section class="hub-hero"', 1)[1].split('</section>', 1)[0]
        self.assertEqual(len(re.findall(r'<img src=', hero)), 1)
        from .programmes import GALLERY
        self.assertEqual(hero.count('<img data-src='), len(GALLERY) - 1)
        self.assertIn('fetchpriority="high"', hero)

    def test_responsive_variants_and_verified_screenshots_exist(self):
        for item in SOLUTIONS:
            folder = 'screenshots' if item.get('screenshot') else 'programmes'
            name = item['slug'] if item.get('screenshot') else item['image']
            for width in (480, 768, 1024, 1536):
                self.assertIsNotNone(finders.find(f'core/images/{folder}/{name}-{width}.webp'))

    def test_unverified_platforms_use_enquiries_and_bridge_stays_independent(self):
        for slug in ('gronera', 'edsacco', 'gronera-bridge'):
            response = self.client.get(reverse('solution_detail', args=[slug]))
            self.assertNotContains(response, '>Explore platform')
            self.assertContains(response, f'/contact/?programme={slug}')
        self.assertContains(self.client.get('/solutions/gronera-bridge/'), 'bulk SMS')

    def test_sitemap_includes_all_details_and_legacy_page_redirects(self):
        response = self.client.get(reverse('sitemap'))
        for item in SOLUTIONS:
            self.assertContains(response, f'/solutions/{item["slug"]}/')
        self.assertRedirects(self.client.get(reverse('classmonitor')), '/solutions/ed-classmonitor/', status_code=301)

    def test_homepage_programme_and_hero_visuals_are_distinct(self):
        from .programmes import GALLERY
        from hashlib import sha256
        assets = [finders.find('core/images/programmes/' + scene['image'] + '-480.webp') for scene in GALLERY]
        for item in SOLUTIONS:
            folder = 'screenshots' if item.get('screenshot') else 'programmes'
            name = item['slug'] if item.get('screenshot') else item['image']
            assets.append(finders.find('core/images/' + folder + '/' + name + '-480.webp'))
        hashes = [sha256(open(path, 'rb').read()).hexdigest() for path in assets]
        self.assertEqual(len(hashes), len(set(hashes)))

    def test_removed_fellowship_is_not_promoted_and_old_link_redirects(self):
        self.assertNotContains(self.client.get('/solutions/'), 'HerTech Fellowship')
        self.assertNotContains(self.client.get('/'), 'HerTech Fellowship')
        self.assertRedirects(self.client.get('/solutions/hertech-fellowship/'), '/solutions/', status_code=301)
