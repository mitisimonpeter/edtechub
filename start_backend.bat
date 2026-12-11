@echo off
cd /d "%~dp0backend"
echo Starting EDTECH Django backend at http://127.0.0.1:8000/
echo Keep this window open while using the site.
python manage.py runserver 127.0.0.1:8000
pause
