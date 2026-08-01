# WorldLink Security Systems Website Starter

A clean Django starter for the WorldLink company website. It uses semantic HTML, custom CSS, small vanilla JavaScript, reusable templates, Django admin and database-driven services, projects, software products and enquiries.

## 1. Create and activate a virtual environment

### Windows PowerShell

```powershell
py -m venv venv
venv\Scripts\Activate.ps1
```

### Linux / macOS

```bash
python3 -m venv venv
source venv/bin/activate
```

## 2. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 3. Create database tables

```bash
python manage.py makemigrations
python manage.py migrate
```

## 4. Create the administrator

```bash
python manage.py createsuperuser
```

## 5. Run the website

```bash
python manage.py runserver
```

Open:

- Website: http://127.0.0.1:8000/
- Admin: http://127.0.0.1:8000/admin/

## First admin setup

1. Open **Site settings** and confirm company contact details.
2. Add service categories and services.
3. Add WorldLink software products.
4. Add real completed projects with photographs.
5. Review enquiries submitted through the contact form.

## Important production tasks

- Replace the development secret key.
- Set `DJANGO_DEBUG=False`.
- Add the production domain to `DJANGO_ALLOWED_HOSTS`.
- Configure PostgreSQL, Gunicorn, Nginx and SSL.
- Configure backups for the database and uploaded media.
- Review the starter privacy-policy wording before launch.

## Version 2 content seeder

This version includes a reusable Django management command that creates or updates:

- WorldLink site settings
- 6 product categories
- 6 complete software products
- Product target customers, features, benefits and deployment options
- 6 service categories
- 16 complete services
- Service inclusions, benefits, industries and delivery process

The command is safe to run more than once. It updates records by slug and rebuilds their structured content points instead of creating duplicates.

After installing dependencies, run:

```powershell
python manage.py makemigrations products services
python manage.py migrate
python manage.py seed_worldlink
```

Or run each section separately:

```powershell
python manage.py seed_worldlink --only site
python manage.py seed_worldlink --only products
python manage.py seed_worldlink --only services
```

Images are intentionally not seeded. Upload the real WorldLink logos, screenshots and installation photographs from Django admin.
