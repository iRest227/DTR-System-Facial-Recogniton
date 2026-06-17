from django.contrib.auth.models import User
from django.db import models
from django.utils import timezone


class BusinessProfile(models.Model):
    business_name = models.CharField(max_length=160)
    address = models.CharField(max_length=255, blank=True)
    contact_email = models.EmailField(blank=True)
    contact_number = models.CharField(max_length=40, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.business_name


class Employee(models.Model):
    STATUS_CHOICES = [("active", "Active"), ("inactive", "Inactive")]

    business = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE)
    employee_no = models.CharField(max_length=40, unique=True)
    first_name = models.CharField(max_length=80)
    last_name = models.CharField(max_length=80)
    department = models.CharField(max_length=100)
    position = models.CharField(max_length=100)
    contact_number = models.CharField(max_length=40, blank=True)
    email = models.EmailField(blank=True)
    employment_status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="active")
    created_at = models.DateTimeField(default=timezone.now)

    @property
    def full_name(self):
        return f"{self.first_name} {self.last_name}"

    def __str__(self):
        return f"{self.employee_no} - {self.full_name}"


class UserAccount(models.Model):
    ROLE_CHOICES = [
        ("owner", "Owner"),
        ("admin", "Administrator"),
        ("hr", "HR Staff"),
        ("employee", "Employee"),
        ("station", "Attendance Station"),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    business = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE)
    employee = models.OneToOneField(Employee, on_delete=models.SET_NULL, null=True, blank=True)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default="employee")
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.user.username} ({self.role})"


class FaceProfile(models.Model):
    employee = models.OneToOneField(Employee, on_delete=models.CASCADE)
    face_embedding = models.JSONField(default=list, blank=True)
    sample_count = models.PositiveSmallIntegerField(default=0)
    model_name = models.CharField(max_length=40, default="ArcFace")
    image_path = models.ImageField(upload_to="face_profiles/", blank=True, null=True)
    registration_status = models.CharField(max_length=20, default="pending")
    created_at = models.DateTimeField(default=timezone.now)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"Face profile: {self.employee.full_name}"


class DeviceStation(models.Model):
    business = models.ForeignKey(BusinessProfile, on_delete=models.CASCADE)
    station_name = models.CharField(max_length=120)
    device_identifier = models.CharField(max_length=120, unique=True)
    station_token_hash = models.CharField(max_length=160, blank=True)
    location = models.CharField(max_length=120)
    is_authorized = models.BooleanField(default=True)
    last_active_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return self.station_name


class AttendanceLog(models.Model):
    STATUS_CHOICES = [
        ("present", "Present"),
        ("late", "Late"),
        ("incomplete", "Incomplete"),
        ("corrected", "Corrected"),
    ]

    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    station = models.ForeignKey(DeviceStation, on_delete=models.SET_NULL, null=True, blank=True)
    attendance_date = models.DateField(default=timezone.localdate)
    time_in = models.DateTimeField(null=True, blank=True)
    time_out = models.DateTimeField(null=True, blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="present")
    method = models.CharField(max_length=40, default="Face Recognition")
    recognition_score = models.FloatField(null=True, blank=True)
    is_manual_override = models.BooleanField(default=False)
    override_reason = models.TextField(blank=True)
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-attendance_date", "-created_at"]
        unique_together = ["employee", "attendance_date"]

    def __str__(self):
        return f"{self.employee.full_name} - {self.attendance_date}"


class FailedAttempt(models.Model):
    REASON_CHOICES = [
        ("unrecognized", "Unrecognized face"),
        ("poor_lighting", "Poor lighting"),
        ("blurry", "Blurry image"),
        ("multiple_faces", "Multiple faces detected"),
        ("bad_angle", "Face angle not acceptable"),
        ("camera_issue", "Camera issue"),
        ("unauthorized_station", "Unauthorized station"),
    ]

    station = models.ForeignKey(DeviceStation, on_delete=models.SET_NULL, null=True, blank=True)
    possible_employee = models.ForeignKey(Employee, on_delete=models.SET_NULL, null=True, blank=True)
    captured_image_path = models.ImageField(upload_to="failed_attempts/", blank=True, null=True)
    failure_reason = models.CharField(max_length=40, choices=REASON_CHOICES, default="unrecognized")
    confidence_score = models.FloatField(null=True, blank=True)
    resolution_status = models.CharField(max_length=30, default="pending_review")
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    remarks = models.TextField(blank=True)
    attempted_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-attempted_at"]

    def __str__(self):
        return f"Failed attempt #{self.pk}"


class DTRReportLog(models.Model):
    employee = models.ForeignKey(Employee, on_delete=models.CASCADE)
    generated_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    date_from = models.DateField()
    date_to = models.DateField()
    file_path = models.FileField(upload_to="reports/", blank=True, null=True)
    generated_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-generated_at"]

    def __str__(self):
        return f"DTR {self.employee.full_name} {self.date_from} to {self.date_to}"


class AuditLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    action = models.CharField(max_length=120)
    module_name = models.CharField(max_length=80)
    record_id = models.CharField(max_length=80, blank=True)
    description = models.TextField(blank=True)
    ip_address = models.GenericIPAddressField(null=True, blank=True)
    created_at = models.DateTimeField(default=timezone.now)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.action} - {self.module_name}"

# Create your models here.
