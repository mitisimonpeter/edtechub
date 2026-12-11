import os
import sys
from pathlib import Path

# Resolve the actual project root explicitly to avoid recursive import/path issues
project_home = str(Path(__file__).resolve().parent)
if project_home not in sys.path:
    sys.path.insert(0, project_home)

# Keep the working directory aligned with the app root for Passenger/cPanel
os.chdir(project_home)

# Ensure the settings module is set for Passenger / cPanel
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'edtechhub.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
