# hotel

Basic Django hotel system — deployment notes and security checklist.

Deployment (Render)

- Add the project to Render and connect a Git repo, or deploy manually.
- Set the environment variables shown in `.env.example` in Render's dashboard.
- Install add-on Postgres and copy the `DATABASE_URL` into Render env.
- Set the start command to: `gunicorn hotel_system.wsgi --log-file -`

Production checklist

- Ensure `DJANGO_SECRET_KEY` is set and `DJANGO_DEBUG=False`.
- Set `ALLOWED_HOSTS` to your Render domain (no `*` in production).
- Set `CSRF_TRUSTED_ORIGINS` to include your HTTPS origin (e.g., `https://your-app.onrender.com`).
- Run `python manage.py collectstatic` during deploy (Render can run build commands).

Local development

- Copy `.env.example` to `.env` and fill values for local testing.
- Use `pip install -r requirements.txt` and `python manage.py migrate`.
