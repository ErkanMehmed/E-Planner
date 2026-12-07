# E-Planner Events: Local Events and Meetups Planner

A Django web application where organizers publish events at venues in E-Planner, and attendees find them, book a place and review them after they have taken place.

- **Live site:** https://e-planner-oxqx.onrender.com/
- **Repository:** https://github.com/ErkanMehmed/E-Planner
> The live site runs on a free hosting plan and goes to sleep after 15 minutes without traffic. The first request after a pause can take about a minute to load. See [Hosting limits](#hosting-limits-on-the-free-plan).

## Table of contents

1. [Features](#features)
2. [Tech stack](#tech-stack)
3. [Project structure](#project-structure)
4. [Data model](#data-model)
5. [Roles and permissions](#roles-and-permissions)
6. [Run it locally](#run-it-locally)
7. [Environment variables](#environment-variables)
8. [Background tasks with Celery](#background-tasks-with-celery)
9. [REST API](#rest-api)
10. [Tests](#tests)
11. [Deployment](#deployment)
12. [Security](#security)
13. [Hosting limits on the free plan](#hosting-limits-on-the-free-plan)
14. [Demo accounts](#demo-accounts)

## Features

**Anyone (public section)**
- Browse upcoming events with search, category filter, sorting and pagination.
- Open an event page with its venue, categories, free places and reviews.
- Browse venues and see the events held at each one.
- Read the reviews of an event, with the average rating.
- Read the public JSON API of upcoming events.

**Any registered user**
- Register by choosing a role, sign in and sign out.
- Edit a profile (name, city, phone, nickname, birth date, avatar). Username and email are shown read-only.
- Delete the account after a confirmation page.

**Attendees**
- Book a place at an event. The booking rules (event open, not full, not booked twice) are checked in one place and are safe against two people taking the last place at once.
- See upcoming and past bookings, and cancel a booking after a confirmation page.
- Write, edit and delete a review of an event they attended, once it has ended. Each attendee can review an event once.
- Receive a booking confirmation email.

**Organizers**
- Create, edit and delete their own venues and events.
- See a list of their events and the attendees of each one.
- Attendees receive a reminder email about 24 hours before an event, sent by a background task.

**Site-wide**
- Responsive layout with Bootstrap 5 and a custom stylesheet.
- Navigation and footer on every page, with links that change for anonymous and signed-in users.
- Custom 404, 403 and 500 pages.
- Custom template filters and tags: `has_group`, `stars`, `duration` and `url_replace`.

## Tech stack

| Area | Technology |
|---|---|
| Language | Python 3.14 |
| Framework | Django 6.1 with class-based views |
| API | Django REST Framework |
| Database | PostgreSQL (Neon in production) |
| Background jobs | Celery with Redis as the broker |
| Front end | Django templates, Bootstrap 5, custom CSS |
| Static files | WhiteNoise |
| Web server | Gunicorn |
| Hosting | Render (web service) and Neon (database) |

## Project structure

```
E_Planner/                      folder that contains manage.py
├── manage.py
├── requirements.txt
├── .env.example                sample configuration (copy it to .env)
├── E_Planner/                  project package: settings, urls, wsgi, celery
├── accounts/                   custom user, profile, registration, login, profile pages
├── venues/                     venues and their CRUD pages
├── events/                     categories, events, booking rule, REST API, Celery tasks
├── registrations/              bookings: my bookings, cancel booking, attendee list
├── reviews/                    reviews of finished events
├── common/                     shared code: mixins, validators, template tags,
│                               home page, management command setup_groups
├── templates/                  base layout, partials and the pages of every app
└── static/                     site.css
```

| App | Responsibility |
|---|---|
| `accounts` | `AppUser` (extends Django's user), `UserProfile`, authentication views and forms |
| `venues` | `Venue` model, forms, views and admin |
| `events` | `Category` and `Event` models, `Event.book()`, forms, views, DRF serializers and API views, Celery tasks |
| `registrations` | `Booking` model and the attendee-side views |
| `reviews` | `Review` model, form and views |
| `common` | `OwnerRequiredMixin`, validators, upload helper, template tags, home view, `setup_groups` command |

## Data model

| Model | App | Purpose |
|---|---|---|
| `AppUser` | accounts | Extends `AbstractUser`; the email is unique and stored in lower case |
| `UserProfile` | accounts | One-to-one with the user; created automatically by a signal |
| `Venue` | venues | Name, city, address, capacity, description, image, creator |
| `Category` | events | Event category with a unique name |
| `Event` | events | Title, description, start and end, capacity, status, image, venue, organizer |
| `Booking` | registrations | A user's place at an event (unique per user and event) |
| `Review` | reviews | Rating from 1 to 5 and a comment, unique per author and event |

Relationships:

- **Many-to-one:** `Event` to `Venue` (protected from deletion), `Event` to organizer, `Booking` to user, `Booking` to `Event`, `Review` to author, `Review` to `Event`, `Venue` to creator.
- **Many-to-many:** `Event` and `Category`; `Event` and users through `Booking`.
- **One-to-one:** `AppUser` and `UserProfile`.

Database-level rules: end after start for events, one booking per user and event, one review per author and event, and a rating between 1 and 5.

## Roles and permissions

Two groups are created by the `setup_groups` command, each with its own permissions.

| Group | Permissions |
|---|---|
| **Organizers** | add, change and delete events; add, change and delete venues |
| **Attendees** | add and delete bookings; add, change and delete reviews |

The role is chosen at registration. Editing and deleting is limited to the owner of the object (`OwnerRequiredMixin`), so changing the number in a URL returns a 403 page.

## Run it locally

**Requirements:** Python 3.12 or newer (developed on 3.14), PostgreSQL, and Git. Redis is optional, see [Celery](#background-tasks-with-celery).

1. Clone the repository and open the folder that contains `manage.py`:

   ```bash
   git clone https://github.com/YOUR-USERNAME/YOUR-REPOSITORY.git
   cd YOUR-REPOSITORY/E_Planner
   ```

2. Create and activate a virtual environment:

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # macOS and Linux
   ```

3. Install the dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create your configuration file from the sample, then edit it (see the [variables table](#environment-variables)):

   ```bash
   copy .env.example .env          # Windows
   cp .env.example .env            # macOS and Linux
   ```

   Generate a secret key and paste it into `SECRET_KEY`:

   ```bash
   python -c "from django.core.management.utils import get_random_secret_key; print(get_random_secret_key())"
   ```

5. Create an empty PostgreSQL database (for example `eplanner`) and put its name, user and password in `.env` (`DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT`).

6. Create the tables:

   ```bash
   python manage.py migrate
   ```

7. Create the two user groups with their permissions. Run this again after every fresh `migrate` on a new database:

   ```bash
   python manage.py setup_groups
   ```

8. Create an admin account:

   ```bash
   python manage.py createsuperuser
   ```

9. Start the server and open http://127.0.0.1:8000/

   ```bash
   python manage.py runserver
   ```

10. Sign in at http://127.0.0.1:8000/admin/ and add some **Categories** under *Events*, because an event needs at least one.

In development, emails are printed in the terminal, and uploaded images are stored in the `media/` folder.

## Environment variables

Everything that changes between machines, and every secret, is read from environment variables (locally from the `.env` file). **No secret is stored in the code.** `.env` is ignored by Git, and `.env.example` shows the expected names.

| Variable | Required | Example | Purpose |
|---|---|---|---|
| `SECRET_KEY` | yes | generated key | Django secret key |
| `DEBUG` | no (default `False`) | `True` | Debug mode, use `True` only locally |
| `ALLOWED_HOSTS` | no | `127.0.0.1,localhost` | Comma-separated host names |
| `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` | locally | `eplanner`, `postgres`, ..., `localhost`, `5432` | PostgreSQL connection for local development |
| `DATABASE_URL` | in production | `postgresql://user:pass@host/db?sslmode=require` | Full database address; when set, it replaces the `DB_*` values |
| `CELERY_BROKER_URL` | for a real worker | `redis://localhost:6379/0` | Redis address |
| `CELERY_TASK_ALWAYS_EAGER` | no (default `true`) | `true` | `true` runs tasks immediately inside the request, with no Redis needed |
| `EMAIL_BACKEND` | no | `django.core.mail.backends.console.EmailBackend` | Where emails go; the default prints them in the terminal |
| `DEFAULT_FROM_EMAIL` | no | `events@example.com` | Sender address |
| `SITE_URL` | no | `http://127.0.0.1:8000` | Used to build links inside emails |
| `CSRF_TRUSTED_ORIGINS` | no | `https://my-site.onrender.com` | Extra trusted origins; the Render address is added automatically |

Only on the hosting platform:

| Variable | Purpose |
|---|---|
| `PYTHON_VERSION` | Python version used by Render |
| `RENDER_EXTERNAL_HOSTNAME` | Set by Render itself; added to `ALLOWED_HOSTS` and the trusted origins |
| `DJANGO_SUPERUSER_USERNAME`, `DJANGO_SUPERUSER_EMAIL`, `DJANGO_SUPERUSER_PASSWORD` | Used by the build command to create the admin account |

## Background tasks with Celery

Three tasks live in `events/tasks.py`:

| Task | When | What it does |
|---|---|---|
| `send_event_reminders` | every 30 minutes (Celery Beat) | Emails each attendee of open events starting within 24 hours, one message per person, and marks the event so nobody gets two reminders |
| `close_finished_events` | every hour (Celery Beat) | Sets the status of open events that have ended to *closed* |
| `send_booking_confirmation` | after a booking is saved | Emails the attendee a confirmation; retried with a growing delay if sending fails |

By default `CELERY_TASK_ALWAYS_EAGER` is `true`, so the project runs without Redis: tasks execute immediately inside the request and emails appear in the terminal. To use a real worker:

1. Start Redis (for example `docker run -p 6379:6379 redis`).
2. Set `CELERY_TASK_ALWAYS_EAGER=false` in `.env`.
3. In two more terminals:

   ```bash
   celery -A E_Planner worker -l info -P solo
   celery -A E_Planner beat -l info
   ```

   (`-P solo` is needed on Windows.)

## REST API

Built with Django REST Framework (serializers, API views and permission classes).

| Method and address | Access | Description |
|---|---|---|
| `GET /api/events/` | Public | Paginated list of upcoming events, with venue, categories, organizer, number of attendees and free places |
| `POST /api/events/<id>/register/` | Signed-in attendees only | Books a place for the current user |

Responses of the booking endpoint:

| Status | Meaning |
|---|---|
| `201` | Booked |
| `200` | The user already has a booking |
| `409` | The event is full |
| `403` | Not signed in, or not in the *Attendees* group |
| `404` | The event does not exist or is not upcoming |

The API uses the normal session login, so the easiest way to try the booking endpoint is to sign in on the site and open `/api/events/<id>/register/` in the browser, where DRF's browsable API provides a POST button and sends the CSRF token for you.

## Tests

```bash
python manage.py test
```

Run one app with `python manage.py test events`, or add `-v 2` to see each test name. The tests cover models and validators, forms, permissions and ownership on views, the booking rules, the REST API, the Celery tasks (using Django's in-memory mailbox) and the template tags.

## Deployment

The live site runs on **Render** (web service) with a **Neon** PostgreSQL database.

1. **Neon:** create a project and copy its direct connection string (connection pooling off).
2. **Render:** create a *Web Service* from the GitHub repository.

   | Setting | Value |
   |---|---|
   | Language | Python 3 |
   | Root Directory | the folder that contains `manage.py` |
   | Build Command | `pip install -r requirements.txt && python manage.py collectstatic --no-input && python manage.py migrate && python manage.py setup_groups && (python manage.py createsuperuser --no-input \|\| true)` |
   | Start Command | `gunicorn E_Planner.wsgi:application` |
   | Instance type | Free |

3. **Environment variables** on Render: `PYTHON_VERSION`, `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `SITE_URL`, `CELERY_TASK_ALWAYS_EAGER`, `EMAIL_BACKEND`, `DEFAULT_FROM_EMAIL`, and the three `DJANGO_SUPERUSER_*` values.
4. Every push to the main branch deploys automatically, so the live site always matches the repository.

Static files are served by WhiteNoise. The build command runs the migrations, creates the groups with their permissions and creates the admin account, because the free plan offers no shell.

## Security

- **Secrets and settings** come from environment variables. The `.env` file is not committed.
- **CSRF protection** on every form (`{% csrf_token %}`) and on the session-authenticated API.
- **XSS:** Django's template auto-escaping is on; no user input is marked as safe.
- **SQL injection:** all database access goes through the Django ORM.
- **Parameter tampering:** sort and filter values from the address bar are checked against fixed lists, and the role chosen at registration can only be one of two values. Editing or deleting another user's venue, event, review, booking or profile returns a 403 page.
- **Permissions:** pages for adding events and venues need the matching group permission.
- **Overbooking:** the booking runs inside a database transaction that locks the event row, so two requests cannot take the last place.
- **Uploads:** images are limited in size and file type.
- **Production settings:** secure cookies and the HTTPS proxy header are enabled when `DEBUG` is off.

## Hosting limits on the free plan

- The site sleeps after 15 minutes without traffic and needs about a minute to wake up.
- Uploaded images are stored on the server's temporary disk and disappear when the service restarts or redeploys. Venue and event images are optional.
- The free plan blocks outbound email over SMTP, so on the live site emails are written to the service log instead of being delivered.
- Celery runs in eager mode on the live site (tasks execute inside the request), because a separate worker is not available on the free plan. The scheduling code is the same; run a worker and Beat as described above to use it fully.

## Demo accounts

| Role | Username | Password |
|---|---|---|
| Admin | `YOUR-ADMIN-USERNAME` | `YOUR-ADMIN-PASSWORD` |
| Organizer | `YOUR-ORGANIZER-USERNAME` | `YOUR-ORGANIZER-PASSWORD` |
| Attendee | `YOUR-ATTENDEE-USERNAME` | `YOUR-ATTENDEE-PASSWORD` |
