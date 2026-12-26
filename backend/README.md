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
**Add blog post**. Enter a title, URL slug, excerpt, and article body. Use plain
text with blank lines between paragraphs. An optional cover image URL and its
description can be added. Posts start as drafts; select **Published** and save
to make a post visible. A future publication date schedules it for later (the
admin displays dates in UTC). Keep a published slug unchanged to preserve links.
Published posts appear at `/blog/` and the newest three appear on the homepage.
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
