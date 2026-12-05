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

## Deploy to Vercel

1. Import this repository into Vercel. Keep the project root at the repository root; Vercel detects the Django `manage.py` application.
2. Add a PostgreSQL database through the Vercel Marketplace (for example, Neon) and make sure its `DATABASE_URL` is available to the project.
3. Generate a `SECRET_KEY` and add it as an environment variable. Set `DEBUG` to `false`.
4. Create a **public** Vercel Blob store and connect it to this Vercel project. The Blob SDK uses the store's environment credentials; do not put credentials in the repository.
5. To create the first admin user, add `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, and `DJANGO_SUPERUSER_PASSWORD` as **Production** environment variables. Keep the password secret.
6. Deploy the project. The Vercel build script runs database migrations and creates that admin user once; it does not change an existing user's password. Vercel serves collected static assets, while gallery and admin-uploaded images are stored in Blob.
7. Visit `https://<your-project>.vercel.app/admin/` to manage the site and photos.

The new PostgreSQL database starts empty, so add the site's admin-managed content
again after the first deployment.

Public photo uploads are limited to 4 MB to fit within Vercel Functions' request-body limit.
Uploads are open on Vercel Production for testing before the fest. Set
`PHOTO_UPLOADS_OPEN=false` in Vercel to close them until the event-time gate opens.

## Render alternative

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
