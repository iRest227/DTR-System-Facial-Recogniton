# Deployment Readiness Checklist

## Required Environment Variables

```env
SECRET_KEY=replace-with-a-long-random-secret
DEBUG=False
ALLOWED_HOSTS=your-domain.com,www.your-domain.com
CSRF_TRUSTED_ORIGINS=https://your-domain.com,https://www.your-domain.com
SECURE_SSL_REDIRECT=True
DB_NAME=postgres
DB_USER=postgres
DB_PASSWORD=your_supabase_password
DB_HOST=your_supabase_host
DB_PORT=5432
DEEPFACE_ENABLED=0
FACE_MATCH_THRESHOLD=0.35
```

## Before Deployment

- Confirm admin account works: `rex` / `salvani`.
- Replace `salvani` with a stronger password for real production use.
- Run `python manage.py check --deploy` after setting production environment variables.
- Run `python manage.py migrate`.
- Run `python manage.py collectstatic`.
- Confirm `media/` storage strategy for face images and DTR PDFs.
- Use HTTPS before enabling real face image processing.
- Restrict database access to trusted hosts or connection strings.

## Demo Flow

1. Login as `rex`.
2. Add or verify employee records.
3. Register face profile or use demo seeds.
4. Open Attendance Station.
5. Use `EMP-001`, `EMP-002`, or `EMP-003` as demo recognized seeds.
6. View Attendance Logs.
7. Review Failed Attempts.
8. Generate DTR PDF.
9. Login as `employee` to verify employee-only access.
