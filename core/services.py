import hashlib
import json
import math
from datetime import datetime, time
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.utils import timezone
from reportlab.lib import colors
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.units import inch
from reportlab.platypus import Image, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet

from .models import AuditLog, AttendanceLog, DTRReportLog, FailedAttempt, FaceProfile


def client_ip(request):
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR")
    if forwarded:
        return forwarded.split(",")[0].strip()
    return request.META.get("REMOTE_ADDR")


def audit(user, action, module_name, record_id="", description="", request=None):
    AuditLog.objects.create(
        user=user if getattr(user, "is_authenticated", False) else None,
        action=action,
        module_name=module_name,
        record_id=str(record_id or ""),
        description=description,
        ip_address=client_ip(request) if request else None,
    )


def _embedding_from_text(seed):
    digest = hashlib.sha256(seed.encode("utf-8")).digest()
    values = [((b / 255.0) * 2) - 1 for b in digest]
    length = math.sqrt(sum(v * v for v in values)) or 1
    return [round(v / length, 6) for v in values]


def _embedding_from_image(image_file):
    data = image_file.read()
    image_file.seek(0)
    return _embedding_from_text(hashlib.sha256(data).hexdigest())


def normalize_embedding(embedding):
    return [round(float(value), 6) for value in embedding]


def generate_embedding(image_file=None, demo_seed=""):
    if settings.DEEPFACE_ENABLED and image_file:
        try:
            from deepface import DeepFace

            tmp_dir = Path(settings.MEDIA_ROOT) / "tmp"
            tmp_dir.mkdir(parents=True, exist_ok=True)
            tmp_path = tmp_dir / f"scan-{timezone.now().timestamp()}.jpg"
            tmp_path.write_bytes(image_file.read())
            image_file.seek(0)
            result = DeepFace.represent(
                img_path=str(tmp_path),
                model_name="ArcFace",
                enforce_detection=True,
            )
            return normalize_embedding(result[0]["embedding"])
        except Exception:
            # Prototype keeps working even if model weights are not downloaded yet.
            pass
    seed = demo_seed.strip() or "unknown-face"
    if image_file:
        return _embedding_from_image(image_file)
    return _embedding_from_text(seed.lower())


def average_embeddings(embeddings):
    valid = [embedding for embedding in embeddings if embedding]
    if not valid:
        return []
    size = min(len(embedding) for embedding in valid)
    averaged = [
        sum(float(embedding[index]) for embedding in valid) / len(valid)
        for index in range(size)
    ]
    length = math.sqrt(sum(value * value for value in averaged)) or 1
    return [round(value / length, 6) for value in averaged]


def profile_embeddings(face_embedding):
    if isinstance(face_embedding, dict):
        embeddings = []
        if face_embedding.get("average"):
            embeddings.append(face_embedding["average"])
        embeddings.extend(face_embedding.get("samples", []))
        return embeddings
    return [face_embedding] if face_embedding else []


def cosine_distance(a, b):
    if not a or not b:
        return 1.0
    size = min(len(a), len(b))
    dot = sum(float(a[i]) * float(b[i]) for i in range(size))
    na = math.sqrt(sum(float(a[i]) ** 2 for i in range(size))) or 1
    nb = math.sqrt(sum(float(b[i]) ** 2 for i in range(size))) or 1
    return 1 - (dot / (na * nb))


def enroll_face(employee, image_files=None, demo_seed="", user=None, request=None):
    image_files = list(image_files or [])
    embeddings = [
        normalize_embedding(generate_embedding(image_file, demo_seed or employee.employee_no))
        for image_file in image_files
    ]
    averaged_embedding = average_embeddings(embeddings)
    profile, _ = FaceProfile.objects.get_or_create(employee=employee)
    profile.face_embedding = {
        "average": averaged_embedding,
        "samples": embeddings,
    }
    profile.sample_count = len(embeddings)
    profile.model_name = "ArcFace"
    profile.registration_status = "active" if len(embeddings) == 5 else "pending"
    if image_files:
        profile.image_path.save(f"{employee.employee_no}-face.jpg", image_files[0], save=False)
    profile.save()
    audit(
        user,
        "Face registration",
        "Face_Profile",
        profile.pk,
        f"Registered {len(embeddings)} face samples for {employee.full_name}",
        request,
    )
    return profile


def find_best_match(image_file=None, demo_seed=""):
    embedding = generate_embedding(image_file, demo_seed)
    best = None
    for profile in FaceProfile.objects.select_related("employee").filter(registration_status="active"):
        distances = [
            cosine_distance(embedding, enrolled_embedding)
            for enrolled_embedding in profile_embeddings(profile.face_embedding)
        ]
        distance = min(distances) if distances else 1.0
        if best is None or distance < best["distance"]:
            best = {"profile": profile, "employee": profile.employee, "distance": distance}
    if not best:
        return None, None, 1.0
    confidence = max(0.0, round(1 - best["distance"], 4))
    if best["distance"] <= settings.FACE_MATCH_THRESHOLD:
        return best["employee"], best["profile"], confidence
    return None, best["profile"], confidence


def record_attendance(action, station, image_file=None, demo_seed="", user=None, request=None):
    if not station.is_authorized:
        failed = FailedAttempt.objects.create(station=station, failure_reason="unauthorized_station")
        audit(user, "Unauthorized station attempt", "Failed_Attempt", failed.pk, station.station_name, request)
        return False, "This station is not authorized for attendance recording.", failed

    station.last_active_at = timezone.now()
    station.save(update_fields=["last_active_at"])

    employee, possible_profile, confidence = find_best_match(image_file, demo_seed)
    if not employee:
        failed = FailedAttempt.objects.create(
            station=station,
            possible_employee=possible_profile.employee if possible_profile else None,
            failure_reason="unrecognized",
            confidence_score=confidence,
        )
        if image_file:
            failed.captured_image_path.save(f"failed-{failed.pk}.jpg", image_file, save=True)
        audit(user, "Failed recognition recorded", "Failed_Attempt", failed.pk, "Face did not pass threshold.", request)
        return False, "Face not recognized. Please try again or contact the administrator.", failed

    today = timezone.localdate()
    log, _ = AttendanceLog.objects.get_or_create(employee=employee, attendance_date=today, defaults={"station": station})
    now = timezone.now()
    if action == "time_in":
        if log.time_in:
            return False, "Duplicate time-in prevented. This employee already timed in today.", log
        log.time_in = now
        log.station = station
        log.status = "present"
    else:
        if log.time_out:
            return False, "Duplicate time-out prevented. This employee already timed out today.", log
        if not log.time_in:
            log.status = "incomplete"
        log.time_out = now
        log.station = station
    log.recognition_score = confidence
    log.method = "Face Recognition"
    log.save()
    audit(user, "Attendance recorded", "Attendance_Log", log.pk, f"{employee.full_name} {action}", request)
    return True, f"Attendance recorded successfully for {employee.full_name}.", log


def apply_manual_override(form, user, request=None):
    employee = form.cleaned_data["employee"]
    station = form.cleaned_data["station"]
    date = form.cleaned_data["attendance_date"]
    attendance_time = form.cleaned_data["attendance_time"]
    timestamp = timezone.make_aware(datetime.combine(date, attendance_time))
    log, _ = AttendanceLog.objects.get_or_create(employee=employee, attendance_date=date, defaults={"station": station})
    if form.cleaned_data["time_type"] == "time_in":
        log.time_in = timestamp
    else:
        log.time_out = timestamp
    log.station = station
    log.status = "corrected"
    log.method = "Manual Override"
    log.is_manual_override = True
    log.override_reason = form.cleaned_data["reason"]
    log.remarks = form.cleaned_data["remarks"]
    log.save()
    audit(user, "Manual override created", "Attendance_Log", log.pk, form.cleaned_data["reason"], request)
    return log


def generate_dtr_pdf(employee, date_from, date_to, user, request=None):
    logs = AttendanceLog.objects.filter(
        employee=employee,
        attendance_date__gte=date_from,
        attendance_date__lte=date_to,
    ).order_by("attendance_date")
    report = DTRReportLog.objects.create(employee=employee, generated_by=user, date_from=date_from, date_to=date_to)
    report_dir = Path(settings.MEDIA_ROOT) / "reports"
    report_dir.mkdir(parents=True, exist_ok=True)
    filename = f"dtr-{employee.employee_no}-{date_from}-{date_to}.pdf"
    path = report_dir / filename

    doc = SimpleDocTemplate(str(path), pagesize=LETTER, rightMargin=0.55 * inch, leftMargin=0.55 * inch)
    styles = getSampleStyleSheet()
    logo_path = Path(settings.BASE_DIR) / "static" / "images" / "oro-chamber.jpg"
    story = []
    if logo_path.exists():
        story.append(Image(str(logo_path), width=0.75 * inch, height=0.75 * inch))
    story += [
        Paragraph("Oro Chamber DTR Attendance Monitoring System", styles["Title"]),
        Paragraph(f"Employee: {employee.full_name} ({employee.employee_no})", styles["Normal"]),
        Paragraph(f"Department: {employee.department} | Position: {employee.position}", styles["Normal"]),
        Paragraph(f"Date Range: {date_from} to {date_to}", styles["Normal"]),
        Spacer(1, 12),
    ]
    rows = [["Date", "Time-In", "Time-Out", "Status", "Method", "Remarks"]]
    for log in logs:
        rows.append([
            str(log.attendance_date),
            timezone.localtime(log.time_in).strftime("%I:%M %p") if log.time_in else "-",
            timezone.localtime(log.time_out).strftime("%I:%M %p") if log.time_out else "-",
            log.get_status_display(),
            log.method,
            "Manual correction" if log.is_manual_override else log.remarks or "",
        ])
    if len(rows) == 1:
        rows.append(["No records", "-", "-", "-", "-", "-"])
    table = Table(rows, colWidths=[0.9 * inch, 1.0 * inch, 1.0 * inch, 1.0 * inch, 1.25 * inch, 2.0 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0b6b3a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("GRID", (0, 0), (-1, -1), 0.3, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
    ]))
    story.append(table)
    story += [
        Spacer(1, 16),
        Paragraph(f"Generated by: {user.get_full_name() or user.username}", styles["Normal"]),
        Paragraph(f"Generated date: {timezone.localtime(timezone.now()).strftime('%Y-%m-%d %I:%M %p')}", styles["Normal"]),
    ]
    doc.build(story)
    rel_path = Path("reports") / filename
    report.file_path.name = str(rel_path).replace("\\", "/")
    report.save(update_fields=["file_path"])
    audit(user, "DTR report generated", "DTR_Report_Log", report.pk, f"{employee.full_name} {date_from} to {date_to}", request)
    return report
