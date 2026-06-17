from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.http import FileResponse, Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .forms import (
    AttendanceScanForm,
    DTRReportForm,
    DeviceStationForm,
    EmployeeForm,
    FaceRegistrationForm,
    FailedReviewForm,
    ManualOverrideForm,
)
from .models import (
    AuditLog,
    AttendanceLog,
    BusinessProfile,
    DTRReportLog,
    DeviceStation,
    Employee,
    FaceProfile,
    FailedAttempt,
    UserAccount,
)
from .services import (
    apply_manual_override,
    audit,
    enroll_face,
    generate_dtr_pdf,
    record_attendance,
)


def user_role(user):
    if not user.is_authenticated:
        return None
    if user.is_superuser:
        return "owner"
    account = getattr(user, "useraccount", None)
    return account.role if account else None


def admin_required(view):
    @login_required
    def wrapped(request, *args, **kwargs):
        if user_role(request.user) not in {"owner", "admin", "hr"}:
            messages.error(request, "You are not allowed to access that page.")
            return redirect("employee_portal")
        return view(request, *args, **kwargs)
    return wrapped


def landing(request):
    return render(request, "landing.html")


def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username", "")
        password = request.POST.get("password", "")
        user = authenticate(request, username=username, password=password)
        if user:
            login(request, user)
            audit(user, "Login", "User_Account", user.pk, "Successful login", request)
            role = user_role(user)
            if role == "employee":
                return redirect("employee_portal")
            if role == "station":
                return redirect("attendance_station")
            return redirect("dashboard")
        messages.error(request, "Invalid username or password.")
    return render(request, "login.html")


def logout_view(request):
    if request.user.is_authenticated:
        audit(request.user, "Logout", "User_Account", request.user.pk, "User logged out", request)
    logout(request)
    return redirect("landing")


@admin_required
def dashboard(request):
    today = timezone.localdate()
    context = {
        "total_employees": Employee.objects.count(),
        "present_today": AttendanceLog.objects.filter(attendance_date=today, time_in__isnull=False).count(),
        "late_today": AttendanceLog.objects.filter(attendance_date=today, status="late").count(),
        "failed_attempts": FailedAttempt.objects.filter(attempted_at__date=today).count(),
        "pending_overrides": FailedAttempt.objects.filter(resolution_status="pending_review").count(),
        "reports_count": DTRReportLog.objects.count(),
        "recent_logs": AttendanceLog.objects.select_related("employee", "station")[:8],
        "failed_alerts": FailedAttempt.objects.select_related("station", "possible_employee")[:6],
    }
    return render(request, "dashboard.html", context)


@admin_required
def employee_list(request):
    employees = Employee.objects.all().order_by("last_name")
    query = request.GET.get("q")
    department = request.GET.get("department")
    status = request.GET.get("status")
    if query:
        employees = employees.filter(first_name__icontains=query) | employees.filter(last_name__icontains=query) | employees.filter(employee_no__icontains=query)
    if department:
        employees = employees.filter(department__icontains=department)
    if status:
        employees = employees.filter(employment_status=status)
    return render(request, "employees/list.html", {"employees": employees})


@admin_required
def employee_form(request, pk=None):
    employee = get_object_or_404(Employee, pk=pk) if pk else None
    business = BusinessProfile.objects.first()
    form = EmployeeForm(request.POST or None, instance=employee)
    if request.method == "POST" and form.is_valid():
        obj = form.save(commit=False)
        obj.business = business
        obj.save()
        audit(request.user, "Employee saved", "Employee", obj.pk, obj.full_name, request)
        messages.success(request, "Employee record saved.")
        return redirect("employee_list")
    return render(request, "employees/form.html", {"form": form, "employee": employee})


@admin_required
def face_registration(request):
    form = FaceRegistrationForm(request.POST or None, request.FILES or None)
    profiles = FaceProfile.objects.select_related("employee").all()
    if request.method == "POST" and form.is_valid():
        sample_images = [
            form.cleaned_data[f"sample_image_{index}"]
            for index in range(1, 6)
        ]
        enroll_face(
            form.cleaned_data["employee"],
            sample_images,
            form.cleaned_data["demo_seed"],
            request.user,
            request,
        )
        messages.success(request, "Face enrollment completed with 5 face images.")
        return redirect("face_registration")
    return render(request, "attendance/face_registration.html", {"form": form, "profiles": profiles})


@login_required
def attendance_station(request):
    form = AttendanceScanForm(request.POST or None, request.FILES or None)
    result = None
    if request.method == "POST" and form.is_valid():
        success, message, obj = record_attendance(
            form.cleaned_data["action"],
            form.cleaned_data["station"],
            request.FILES.get("sample_image"),
            form.cleaned_data["demo_seed"],
            request.user,
            request,
        )
        result = {"success": success, "message": message, "object": obj}
        messages.success(request, message) if success else messages.error(request, message)
    return render(request, "attendance/station.html", {"form": form, "result": result, "now": timezone.now()})


@admin_required
def attendance_logs(request):
    logs = AttendanceLog.objects.select_related("employee", "station").all()
    employee = request.GET.get("employee")
    status = request.GET.get("status")
    if employee:
        logs = logs.filter(employee__last_name__icontains=employee) | logs.filter(employee__first_name__icontains=employee)
    if status:
        logs = logs.filter(status=status)
    return render(request, "attendance/logs.html", {"logs": logs})


@admin_required
def failed_attempts(request):
    attempts = FailedAttempt.objects.select_related("station", "possible_employee", "reviewed_by").all()
    return render(request, "attendance/failed_attempts.html", {"attempts": attempts})


@admin_required
def review_failed_attempt(request, pk):
    attempt = get_object_or_404(FailedAttempt, pk=pk)
    form = FailedReviewForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        attempt.resolution_status = "reviewed"
        attempt.reviewed_by = request.user
        attempt.remarks = form.cleaned_data["remarks"]
        attempt.save()
        audit(request.user, "Failed recognition reviewed", "Failed_Attempt", attempt.pk, attempt.remarks, request)
        messages.success(request, "Failed attempt marked as reviewed.")
        return redirect("failed_attempts")
    return render(request, "attendance/review_failed.html", {"attempt": attempt, "form": form})


@admin_required
def manual_override(request):
    form = ManualOverrideForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        apply_manual_override(form, request.user, request)
        messages.success(request, "Manual override saved and audit log created.")
        return redirect("attendance_logs")
    return render(request, "attendance/manual_override.html", {"form": form})


@login_required
def dtr_reports(request):
    role = user_role(request.user)
    form = DTRReportForm(request.POST or None)
    reports = DTRReportLog.objects.select_related("employee", "generated_by")
    if role == "employee":
        account = getattr(request.user, "useraccount", None)
        reports = reports.filter(employee=account.employee)
        form.fields["employee"].queryset = Employee.objects.filter(pk=account.employee_id)
        form.fields["employee"].initial = account.employee
    if request.method == "POST" and form.is_valid():
        if role == "employee" and form.cleaned_data["employee"] != request.user.useraccount.employee:
            messages.error(request, "Employees can only generate their own DTR.")
            return redirect("dtr_reports")
        report = generate_dtr_pdf(
            form.cleaned_data["employee"],
            form.cleaned_data["date_from"],
            form.cleaned_data["date_to"],
            request.user,
            request,
        )
        messages.success(request, "DTR report generated.")
        return redirect("download_report", pk=report.pk)
    return render(request, "reports/dtr_reports.html", {"form": form, "reports": reports[:10]})


@login_required
def download_report(request, pk):
    report = get_object_or_404(DTRReportLog, pk=pk)
    if user_role(request.user) == "employee" and report.employee != request.user.useraccount.employee:
        raise Http404()
    if not report.file_path:
        raise Http404()
    return FileResponse(report.file_path.open("rb"), as_attachment=True, filename=report.file_path.name.split("/")[-1])


@login_required
def employee_portal(request):
    account = getattr(request.user, "useraccount", None)
    if not account or not account.employee:
        return redirect("dashboard")
    logs = AttendanceLog.objects.filter(employee=account.employee)
    reports = DTRReportLog.objects.filter(employee=account.employee)
    return render(request, "employee_portal.html", {"employee": account.employee, "logs": logs, "reports": reports})


@admin_required
def audit_logs(request):
    logs = AuditLog.objects.select_related("user")[:100]
    return render(request, "audit/logs.html", {"logs": logs})


@admin_required
def device_stations(request):
    form = DeviceStationForm(request.POST or None)
    business = BusinessProfile.objects.first()
    if request.method == "POST" and form.is_valid():
        station = form.save(commit=False)
        station.business = business
        station.save()
        audit(request.user, "Station settings changed", "Device_Station", station.pk, station.station_name, request)
        messages.success(request, "Device station saved.")
        return redirect("device_stations")
    stations = DeviceStation.objects.all()
    return render(request, "stations/list.html", {"form": form, "stations": stations})

# Create your views here.
