# Edtech Hub Uganda — Website Foundation

Foundation scaffold for Edtech Hub Uganda: Django backend with a static HTML/CSS/JavaScript homepage served by Django and SQLite for development.

Folders:
- `backend/` — Django project and apps, homepage template, static assets
- `frontend/` — optional Next.js React app created earlier but not required for the Django homepage

To get started (developer machine):

Backend (Python):

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Frontend (Node):

```bash
cd frontend
npm install
npm run dev
```
