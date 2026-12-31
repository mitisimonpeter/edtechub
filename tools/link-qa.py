"""Validate rendered internal links without submitting forms or contacting people."""
import os
import sys
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

root=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(root/'backend'),str(root/'tmp')]
os.environ['DJANGO_SETTINGS_MODULE']='qa_settings'
import django
django.setup()
from django.test import Client
from django.contrib.staticfiles import finders
from core.seo import PUBLIC_PAGES
from core.solution_catalogue import SOLUTIONS
from core.models import BlogPost
from django.urls import reverse

class Links(HTMLParser):
    def __init__(self):
        super().__init__();self.links=[];self.ids=set()
    def handle_starttag(self,tag,attributes):
        values=dict(attributes)
        if tag=='a' and values.get('href'):self.links.append(values['href'])
        if values.get('id'):self.ids.add(values['id'])

client=Client()
pages=[reverse(name) for name in PUBLIC_PAGES]+[reverse('solution_detail',args=[s['slug']]) for s in SOLUTIONS]
pages += [post.get_absolute_url() for post in BlogPost.objects.published()]
cache={};failures=[];checked=set();contacts=set();external=set()
def document(url):
    if url not in cache:
        response=client.get(url)
        parser=Links();parser.feed(response.content.decode('utf-8'))
        cache[url]=(response.status_code,parser)
    return cache[url]

for page in pages:
    status,parsed=document(page)
    if status!=200:failures.append([page,status])
    for href in parsed.links:
        if href.startswith(('tel:','mailto:','https://wa.me/')):
            contacts.add(href);continue
        absolute=urljoin('https://edtechub.org'+page,href);url=urlsplit(absolute)
        if url.hostname!='edtechub.org':external.add(absolute);continue
        if url.path.startswith('/static/'):
            if not finders.find(url.path.removeprefix('/static/')):failures.append([page,href,'missing static asset'])
            continue
        checked.add(absolute)
        code,target=document(url.path)
        if code!=200:failures.append([page,href,code])
        if url.fragment and url.fragment not in target.ids:failures.append([page,href,'missing anchor'])

result={'pages':len(pages),'unique_internal_links':len(checked),'contact_links':sorted(contacts),'external_links':sorted(external),'failures':failures}
(root/'output/qa/link-results.json').write_text(json.dumps(result,indent=2))
print(json.dumps(result,indent=2))
if failures:raise SystemExit(1)
