# Backend — Django

Run the backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://127.0.0.1:8000/ to view the HTML/CSS/JavaScript homepage served by Django.

API endpoints:
- `/api/site/` — site info
- `/api/contact/` — POST contact messages

Public pages now have separate addresses: `/`, `/about/`, `/solutions/`,
`/products/`, `/blog/`, and `/contact/`. Shared navigation and the footer live
in `core/templates/core/base.html`, `site_header.html`, and `site_footer.html`.

To publish company blogs, sign in at `/admin/`, open **Blog posts**, and choose
**Add blog post**. Enter a title, URL slug, excerpt, and article body. Use the
body toolbar for bold text, headings, lists, links, and inline images. To place
an image after a paragraph, start a new line, click the image toolbar button,
and choose a JPG, PNG, or WebP file up to 5 MB. Describe it when prompted, wait
for the upload to finish, then save the post. Existing plain-text articles are
preserved until edited and saved through the visual editor. The self-hosted
Quill 2.0.3 editor and BSD license are in `core/static/core/vendor/quill/`.
Formatted HTML is sanitized on save and display. Inline uploads require an
authenticated staff account with permission to add or change blog posts.
An optional cover image URL and its
description can be added. Posts start as drafts; select **Published** and save
to make a post visible. A future publication date schedules it for later (the
admin displays dates in UTC). Keep a published slug unchanged to preserve links.
Published posts appear at `/blog/` and the newest three appear on the homepage.
Use **Cover image > Choose file** to upload a JPG, PNG, or WebP image (up to
5 MB and 24 million pixels). Uploaded images take priority over external links.
Add image alternative text describing the picture. External links must point
directly to image files; Google Drive viewing-page links are not image files.
Uploaded files live in `MEDIA_ROOT` and must be retained during deployments.
On Namecheap, media is served by Apache from `/home/edteaiwv/public_html/media`
at `/media/`; production settings use that directory as `MEDIA_ROOT`.
Contact form submissions can be read under **Contact messages** in admin;
the form stores enquiries and does not send email notifications.

Deploying an update to the existing Django / Passenger host:

1. Back up the production database and pull the updated repository.
2. In the production Python environment, from the `backend` directory, run
   `python manage.py migrate` before restarting the application. This update
   adds the `core_blogpost` table and requires migration `0002_blogpost`.
3. Run `python manage.py collectstatic --noinput` using the host's existing
   production static-file settings, then restart the Python / Passenger app.
4. Check `/blog/`, `/contact/`, and `/admin/core/blogpost/` on edtechub.org.
   Create an admin account with `python manage.py createsuperuser` if needed.

The local `main` branch post-commit hook pushes to `origin/main`. A successful
push confirms the repository update; the host must also apply the database
migration and refresh static files for this feature to work.

Verify locally with `python manage.py test core` and
`python manage.py makemigrations --check --dry-run`.

Search engine setup:

- `/sitemap.xml` lists the public pages and published blog posts automatically.
  Drafts, scheduled articles, admin pages, and dashboard previews are excluded.
- `/robots.txt` advertises the sitemap and allows crawling of public assets.
- Public pages include canonical HTTPS URLs, unique descriptions, social sharing
  metadata, and Organization / BlogPosting structured data.
- Add `https://edtechub.org/` as a URL-prefix property in Google Search Console.
  Choose HTML tag verification. In Django admin, add a Site setting with key
  `google_site_verification` and value equal to the tag's `content` value only.
  Save, then click Verify in Search Console. Submit `sitemap.xml` under Sitemaps
  and request indexing of the homepage through URL Inspection.
- Google decides whether and when to index and rank the site. Publish useful,
  original articles about your actual programs and link to related site pages.

Existing Namecheap deployment uses the local SSH key
`~/.ssh/edtech_namecheap_login`, account `edteaiwv@66.29.153.196`, port `21098`.
The checkout is `/home/edteaiwv/repositories/edtechubwebsite` (its origin now
points to `mitisimonpeter/edtechub`). The running app is
`/home/edteaiwv/edtechub_backend`, with Python environment
`/home/edteaiwv/virtualenv/edtechub_backend/3.11/bin/activate`.
Back up code and the SQLite database, pull `main`, sync the changed app files,
run migrations and collectstatic in that environment, then touch the live app's
`tmp/restart.txt`. Preserve production settings, credentials, database, and media.
