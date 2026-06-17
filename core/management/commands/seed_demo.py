from datetime import timedelta

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from django.utils import timezone

from core.models import (
    AttendanceLog,
    AuditLog,
    BusinessProfile,
    DeviceStation,
    Employee,
    FailedAttempt,
    UserAccount,
)
from core.services import enroll_face


class Command(BaseCommand):
    help = "Create demo data for the Oro Chamber DTR prototype."

    def handle(self, *args, **options):
        business, _ = BusinessProfile.objects.get_or_create(
            business_name="Oro Chamber",
            defaults={
                "address": "Cagayan de Oro City",
                "contact_email": "info@orochamber.example",
                "contact_number": "088-000-0000",
            },
        )

        admin_user, _ = User.objects.get_or_create(username="rex", defaults={"email": "rex@orochamber.example"})
        admin_user.set_password("salvani")
        admin_user.is_staff = True
        admin_user.is_superuser = True
        admin_user.first_name = "Rex"
        admin_user.last_name = "Salvani"
        admin_user.save()
        UserAccount.objects.get_or_create(user=admin_user, defaults={"business": business, "role": "owner"})

        station_user, _ = User.objects.get_or_create(username="station", defaults={"email": "station@orochamber.example"})
        station_user.set_password("Station12345!")
        station_user.save()
        UserAccount.objects.get_or_create(user=station_user, defaults={"business": business, "role": "station"})

        station, _ = DeviceStation.objects.get_or_create(
            device_identifier="ORO-FRONTDESK-001",
            defaults={
                "business": business,
                "station_name": "Front Desk Attendance Station",
                "station_token_hash": "demo-token-hash",
                "location": "Main Office Lobby",
                "is_authorized": True,
            },
        )

        demo_employees = [
            ("EMP-001", "Maria", "Santos", "Operations", "HR Staff", "maria@orochamber.example"),
            ("EMP-002", "Juan", "Dela Cruz", "Sales", "Account Officer", "juan@orochamber.example"),
            ("EMP-003", "Ana", "Reyes", "Finance", "Bookkeeper", "ana@orochamber.example"),
        ]
        employees = []
        for employee_no, first, last, dept, position, email in demo_employees:
            employee, _ = Employee.objects.get_or_create(
                employee_no=employee_no,
                defaults={
                    "business": business,
                    "first_name": first,
                    "last_name": last,
                    "department": dept,
                    "position": position,
                    "contact_number": "09XX-XXX-XXXX",
                    "email": email,
                },
            )
            employees.append(employee)
            enroll_face(employee, demo_seed=employee_no, user=admin_user)

        employee_user, _ = User.objects.get_or_create(username="employee", defaults={"email": employees[0].email})
        employee_user.set_password("Employee12345!")
        employee_user.first_name = employees[0].first_name
        employee_user.last_name = employees[0].last_name
        employee_user.save()
        UserAccount.objects.update_or_create(
            user=employee_user,
            defaults={"business": business, "employee": employees[0], "role": "employee"},
        )

        now = timezone.now()
        today = timezone.localdate()
        for idx, employee in enumerate(employees):
            AttendanceLog.objects.update_or_create(
                employee=employee,
                attendance_date=today - timedelta(days=idx),
                defaults={
                    "station": station,
                    "time_in": now - timedelta(days=idx, hours=8),
                    "time_out": now - timedelta(days=idx),
                    "status": "present",
                    "recognition_score": 0.97 - (idx * 0.02),
                },
            )

        FailedAttempt.objects.get_or_create(
            station=station,
            failure_reason="poor_lighting",
            defaults={"confidence_score": 0.41, "resolution_status": "pending_review"},
        )
        AuditLog.objects.get_or_create(
            user=admin_user,
            action="Demo data seeded",
            module_name="System",
            defaults={"description": "Initial prototype data created."},
        )

        self.stdout.write(self.style.SUCCESS("Demo data ready. Login: rex/salvani, employee/Employee12345!, station/Station12345!"))
