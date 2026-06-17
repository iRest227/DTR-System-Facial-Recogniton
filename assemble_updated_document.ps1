$ErrorActionPreference = "Stop"

$base = (Get-Location).Path
$sourcePdf = Join-Path $base "SEMI FINAL-COPY THAT HAVE FIGURES (1).pdf"
$docxOut = Join-Path $base "SEMI FINAL-COPY UPDATED WEEK 4-5 WITH FIGURES.docx"
$pdfOut = Join-Path $base "SEMI FINAL-COPY UPDATED WEEK 4-5 WITH FIGURES.pdf"
$figDir = Join-Path $base "figures"

$wdFormatDocumentDefault = 16
$wdExportFormatPDF = 17
$wdPageBreak = 7
$wdCollapseEnd = 0
$wdAlignCenter = 1
$wdAlignJustify = 3
$wdAlignLeft = 0

function Add-Paragraph($doc, [string]$text, [int]$size = 11, [bool]$bold = $false, [int]$align = $wdAlignJustify) {
    $range = $doc.Range()
    $range.Collapse($wdCollapseEnd)
    $range.InsertAfter($text)
    $range.InsertParagraphAfter()
    $range.Font.Name = "Arial"
    $range.Font.Size = $size
    $range.Font.Bold = [int]$bold
    $range.ParagraphFormat.Alignment = $align
    $range.ParagraphFormat.SpaceAfter = 6
}

function Add-Heading($doc, [string]$text, [int]$level = 1) {
    $size = if ($level -eq 1) { 16 } elseif ($level -eq 2) { 13 } else { 12 }
    Add-Paragraph $doc $text $size $true $wdAlignLeft
}

function Add-Bullets($doc, [string[]]$items) {
    foreach ($item in $items) {
        Add-Paragraph $doc ("- " + $item) 11 $false $wdAlignLeft
    }
}

function Add-Figure($doc, [string]$fileName, [string]$caption) {
    $path = Join-Path $figDir $fileName
    $range = $doc.Range()
    $range.Collapse($wdCollapseEnd)
    $range.InsertParagraphAfter()
    $range.Collapse($wdCollapseEnd)
    $shape = $doc.InlineShapes.AddPicture($path, $false, $true, $range)
    if ($shape.Width -gt 500) {
        $shape.LockAspectRatio = $true
        $shape.Width = 500
    }
    $doc.Range().Collapse($wdCollapseEnd) | Out-Null
    Add-Paragraph $doc $caption 10 $true $wdAlignCenter
}

function Add-TableText($doc, [string]$title, [string[]]$rows) {
    Add-Heading $doc $title 3
    foreach ($row in $rows) {
        Add-Paragraph $doc $row 10 $false $wdAlignLeft
    }
}

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0

try {
    $doc = $word.Documents.OpenNoRepairDialog($sourcePdf, $false, $false)
    if ($null -eq $doc) {
        throw "Microsoft Word did not return an editable document after opening the PDF."
    }
    $doc.SaveAs2($docxOut, $wdFormatDocumentDefault)

    $end = $doc.Range()
    $end.Collapse($wdCollapseEnd)
    $end.InsertBreak($wdPageBreak)

    Add-Heading $doc "WEEK 4 - SYSTEM ANALYSIS AND DESIGN" 1
    Add-Paragraph $doc "This section presents the completed system analysis and design for the Cloud-Based Facial Recognition Daily Time Record Attendance Monitoring System for Small and Medium Enterprises Using Laptop/Desktop Webcam. The system is designed as a web-based prototype that allows employees to record time-in and time-out using one authorized webcam station, while administrators and owners manage employee records, attendance logs, failed recognition attempts, manual corrections, reports, audit logs, and device stations through the cloud."

    Add-Heading $doc "System Users" 2
    Add-Bullets $doc @(
        "Administrator/Owner - manages users, employees, face registration, logs, reports, manual overrides, audit logs, and device stations.",
        "Employee - views only personal attendance history and DTR records.",
        "Attendance Station - the authorized laptop or desktop webcam station used for facial recognition attendance."
    )

    Add-Heading $doc "Main System Modules" 2
    Add-Bullets $doc @(
        "Admin Login",
        "Employee Management",
        "Face Registration",
        "Facial Recognition Attendance",
        "Attendance Logs",
        "Failed Recognition Logs",
        "Manual Override",
        "DTR Report Generation",
        "Employee Portal",
        "Audit Logs",
        "Device Station Management"
    )

    Add-Heading $doc "Context Diagram" 2
    Add-Paragraph $doc "The Context Diagram shows the system as one complete process and identifies the external entities that interact with it. The Administrator/Owner sends employee data, face registration data, manual override requests, report requests, and device station settings. The Employee sends login and viewing requests and receives only personal attendance and DTR records. The Attendance Station sends captured webcam images, station identification, and time-in or time-out actions. The system returns recognition results, attendance confirmations, failed recognition messages, logs, and reports."
    Add-Figure $doc "01_context_diagram.png" "Figure 1. Context Diagram"

    Add-Heading $doc "Use Case Diagram" 2
    Add-Paragraph $doc "The Use Case Diagram presents the functions available to each actor. The Administrator/Owner has full management access. The Employee has restricted access to personal records only. The Attendance Station performs face capture, face verification, time-in/time-out recording, and failed attempt recording. Facial Recognition Attendance includes face capture and attendance recording, while failed recognition extends the attendance process when no valid match is found."
    Add-Figure $doc "02_use_case_diagram.png" "Figure 2. Use Case Diagram"

    Add-Heading $doc "Data Flow Diagram" 2
    Add-Paragraph $doc "The Data Flow Diagram explains how data moves within the system. The Level 0 DFD shows the overall flow between the Administrator/Owner, Employee, Attendance Station, and the system database. The Level 1 DFD decomposes the system into authentication, employee management, face registration, facial recognition attendance, attendance monitoring, failed recognition monitoring, manual override, DTR report generation, and audit logging."
    Add-Figure $doc "03_dfd_level_0.png" "Figure 3. Level 0 Data Flow Diagram"
    Add-Figure $doc "04_dfd_level_1.png" "Figure 4. Level 1 Data Flow Diagram"

    Add-Heading $doc "Entity-Relationship Diagram" 2
    Add-Paragraph $doc "The Entity-Relationship Diagram shows the database structure of the proposed system. Business_Profile stores the business or SME profile. Employee stores employee information. User_Account stores login credentials and roles. Face_Profile stores facial recognition data. Device_Station stores authorized webcam station records. Attendance_Log stores successful time-in and time-out records. Failed_Attempt stores unsuccessful recognition attempts. DTR_Report_Log stores report generation history. Audit_Log stores important system activities."
    Add-Figure $doc "05_erd.png" "Figure 5. Entity-Relationship Diagram"

    Add-Heading $doc "System Architecture" 2
    Add-Paragraph $doc "The system follows a three-layer architecture composed of the Presentation Layer, Application Layer, and Data Layer. The Presentation Layer contains the Admin Dashboard, Employee Portal, and Attendance Station interface. The Application Layer uses Python with Django or FastAPI to handle authentication, authorization, attendance logic, facial recognition, reporting, and audit logging. DeepFace with ArcFace is used for facial recognition, while OpenCV supports webcam image capture. The Data Layer uses Supabase/PostgreSQL for cloud database storage and media storage for face images, failed attempt images, and generated PDF reports."
    Add-Figure $doc "06_system_architecture.png" "Figure 6. System Architecture"

    Add-Heading $doc "Process Flow" 2
    Add-Paragraph $doc "The attendance process begins when an employee uses the authorized webcam station. The system captures the face image, validates the station, generates a face embedding using ArcFace, compares it with stored face profiles, and records either time-in or time-out when a valid match is found. If the face is not recognized, the system records a failed attempt. Additional support processes include face registration, manual override, and DTR report generation."
    Add-Figure $doc "07_attendance_process_flow.png" "Figure 7. Attendance Time-In/Time-Out Process Flow"
    Add-Figure $doc "08_support_process_flows.png" "Figure 8. Face Registration, Manual Override, and DTR Report Flows"

    Add-Heading $doc "Database Design" 2
    Add-Paragraph $doc "The database is designed to support employee management, role-based access, facial recognition, attendance recording, failed attempt monitoring, manual correction, report generation, and auditability. Primary keys uniquely identify records, while foreign keys connect related tables. The design ensures that each employee can be connected to a user account, face profile, attendance logs, failed attempts, and generated reports."
    Add-TableText $doc "Database Tables and Key Fields" @(
        "Business_Profile: business_id, business_name, address, contact_email, contact_number, created_at",
        "Employee: employee_id, business_id, employee_no, first_name, last_name, department, position, employment_status, created_at",
        "User_Account: user_id, business_id, employee_id, email, password_hash, role, is_active, created_at",
        "Face_Profile: face_profile_id, employee_id, face_embedding, model_name, image_path, registration_status, created_at",
        "Device_Station: station_id, business_id, station_name, device_identifier, location, is_authorized, last_active_at",
        "Attendance_Log: attendance_id, employee_id, station_id, attendance_date, time_in, time_out, status, recognition_score, is_manual_override, override_reason, created_at",
        "Failed_Attempt: failed_attempt_id, station_id, possible_employee_id, captured_image_path, failure_reason, confidence_score, attempted_at",
        "DTR_Report_Log: report_id, employee_id, generated_by, date_from, date_to, file_path, generated_at",
        "Audit_Log: audit_id, user_id, action, module_name, record_id, ip_address, created_at"
    )

    Add-Heading $doc "UI Mockup / Wireframe Guide" 2
    Add-Paragraph $doc "The user interface is organized around the actual workflows of the system. The Admin Dashboard provides summaries and navigation. Employee Management handles employee records. Face Registration captures and saves face profiles. The Attendance Station screen provides the webcam scanning interface. Attendance Logs, Failed Recognition Logs, Manual Override, DTR Reports, Employee Portal, Device Station Management, and Audit Logs complete the core prototype screens."
    Add-Figure $doc "09_ui_wireframes.png" "Figure 9. UI Mockup / Wireframe Guide"

    Add-Heading $doc "Week 4 Completion Checklist" 2
    Add-Bullets $doc @(
        "Context Diagram completed.",
        "Use Case Diagram completed.",
        "Level 0 and Level 1 Data Flow Diagrams completed.",
        "Entity-Relationship Diagram completed.",
        "System Architecture Diagram completed.",
        "Process Flow Diagrams completed.",
        "Database design and table fields documented.",
        "UI wireframe guide completed.",
        "Explanation of each diagram included."
    )

    $end = $doc.Range()
    $end.Collapse($wdCollapseEnd)
    $end.InsertBreak($wdPageBreak)

    Add-Heading $doc "WEEK 5 - PROTOTYPE DEVELOPMENT GUIDE" 1
    Add-Paragraph $doc "The objective of Week 5 is to begin prototype development based on the approved Week 4 design. The prototype should demonstrate the main workflow from employee creation, face registration, webcam-based attendance, failed recognition logging, manual correction, employee self-viewing, and DTR report generation."

    Add-Heading $doc "Recommended Technology Stack" 2
    Add-Bullets $doc @(
        "Programming Language: Python",
        "Backend Framework: Django, or FastAPI as an alternative",
        "Facial Recognition: DeepFace with ArcFace",
        "Image Processing: OpenCV",
        "Database: Supabase/PostgreSQL",
        "Frontend: HTML, CSS, JavaScript, or React",
        "Reports: ReportLab or PDF export"
    )

    Add-Heading $doc "Development Environment Setup" 2
    Add-Bullets $doc @(
        "Install Python, VS Code, Git, and a working webcam.",
        "Create a virtual environment using python -m venv venv.",
        "Activate the virtual environment.",
        "Install required packages.",
        "Create a Django or FastAPI project.",
        "Connect the backend to Supabase/PostgreSQL.",
        "Create static, media, template, and application folders."
    )

    Add-Heading $doc "Project Folder Structure" 2
    Add-Paragraph $doc "Recommended folders: config, accounts, employees, attendance, reports, audit, templates, static, and media. The attendance folder should contain face_recognition_service.py and attendance_service.py. The reports folder should contain pdf_service.py. Media folders should include face_profiles, failed_attempts, and reports."

    Add-Heading $doc "Required Packages" 2
    Add-Paragraph $doc "Required packages include django, psycopg2-binary, python-dotenv, opencv-python, deepface, tensorflow, pillow, numpy, pandas, and reportlab. Optional packages include djangorestframework, django-cors-headers, whitenoise, and gunicorn."

    Add-Heading $doc "Database Setup" 2
    Add-Bullets $doc @(
        "Create a Supabase project.",
        "Copy database credentials from Supabase.",
        "Store credentials in a .env file.",
        "Configure Django database settings for PostgreSQL.",
        "Create models for BusinessProfile, Employee, UserAccount, FaceProfile, DeviceStation, AttendanceLog, FailedAttempt, DTRReportLog, and AuditLog.",
        "Run makemigrations and migrate.",
        "Create an administrator account."
    )

    Add-Heading $doc "Backend Module Development Order" 2
    Add-Bullets $doc @(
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
        "Audit logs"
    )

    Add-Heading $doc "Frontend Screen Development Order" 2
    Add-Bullets $doc @(
        "Login screen",
        "Base layout with sidebar",
        "Admin dashboard",
        "Employee list screen",
        "Add/edit employee screen",
        "Face registration screen",
        "Attendance station webcam screen",
        "Attendance logs screen",
        "Failed attempts screen",
        "Manual override screen",
        "DTR report generation screen",
        "Employee portal screen",
        "Device station screen",
        "Audit logs screen"
    )

    Add-Heading $doc "Facial Recognition Integration Plan" 2
    Add-Paragraph $doc "During face registration, the administrator selects an employee, captures a reference face image using the webcam, generates a face embedding using DeepFace with ArcFace, and saves the embedding and image path in Face_Profile. During attendance, the system captures a live face image, generates a new embedding, compares it with registered embeddings, and selects the best match if the distance or confidence threshold is acceptable."

    Add-Heading $doc "Attendance Logging Logic" 2
    Add-Paragraph $doc "If no attendance record exists for the employee on the current date, the system saves the current time as time-in. If a time-in record already exists and time-out is empty, the system saves the current time as time-out. If both time-in and time-out already exist, the system prevents duplicate attendance. Each successful record stores the employee, station, date, time, status, and recognition score."

    Add-Heading $doc "Failed Recognition And Manual Override Logic" 2
    Add-Paragraph $doc "A failed attempt is saved when no face is detected, multiple faces are detected, the confidence score is too low, the face does not match a registered employee, or the station is unauthorized. Manual override is available only to administrators or owners and requires the corrected time, affected employee, attendance date, and reason for correction. Every manual override creates an audit log entry."

    Add-Heading $doc "DTR Report Generation Plan" 2
    Add-Paragraph $doc "The DTR report includes business name, employee name, employee number, department, date range, daily time-in, daily time-out, total hours per day, attendance status, correction indicator, total working days, total rendered hours, generated by, and date generated. ReportLab may be used to generate a downloadable PDF file, and each generated report is recorded in DTR_Report_Log."

    Add-Heading $doc "Security Controls" 2
    Add-Bullets $doc @(
        "Use login authentication for protected pages.",
        "Use hashed passwords.",
        "Apply role-based access control.",
        "Restrict employees to their own records only.",
        "Restrict Attendance Station access to authorized devices.",
        "Do not expose face embeddings in the frontend.",
        "Record sensitive actions in Audit_Log.",
        "Store secrets in environment variables.",
        "Validate forms, date ranges, images, and manual override reasons."
    )

    Add-Heading $doc "Testing Checklist" 2
    Add-Bullets $doc @(
        "Admin and employee login work correctly.",
        "Invalid login is rejected.",
        "Employee cannot access admin pages.",
        "Admin can add, edit, and deactivate employees.",
        "Webcam capture works for face registration.",
        "Face profile is saved successfully.",
        "Registered employee can time-in and time-out.",
        "Duplicate attendance is prevented.",
        "Unknown face creates a failed attempt record.",
        "Manual override requires a reason and creates an audit log.",
        "DTR report is generated as PDF.",
        "Employee can view only personal attendance and DTR records."
    )

    Add-Heading $doc "Expected Week 5 Outputs" 2
    Add-Bullets $doc @(
        "Working Django or FastAPI project.",
        "Connected Supabase/PostgreSQL database.",
        "Created database models and migrations.",
        "Login and role-based access.",
        "Admin dashboard.",
        "Employee management module.",
        "Face registration page.",
        "Attendance station webcam page.",
        "Facial recognition prototype using DeepFace ArcFace.",
        "Attendance time-in/time-out logging.",
        "Failed recognition logging.",
        "Manual override feature.",
        "DTR PDF report generation.",
        "Employee portal.",
        "Audit logs.",
        "Device station management.",
        "Screenshots, sample logs, and sample generated DTR report as proof of completion."
    )

    Add-Heading $doc "Proof Of Completion" 2
    Add-Paragraph $doc "Week 5 is considered completed when the prototype can show that the administrator can add employees, register face profiles, use the webcam station for time-in and time-out, record failed recognition attempts, correct attendance through manual override, generate DTR reports, and allow employees to view only their own records."

    $doc.Save()
    $doc.ExportAsFixedFormat($pdfOut, $wdExportFormatPDF)
    $doc.Close($false)
    Write-Host "Created:"
    Write-Host $docxOut
    Write-Host $pdfOut
}
finally {
    $word.Quit()
}
