# College Fest - Django

## Local setup
```
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
- Site:  http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

Admin e ge Site settings (1ta row), Highlights, Artists, Ticket types, FAQs add koro.
Registrations admin e dekhte parba.

## Deploy to Render

1. Put only this Django project in a dedicated GitHub repository. Do not push its parent or home directory. Keep `render.yaml` at the repository root.
2. In Render, choose **New → Blueprint** and connect the repository.
3. Review the Blueprint resources and costs before applying. It creates a paid web service, PostgreSQL database, and persistent disk for uploaded photos.
4. Render builds static files, runs database migrations, and starts the Django app automatically.
5. After the first deploy, open the web service's Shell and run `python manage.py createsuperuser`.
6. Visit `https://<your-service>.onrender.com/admin/` to manage the site and uploaded photos.

The persistent disk stores uploaded gallery images at `/var/data/media`. The local
`.venv`, SQLite database, and media uploads are excluded from Git.
The production PostgreSQL database starts empty; re-enter admin-managed content
and re-upload any photos you want on the deployed site.
For this small gallery, Django serves images from the persistent disk; a high-traffic
gallery should move media delivery to an object-storage/CDN service.
