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
