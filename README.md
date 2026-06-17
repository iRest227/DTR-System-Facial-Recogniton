# Oro Chamber DTR Attendance Monitoring System

Cloud-based facial recognition Daily Time Record prototype for SMEs using an authorized laptop or desktop webcam station.

## Demo Accounts

- Admin/Owner: `rex` / `salvani`
- Employee: `employee` / `Employee12345!`
- Attendance Station: `station` / `Station12345!`

## Run Locally

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 127.0.0.1:8000
```

Open:

```text
http://127.0.0.1:8000/
```

## Deployment Checklist

1. Copy `.env.example` to `.env`.
2. Set a strong `SECRET_KEY`.
3. Set `DEBUG=False`.
4. Add your domain to `ALLOWED_HOSTS`.
5. Add your HTTPS domain to `CSRF_TRUSTED_ORIGINS`.
6. Configure Supabase/PostgreSQL values if deploying with cloud database.
7. Run:

```bash
python manage.py migrate
python manage.py collectstatic
```

8. Create or reset your admin account:

```bash
python manage.py seed_demo
```

9. Use `rex` / `salvani` for the current admin demo account.

## Prototype Notes

- Local demo uses SQLite by default.
- Supabase/PostgreSQL can be enabled by filling `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and `DB_PORT` in `.env`.
- DeepFace and OpenCV dependencies are installed.
- `DEEPFACE_ENABLED=0` keeps the prototype fast and offline-friendly by using deterministic demo embeddings.
- Set `DEEPFACE_ENABLED=1` after DeepFace model downloads are available.
- Static files are served using WhiteNoise for simple deployments.

## Core Modules

- Landing page
- Secure login with role-based routing
- Admin dashboard
- Employee management
- Face registration
- Attendance station
- Attendance logs
- Failed recognition logs
- Manual override
- DTR PDF reports
- Employee portal
- Audit logs
- Device station management

## Demo Recognition Flow

1. Log in as `rex`.
2. Open Face Registration.
3. Employees are already enrolled with demo seeds `EMP-001`, `EMP-002`, and `EMP-003`.
4. Open Attendance Station.
5. Select `Front Desk Attendance Station`.
6. Enter a demo seed such as `EMP-001`.
7. Click Time-In or Time-Out.

Using the same seed as an enrolled employee simulates a recognized face. Unknown text simulates failed recognition.
