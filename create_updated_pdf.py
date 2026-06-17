from pathlib import Path

from docx import Document
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from pypdf import PdfReader, PdfWriter
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, ListFlowable,
    ListItem, Table, TableStyle
)


BASE = Path(".")
FIG = BASE / "figures"
ORIGINAL = BASE / "SEMI FINAL-COPY THAT HAVE FIGURES (1).pdf"
ADDENDUM_PDF = BASE / "WEEK 4-5 COMPLETED SECTION WITH FIGURES.pdf"
UPDATED_PDF = BASE / "SEMI FINAL-COPY UPDATED WEEK 4-5 WITH FIGURES.pdf"
ADDENDUM_DOCX = BASE / "WEEK 4-5 COMPLETED SECTION WITH FIGURES.docx"


styles = getSampleStyleSheet()
styles.add(ParagraphStyle(
    name="TitleCenter",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=16,
    alignment=TA_CENTER,
    spaceAfter=14,
))
styles.add(ParagraphStyle(
    name="Heading1x",
    parent=styles["Heading1"],
    fontName="Helvetica-Bold",
    fontSize=15,
    textColor=colors.HexColor("#203040"),
    spaceBefore=12,
    spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="Heading2x",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=12,
    textColor=colors.HexColor("#203040"),
    spaceBefore=8,
    spaceAfter=5,
))
styles.add(ParagraphStyle(
    name="BodyJustify",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=9.4,
    leading=12.5,
    alignment=TA_JUSTIFY,
    spaceAfter=6,
))
styles.add(ParagraphStyle(
    name="Caption",
    parent=styles["BodyText"],
    fontName="Helvetica-Bold",
    fontSize=8.5,
    alignment=TA_CENTER,
    spaceAfter=8,
))
styles.add(ParagraphStyle(
    name="BulletStyle",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=9.2,
    leading=12,
    alignment=TA_LEFT,
))


def p(text):
    return Paragraph(text, styles["BodyJustify"])


def h1(text):
    return Paragraph(text, styles["Heading1x"])


def h2(text):
    return Paragraph(text, styles["Heading2x"])


def bullets(items):
    return ListFlowable(
        [ListItem(Paragraph(i, styles["BulletStyle"]), bulletColor=colors.HexColor("#203040")) for i in items],
        bulletType="bullet",
        start="circle",
        leftIndent=18,
    )


def fig(name, caption):
    path = FIG / name
    return [
        Spacer(1, 5),
        Image(str(path), width=7.1 * inch, height=4.73 * inch),
        Paragraph(caption, styles["Caption"]),
    ]


def table(rows, col_widths):
    t = Table(rows, colWidths=col_widths, repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#d8ecff")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#203040")),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 8),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#98a2b3")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
        ("LEFTPADDING", (0, 0), (-1, -1), 4),
        ("RIGHTPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def build_addendum_pdf():
    doc = SimpleDocTemplate(
        str(ADDENDUM_PDF),
        pagesize=LETTER,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
    )
    story = []

    story.append(Paragraph("WEEK 4 - SYSTEM ANALYSIS AND DESIGN", styles["TitleCenter"]))
    story.append(p("This section presents the completed system analysis and design for the Cloud-Based Facial Recognition Daily Time Record Attendance Monitoring System for Small and Medium Enterprises Using Laptop/Desktop Webcam. The system is a web-based prototype that allows employees to record time-in and time-out using one authorized laptop or desktop webcam station. Administrators and business owners manage employees, face registration, attendance logs, failed recognition attempts, manual corrections, DTR reports, audit logs, and device stations through the cloud. Employees are restricted to viewing only their own attendance history and DTR records."))

    story.append(h1("1. Context Diagram"))
    story.append(p("The Context Diagram shows the whole system as one main process and identifies the external entities that exchange data with it. The Administrator/Owner sends employee data, face registration data, report requests, manual override data, and device station settings. The Employee sends login and viewing requests and receives only personal attendance and DTR information. The Attendance Station sends captured webcam images, station identification, and time-in or time-out actions."))
    story += fig("01_context_diagram.png", "Figure 1. Context Diagram")

    story.append(h1("2. Use Case Diagram"))
    story.append(p("The Use Case Diagram presents the functions available to the Administrator/Owner, Employee, and Attendance Station. The Administrator/Owner has access to management, monitoring, reporting, correction, audit, and device station modules. The Employee can log in and view only personal attendance history and DTR records. The Attendance Station performs face capture, facial verification, attendance recording, and failed attempt recording."))
    story += fig("02_use_case_diagram.png", "Figure 2. Use Case Diagram")

    story.append(h1("3. Data Flow Diagram"))
    story.append(p("The Data Flow Diagram explains how data moves through the system. The Level 0 DFD shows the overall interaction between users, the system, and the data stores. The Level 1 DFD decomposes the system into user authentication, employee management, face registration, facial recognition attendance, attendance monitoring, failed recognition monitoring, manual override, DTR report generation, and audit logging."))
    story += fig("03_dfd_level_0.png", "Figure 3. Level 0 Data Flow Diagram")
    story += fig("04_dfd_level_1.png", "Figure 4. Level 1 Data Flow Diagram")

    story.append(h1("4. Entity-Relationship Diagram"))
    story.append(p("The Entity-Relationship Diagram shows the database tables and relationships required by the system. Business_Profile represents the SME using the system. Employee stores employee information. User_Account stores credentials and roles. Face_Profile stores facial recognition data. Device_Station stores authorized webcam stations. Attendance_Log stores successful time-in and time-out records. Failed_Attempt stores unsuccessful recognition attempts. DTR_Report_Log stores generated report records. Audit_Log stores important system activities."))
    story += fig("05_erd.png", "Figure 5. Entity-Relationship Diagram")

    story.append(h1("5. System Architecture"))
    story.append(p("The system follows a three-layer architecture composed of the Presentation Layer, Application Layer, and Data Layer. The Presentation Layer contains the Admin Dashboard, Employee Portal, and Attendance Station page. The Application Layer uses Python with Django or FastAPI for authentication, authorization, business logic, facial recognition, report generation, and audit logging. DeepFace with ArcFace handles face recognition, while OpenCV supports webcam capture. The Data Layer uses Supabase/PostgreSQL and media storage for face images, failed attempt images, and generated PDF reports."))
    story += fig("06_system_architecture.png", "Figure 6. System Architecture")

    story.append(h1("6. Process Flow"))
    story.append(p("The attendance process begins when an employee uses the authorized webcam station. The system captures a face image, validates the station, generates a face embedding using ArcFace, compares it with registered face profiles, and records either time-in or time-out if a valid match is found. If no valid match is found, the system records a failed recognition attempt."))
    story += fig("07_attendance_process_flow.png", "Figure 7. Attendance Time-In/Time-Out Process Flow")
    story += fig("08_support_process_flows.png", "Figure 8. Face Registration, Manual Override, and DTR Report Flows")

    story.append(h1("7. Database Design Explanation"))
    story.append(p("The database is designed to support employee management, user authentication, facial recognition, attendance recording, failed attempt monitoring, manual correction, DTR report generation, device authorization, and auditability. Each table has a primary key for unique identification and foreign keys for relationships between business profiles, employees, users, stations, logs, reports, and audit records."))
    data = [
        ["Table", "Purpose / Key Fields"],
        ["Business_Profile", "Stores SME details: business_id, business_name, address, contact_email, contact_number, created_at."],
        ["Employee", "Stores employee records: employee_id, business_id, employee_no, first_name, last_name, department, position, employment_status, created_at."],
        ["User_Account", "Stores account access: user_id, business_id, employee_id, email, password_hash, role, is_active, created_at."],
        ["Face_Profile", "Stores facial data: face_profile_id, employee_id, face_embedding, model_name, image_path, registration_status, created_at."],
        ["Device_Station", "Stores authorized stations: station_id, business_id, station_name, device_identifier, location, is_authorized, last_active_at."],
        ["Attendance_Log", "Stores successful attendance: attendance_id, employee_id, station_id, attendance_date, time_in, time_out, status, recognition_score, is_manual_override, override_reason, created_at."],
        ["Failed_Attempt", "Stores failed scans: failed_attempt_id, station_id, possible_employee_id, captured_image_path, failure_reason, confidence_score, attempted_at."],
        ["DTR_Report_Log", "Stores generated reports: report_id, employee_id, generated_by, date_from, date_to, file_path, generated_at."],
        ["Audit_Log", "Stores traceability records: audit_id, user_id, action, module_name, record_id, ip_address, created_at."],
    ]
    story.append(table(data, [1.45 * inch, 5.85 * inch]))

    story.append(h1("8. UI Mockup / Wireframe Guide"))
    story.append(p("The wireframes identify the screens needed for the prototype: login, dashboard, employee management, face registration, attendance station, attendance logs, failed recognition logs, manual override, DTR reports, employee portal, device station management, and audit logs. These screens follow the real workflow from registration to attendance recording and report generation."))
    story += fig("09_ui_wireframes.png", "Figure 9. UI Mockup / Wireframe Guide")

    story.append(h1("9. Explanation Of Each Diagram"))
    story.append(bullets([
        "Context Diagram: shows the system boundary and external entities.",
        "Use Case Diagram: shows what each actor can do in the system.",
        "Data Flow Diagram: shows how data is processed and stored.",
        "Entity-Relationship Diagram: shows the database tables and relationships.",
        "System Architecture Diagram: shows frontend, backend, recognition service, database, and storage.",
        "Process Flow Diagram: shows step-by-step system workflows.",
        "UI Wireframes: show the planned prototype screens."
    ]))

    story.append(h1("10. Week 4 Submission Checklist"))
    story.append(bullets([
        "System overview",
        "Context Diagram",
        "Use Case Diagram",
        "Level 0 and Level 1 Data Flow Diagrams",
        "Entity-Relationship Diagram",
        "System Architecture Diagram",
        "Process Flow Diagrams",
        "Database design and table fields",
        "UI mockups or wireframes",
        "Explanation of each diagram"
    ]))

    story.append(PageBreak())
    story.append(Paragraph("WEEK 5 - PROTOTYPE DEVELOPMENT GUIDE", styles["TitleCenter"]))
    story.append(p("The objective of Week 5 is to begin prototype development based on the Week 4 design. The prototype should demonstrate authentication, employee management, face registration, webcam-based attendance, failed recognition logging, manual correction, DTR report generation, employee self-service access, audit logging, and device station management."))

    sections = [
        ("1. Recommended Technology Stack", [
            "Python",
            "Django as the recommended backend framework, with FastAPI as an alternative",
            "DeepFace with ArcFace for facial recognition",
            "OpenCV for webcam capture and image processing",
            "Supabase/PostgreSQL for cloud database storage",
            "HTML, CSS, JavaScript, or React for the frontend",
            "ReportLab or PDF export for DTR reports",
        ]),
        ("2. Development Environment Setup", [
            "Install Python, VS Code, Git, and a working webcam.",
            "Create and activate a virtual environment.",
            "Install the required packages.",
            "Create the Django or FastAPI project.",
            "Configure Supabase/PostgreSQL database connection.",
            "Prepare static, media, template, and application folders.",
        ]),
        ("3. Project Folder Structure", [
            "config for project settings and URLs.",
            "accounts for login, logout, users, and roles.",
            "employees for employee records.",
            "attendance for face registration, recognition, attendance logs, failed attempts, and manual override.",
            "reports for DTR report generation.",
            "audit for audit log services.",
            "templates, static, and media for frontend files and uploaded/generated files.",
        ]),
        ("4. Required Packages", [
            "django, psycopg2-binary, python-dotenv, opencv-python, deepface, tensorflow, pillow, numpy, pandas, and reportlab.",
            "Optional packages: djangorestframework, django-cors-headers, whitenoise, and gunicorn.",
        ]),
        ("5. Database Setup", [
            "Create a Supabase project and copy the database credentials.",
            "Store credentials in .env.",
            "Configure PostgreSQL in backend settings.",
            "Create models for the nine database tables.",
            "Run migrations and create an administrator account.",
        ]),
        ("6. Backend Module Development Order", [
            "Core project setup",
            "Authentication and role-based access",
            "Employee management",
            "Face registration",
            "Attendance station",
            "Attendance logs",
            "Failed recognition logs",
            "Manual override",
            "DTR report generation",
            "Employee portal",
            "Device station management",
            "Audit logs",
        ]),
        ("7. Frontend Screen Development Order", [
            "Login screen",
            "Base layout with sidebar",
            "Admin dashboard",
            "Employee list and add/edit employee screens",
            "Face registration screen",
            "Attendance station webcam screen",
            "Attendance logs, failed attempts, manual override, and DTR report screens",
            "Employee portal, device station, and audit log screens",
        ]),
    ]
    for title, items in sections:
        story.append(h1(title))
        story.append(bullets(items))

    story.append(h1("8. Facial Recognition Integration Plan"))
    story.append(p("During face registration, the administrator selects an employee, captures a reference face image, generates an ArcFace embedding using DeepFace, and stores the embedding and image path in Face_Profile. During attendance, the system captures a live webcam image, generates a new embedding, compares it with stored embeddings, and accepts the best match only if the score passes the selected threshold."))

    story.append(h1("9. Attendance Logging Logic"))
    story.append(p("If no attendance record exists for the employee on the current date, the system records the current time as time-in. If a time-in exists and time-out is empty, the system records the current time as time-out. If both time-in and time-out already exist, the system rejects the scan as a duplicate. Every successful record stores employee, station, date, time, attendance status, and recognition score."))

    story.append(h1("10. Failed Recognition And Manual Override Logic"))
    story.append(p("A failed recognition record is saved when no face is detected, multiple faces are detected, the recognition score is too low, no registered employee matches, or the station is unauthorized. Manual override is allowed only for Administrator/Owner accounts, requires a correction reason, marks the attendance record as manually corrected, and creates an Audit_Log entry."))

    story.append(h1("11. DTR Report Generation Plan"))
    story.append(p("The DTR report should include business name, employee name, employee number, department, date range, daily time-in, daily time-out, total hours per day, attendance status, manual correction indicator, total working days, total rendered hours, generated by, and date generated. ReportLab may be used to generate a downloadable PDF file, and the generation event should be stored in DTR_Report_Log."))

    story.append(h1("12. Security Controls"))
    story.append(bullets([
        "Require login for protected pages.",
        "Use password hashing.",
        "Apply role-based access control.",
        "Restrict employees to their own records.",
        "Restrict attendance scanning to authorized device stations.",
        "Do not expose face embeddings in the frontend.",
        "Store secrets in environment variables.",
        "Create audit logs for sensitive actions.",
        "Validate forms, images, date ranges, and override reasons.",
    ]))

    story.append(h1("13. Testing Checklist"))
    story.append(bullets([
        "Admin and employee login work correctly.",
        "Invalid login is rejected.",
        "Employee cannot access admin pages.",
        "Admin can add, edit, and deactivate employees.",
        "Webcam capture works for face registration and attendance.",
        "Face profile is saved successfully.",
        "Registered employee can time-in and time-out.",
        "Duplicate attendance is prevented.",
        "Unknown face creates a failed attempt record.",
        "Manual override requires a reason and creates an audit log.",
        "DTR report is generated as PDF.",
        "Employee can view only personal attendance and DTR records.",
    ]))

    story.append(h1("14. Expected Week 5 Outputs"))
    story.append(bullets([
        "Working backend project.",
        "Connected Supabase/PostgreSQL database.",
        "Created database models and migrations.",
        "Login and role-based access.",
        "Admin dashboard and employee management.",
        "Face registration and attendance station webcam pages.",
        "DeepFace ArcFace recognition prototype.",
        "Attendance logs and failed recognition logs.",
        "Manual override feature.",
        "DTR PDF report generation.",
        "Employee portal, audit logs, and device station management.",
        "Screenshots, sample logs, and sample generated DTR report as proof of completion.",
    ]))

    story.append(h1("Proof Of Completion"))
    story.append(p("Week 5 is considered completed when the prototype can demonstrate that the administrator can add employees, register face profiles, use the webcam station for time-in and time-out, record failed recognition attempts, correct attendance through manual override, generate DTR reports, and allow employees to view only their own records."))

    doc.build(story)


def build_addendum_docx():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Inches(0.7)
    section.bottom_margin = Inches(0.7)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)
    normal = doc.styles["Normal"]
    normal.font.name = "Arial"
    normal.font.size = Pt(10)

    def add_heading(text, level=1):
        doc.add_heading(text, level=level)

    def add_para(text):
        para = doc.add_paragraph(text)
        para.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    def add_bul(items):
        for item in items:
            doc.add_paragraph(item, style="List Bullet")

    def add_img(name, caption):
        doc.add_picture(str(FIG / name), width=Inches(6.4))
        cap = doc.add_paragraph(caption)
        cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        for run in cap.runs:
            run.bold = True

    add_heading("WEEK 4 - SYSTEM ANALYSIS AND DESIGN", 1)
    add_para("This editable file contains the completed Week 4 and Week 5 section with figures. The merged PDF contains this section appended to the original document.")
    for name, caption in [
        ("01_context_diagram.png", "Figure 1. Context Diagram"),
        ("02_use_case_diagram.png", "Figure 2. Use Case Diagram"),
        ("03_dfd_level_0.png", "Figure 3. Level 0 Data Flow Diagram"),
        ("04_dfd_level_1.png", "Figure 4. Level 1 Data Flow Diagram"),
        ("05_erd.png", "Figure 5. Entity-Relationship Diagram"),
        ("06_system_architecture.png", "Figure 6. System Architecture"),
        ("07_attendance_process_flow.png", "Figure 7. Attendance Time-In/Time-Out Process Flow"),
        ("08_support_process_flows.png", "Figure 8. Face Registration, Manual Override, and DTR Report Flows"),
        ("09_ui_wireframes.png", "Figure 9. UI Mockup / Wireframe Guide"),
    ]:
        add_img(name, caption)
    add_heading("Week 4 and Week 5 Completion Content", 1)
    add_para("The full completed academic and practical write-up is included in the generated PDF addendum and merged final PDF.")
    add_heading("Week 4 Checklist", 2)
    add_bul(["Context Diagram", "Use Case Diagram", "DFD Level 0 and Level 1", "ERD", "System Architecture", "Process Flows", "Database Design", "UI Wireframes"])
    add_heading("Week 5 Checklist", 2)
    add_bul(["Technology stack", "Environment setup", "Folder structure", "Packages", "Database setup", "Module order", "Recognition plan", "Attendance logic", "Security controls", "Testing checklist", "Expected outputs"])
    doc.save(ADDENDUM_DOCX)


def merge_pdfs():
    writer = PdfWriter()
    for pdf in [ORIGINAL, ADDENDUM_PDF]:
        reader = PdfReader(str(pdf))
        if reader.is_encrypted:
            reader.decrypt("")
        for page in reader.pages:
            writer.add_page(page)
    with UPDATED_PDF.open("wb") as f:
        writer.write(f)


if __name__ == "__main__":
    build_addendum_pdf()
    build_addendum_docx()
    merge_pdfs()
    print(f"Created addendum PDF: {ADDENDUM_PDF.resolve()}")
    print(f"Created addendum DOCX: {ADDENDUM_DOCX.resolve()}")
    print(f"Created merged final PDF: {UPDATED_PDF.resolve()}")
