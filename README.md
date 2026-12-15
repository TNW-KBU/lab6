# Smart Internship Management System — DTI412 Lab 05–06

Django authentication, a custom user model, RBAC and `.env` secret protection (Lab 05), plus a REST API built with Django REST Framework (Lab 06).

**Stack:** Python 3.10+, Django 5.2, Django REST Framework 3.18, python-dotenv, SQLite

## Setup

```bash
python -m venv venv
venv\Scripts\activate            # macOS/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env           # macOS/Linux: cp .env.example .env  — then set SECRET_KEY
python manage.py migrate         # also creates the Student / Lecturer / Admin groups
python manage.py createsuperuser
python manage.py seed_demo       # optional: demo users + sample requests (password Demo@12345)
python manage.py runserver
```

## Roles

| Role | Group | Can do |
|---|---|---|
| Student | `Student` | Register, view profile, submit and track their own internship requests |
| Lecturer | `Lecturer` | Open `/lecturer/` and approve or reject requests from students in their own faculty |
| Admin / Staff | `Admin` or superuser | See user statistics on the dashboard and manage users, groups and requests in `/admin/` |

Users who aren't in an allowed group get a **403 Forbidden** page. Anonymous users are sent to the login page.

## URLs

| URL | Purpose |
|---|---|
| `/login/`, `/logout/` (POST) | Session authentication |
| `/register/` | Challenge B: self-registration (with student_id and faculty) |
| `/dashboard/` | Challenge C: the dashboard shows different widgets for each role |
| `/profile/` | Challenge A: profile page (requires login) |
| `/lecturer/` | Part 5: lecturer dashboard (protected by RBAC) |
| `/requests/`, `/requests/new/` | Challenge D: student requests |
| `/requests/review/` | Challenge D: lecturer review queue |
| `/admin/` | Django admin (CustomUser, Groups, InternshipRequest) |

## Tests

```bash
python manage.py test
```

There are 43 tests: 23 from Lab 05 plus 20 Lab 06 API tests in `internships/tests.py`. They cover the custom user model, login and logout, the 403 RBAC response, and each of Challenges A–D.

## Lab parts and where they live

- **Part 1–2:** `venv/` (git-ignored), `requirements.txt`, `config/`
- **Part 3:** `accounts/models.py` (`CustomUser`), `AUTH_USER_MODEL` in `config/settings.py`
- **Part 4:** `accounts/views.py` (`user_login`, `user_logout`, `dashboard`), `accounts/urls.py`
- **Part 5:** `accounts/migrations/0002_create_role_groups.py`, `lecturer_dashboard`, `accounts/decorators.py`
- **Part 6:** `.env` (git-ignored), `.env.example`, and `load_dotenv()` in `config/settings.py`
- **Part 7:** `.gitignore`
- **Challenge D:** the `internships/` app (`InternshipRequest` model, views, admin)

## Lab 06: REST API (Django REST Framework)

| Method | URL | Result |
|---|---|---|
| GET | `/api/v1/internships/` | 200, list of requests (`?status=APPROVED` filters, Challenge B) |
| POST | `/api/v1/internships/` | 201 created (the student is the logged-in user), 400 on bad data |
| GET | `/api/v1/internships/<id>/` | 200, or 404 if it doesn't exist |
| PUT / PATCH | `/api/v1/internships/<id>/` | 200 updated |
| DELETE | `/api/v1/internships/<id>/` | 204 No Content |
| GET / POST | `/api/v1/apiview/internships/` | Part 3: the same list/create written with `APIView` |
| | `/api-auth/login/` | Login for the Browsable API |

Every API call needs a login. In the browser, log in at `/api-auth/login/`. In Postman, use **Basic Auth** (for example `student1` / `Demo@12345`).

Example POST body:

```json
{"company_name": "Agoda", "position": "Backend Intern", "start_date": "2027-06-01", "end_date": "2027-09-30"}
```

`status` is read-only, so the API can't approve its own request. It always starts as `PENDING`.

### Where things are

- **Part 1:** `rest_framework` in `INSTALLED_APPS`, `REST_FRAMEWORK` settings in `config/settings.py`
- **Part 2:** `internships/serializers.py`. `start_date`/`end_date` were added to the model (`internships/migrations/0002_...`)
- **Part 3:** `internships/views_apiview.py`
- **Part 4:** `InternshipRequestListCreateView`, `InternshipRequestDetailView` at the bottom of `internships/views.py`
- **Part 5:** `internships/api_urls.py` (kept apart from `internships/urls.py`, which holds the Lab 05 HTML pages), `config/urls.py`
- **Postman:** import `postman/Lab06.postman_collection.json`. Its requests run the full CRUD flow and the challenges.

### Advanced Challenges

- **A. Nested serializer:** `StudentSerializer` shows `student` as `{id, username, email, role}` instead of a raw ID.
- **B. Status filter:** `get_queryset()` in `InternshipRequestListCreateView`. `?status=approved` works too, and an unknown status returns 400.
- **C. Date validation:** `validate()` in `InternshipRequestSerializer` rejects `start_date >= end_date`, and also checks PATCH requests that send only one date.
