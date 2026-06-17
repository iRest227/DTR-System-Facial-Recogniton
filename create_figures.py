from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
import math
import textwrap


OUT = Path("figures")
OUT.mkdir(exist_ok=True)


def font(size=24, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_TITLE = font(38, True)
F_H = font(24, True)
F = font(21)
F_S = font(18)
F_XS = font(15)

INK = "#203040"
BLUE = "#d8ecff"
BLUE_D = "#2f6fa3"
GREEN = "#dff4e7"
GREEN_D = "#348b56"
YELLOW = "#fff3cc"
YELLOW_D = "#b17b16"
RED = "#ffe3e3"
RED_D = "#b84e4e"
GRAY = "#f3f5f7"
GRAY_D = "#667085"
PURPLE = "#efe7ff"
PURPLE_D = "#7156a5"


def canvas(title, size=(1800, 1200)):
    img = Image.new("RGB", size, "white")
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size[0], 88], fill="#f4f8fb")
    d.text((40, 22), title, fill=INK, font=F_TITLE)
    return img, d


def wrap_text(text, fnt, width):
    lines = []
    for part in str(text).split("\n"):
        words = part.split()
        if not words:
            lines.append("")
            continue
        line = ""
        for word in words:
            trial = (line + " " + word).strip()
            if fnt.getbbox(trial)[2] <= width:
                line = trial
            else:
                if line:
                    lines.append(line)
                line = word
        if line:
            lines.append(line)
    return lines


def box(d, xy, text, fill=GRAY, outline=GRAY_D, fnt=F, radius=16):
    x1, y1, x2, y2 = xy
    d.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=3)
    lines = wrap_text(text, fnt, x2 - x1 - 28)
    heights = [fnt.getbbox(line)[3] - fnt.getbbox(line)[1] for line in lines]
    total = sum(heights) + 7 * (len(lines) - 1)
    y = y1 + (y2 - y1 - total) / 2
    for line, h in zip(lines, heights):
        w = fnt.getbbox(line)[2]
        d.text((x1 + (x2 - x1 - w) / 2, y), line, fill=INK, font=fnt)
        y += h + 7


def label(d, xy, text, fnt=F_S, fill=INK, anchor="mm"):
    d.text(xy, text, fill=fill, font=fnt, anchor=anchor)


def arrow(d, start, end, color=INK, width=4, text=None, text_offset=(0, 0), both=False):
    d.line([start, end], fill=color, width=width)
    def head(a, b):
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        size = 16
        pts = [
            b,
            (b[0] - size * math.cos(ang - 0.45), b[1] - size * math.sin(ang - 0.45)),
            (b[0] - size * math.cos(ang + 0.45), b[1] - size * math.sin(ang + 0.45)),
        ]
        d.polygon(pts, fill=color)
    head(start, end)
    if both:
        head(end, start)
    if text:
        mx = (start[0] + end[0]) / 2 + text_offset[0]
        my = (start[1] + end[1]) / 2 + text_offset[1]
        pad = 6
        bb = d.textbbox((mx, my), text, font=F_XS, anchor="mm")
        d.rounded_rectangle([bb[0]-pad, bb[1]-pad, bb[2]+pad, bb[3]+pad], radius=8, fill="white", outline="#d0d5dd")
        d.text((mx, my), text, fill=INK, font=F_XS, anchor="mm")


def actor(d, center, name):
    x, y = center
    d.ellipse([x-28, y-78, x+28, y-22], outline=INK, width=4)
    d.line([(x, y-22), (x, y+58)], fill=INK, width=4)
    d.line([(x-50, y+8), (x+50, y+8)], fill=INK, width=4)
    d.line([(x, y+58), (x-42, y+112)], fill=INK, width=4)
    d.line([(x, y+58), (x+42, y+112)], fill=INK, width=4)
    label(d, (x, y+150), name, F_H)


def save(img, name):
    img.save(OUT / name, quality=95)


def context_diagram():
    img, d = canvas("Figure 1. Context Diagram")
    box(d, (570, 430, 1230, 730), "Cloud-Based Facial Recognition\nDTR Attendance Monitoring System", BLUE, BLUE_D, F_H, 22)
    box(d, (80, 440, 360, 640), "Administrator /\nOwner", GREEN, GREEN_D, F_H)
    box(d, (1440, 430, 1720, 630), "Employee", YELLOW, YELLOW_D, F_H)
    box(d, (720, 900, 1080, 1080), "Attendance Station\nAuthorized Laptop/Desktop Webcam", PURPLE, PURPLE_D, F_H)
    arrow(d, (360, 500), (570, 500), text="employee data, reports,\nmanual override", text_offset=(0, -55))
    arrow(d, (570, 610), (360, 610), text="logs, reports,\naudit records", text_offset=(0, 55))
    arrow(d, (1230, 500), (1440, 500), text="attendance/DTR\nview request", text_offset=(0, -55))
    arrow(d, (1440, 610), (1230, 610), text="own attendance\nand DTR records", text_offset=(0, 55))
    arrow(d, (900, 900), (900, 730), text="face image, station ID,\ntime-in/out action", text_offset=(150, 0))
    arrow(d, (1010, 730), (1010, 900), text="recognition result,\nconfirmation/failure", text_offset=(180, 0))
    save(img, "01_context_diagram.png")


def use_case():
    img, d = canvas("Figure 2. Use Case Diagram")
    d.rounded_rectangle([340, 140, 1480, 1100], radius=24, outline=BLUE_D, width=4, fill="#fbfdff")
    label(d, (900, 180), "System Boundary", F_H)
    actor(d, (120, 350), "Administrator /\nOwner")
    actor(d, (1680, 420), "Employee")
    actor(d, (120, 830), "Attendance\nStation")
    cases = [
        (580, 270, "Admin Login"), (900, 270, "Employee Management"), (1220, 270, "Face Registration"),
        (580, 430, "Attendance Logs"), (900, 430, "Failed Recognition Logs"), (1220, 430, "Manual Override"),
        (580, 590, "DTR Report Generation"), (900, 590, "Audit Logs"), (1220, 590, "Device Station Management"),
        (580, 820, "Facial Recognition Attendance"), (900, 820, "Record Time-In/Time-Out"), (1220, 820, "Employee Portal"),
        (900, 990, "Record Failed Attempt"),
    ]
    for x, y, t in cases:
        d.ellipse([x-140, y-48, x+140, y+48], fill=GRAY, outline=GRAY_D, width=3)
        label(d, (x, y), t, F_S)
    # Association lines are intentionally plain in UML use case diagrams.
    for target in [(580,270),(900,270),(1220,270),(580,430),(900,430),(1220,430),(580,590),(900,590),(1220,590)]:
        d.line([(255, 350), target], fill="#56616f", width=2)
    for target in [(1220,820),(580,590)]:
        d.line([(1530, 420), target], fill="#56616f", width=2)
    for target in [(580,820),(900,820),(900,990)]:
        d.line([(255, 830), target], fill="#56616f", width=2)
    arrow(d, (720, 820), (760, 820), text="<<include>>", text_offset=(0, -30), width=2)
    arrow(d, (900, 942), (900, 870), text="<<extend>>", text_offset=(110, 0), width=2)
    # Redraw use cases so association lines stay behind labels.
    for x, y, t in cases:
        d.ellipse([x-140, y-48, x+140, y+48], fill=GRAY, outline=GRAY_D, width=3)
        label(d, (x, y), t, F_S)
    arrow(d, (720, 820), (760, 820), text="<<include>>", text_offset=(0, -30), width=2)
    arrow(d, (900, 942), (900, 870), text="<<extend>>", text_offset=(110, 0), width=2)
    save(img, "02_use_case_diagram.png")


def dfd_level0():
    img, d = canvas("Figure 3. Level 0 Data Flow Diagram")
    box(d, (630, 420, 1170, 710), "0.0\nFacial Recognition DTR System", BLUE, BLUE_D, F_H)
    for xy, t in [((70, 260, 360, 430), "Administrator /\nOwner"), ((1440, 260, 1730, 430), "Employee"), ((70, 800, 360, 980), "Attendance\nStation")]:
        box(d, xy, t, YELLOW, YELLOW_D, F_H)
    stores = [
        (560, 160, "D1 Employee"), (850, 160, "D2 User_Account"), (1140, 160, "D3 Face_Profile"),
        (510, 945, "D4 Attendance_Log"), (820, 945, "D5 Failed_Attempt"), (1140, 945, "D6 Reports/Audit/Device"),
    ]
    for x, y, t in stores:
        d.rectangle([x-130, y-38, x+130, y+38], outline=GRAY_D, width=3, fill=GRAY)
        label(d, (x, y), t, F_S)
        arrow(d, (x, y+38), (900, 710), color="#56616f", width=2, both=True)
    arrow(d, (360, 345), (630, 500), text="management data,\nmanual override,\nreport request", text_offset=(5, -45))
    arrow(d, (630, 600), (360, 405), text="logs, employee records,\nreports", text_offset=(0, 55))
    arrow(d, (1170, 500), (1440, 345), text="own records request", text_offset=(15, -45))
    arrow(d, (1440, 405), (1170, 610), text="attendance/DTR result", text_offset=(0, 55))
    arrow(d, (360, 890), (630, 650), text="face image,\nstation ID", text_offset=(0, 40))
    arrow(d, (630, 545), (360, 805), text="success/failure", text_offset=(0, -45))
    save(img, "03_dfd_level_0.png")


def dfd_level1():
    img, d = canvas("Figure 4. Level 1 Data Flow Diagram")
    processes = [
        (270, 210, "1.0\nUser Authentication", GREEN, GREEN_D),
        (650, 210, "2.0\nEmployee Management", BLUE, BLUE_D),
        (1030, 210, "3.0\nFace Registration", PURPLE, PURPLE_D),
        (1410, 210, "4.0\nFacial Recognition\nAttendance", YELLOW, YELLOW_D),
        (270, 540, "5.0\nAttendance Log\nMonitoring", BLUE, BLUE_D),
        (650, 540, "6.0\nFailed Recognition\nMonitoring", RED, RED_D),
        (1030, 540, "7.0\nManual Override", GREEN, GREEN_D),
        (1410, 540, "8.0\nDTR Report\nGeneration", PURPLE, PURPLE_D),
        (840, 845, "9.0\nAudit Logging", GRAY, GRAY_D),
    ]
    for x, y, t, fill, out in processes:
        box(d, (x-145, y-70, x+145, y+70), t, fill, out, F_S)
    stores = [
        (270, 1050, "User_Account"), (500, 1050, "Employee"),
        (730, 1050, "Face_Profile"), (960, 1050, "Device_Station"),
        (1190, 1050, "Attendance_Log"), (1420, 1050, "Failed_Attempt"),
        (1650, 1050, "DTR_Report_Log / Audit_Log"),
    ]
    for x, y, t in stores:
        d.rectangle([x-105, y-35, x+105, y+35], outline=GRAY_D, width=3, fill=GRAY)
        label(d, (x, y), t, F_XS)
    links = [
        ((270,280),(270,1015),"credentials"),
        ((650,280),(500,1015),"employee data"),
        ((1030,280),(730,1015),"face profile"),
        ((1410,280),(730,1015),"compare face"),
        ((1410,280),(960,1015),"station ID"),
        ((1410,280),(1190,1015),"time-in/out"),
        ((650,610),(1420,1015),"failed image/log"),
        ((270,610),(1190,1015),"view logs"),
        ((1030,610),(1190,1015),"correction"),
        ((1410,610),(1650,1015),"report record"),
        ((840,915),(1650,1015),"audit entry"),
    ]
    for p, s, txt in links:
        arrow(d, p, s, color="#56616f", width=2, both=True, text=txt)
    arrow(d, (1150, 210), (1265, 210), text="registered embeddings", width=2, text_offset=(0, -25))
    arrow(d, (1175, 540), (1265, 540), text="attendance data", width=2, text_offset=(0, -25))
    arrow(d, (1030, 610), (840, 775), text="manual override action", width=2)
    # Redraw nodes after connectors to keep labels readable.
    for x, y, t, fill, out in processes:
        box(d, (x-145, y-70, x+145, y+70), t, fill, out, F_S)
    for x, y, t in stores:
        d.rectangle([x-105, y-35, x+105, y+35], outline=GRAY_D, width=3, fill=GRAY)
        label(d, (x, y), t, F_XS)
    save(img, "04_dfd_level_1.png")


def erd():
    img, d = canvas("Figure 5. Entity-Relationship Diagram")
    entities = {
        "Business_Profile": (730, 130, 1070, 245, "business_id PK"),
        "Employee": (250, 355, 590, 500, "employee_id PK\nbusiness_id FK"),
        "User_Account": (730, 355, 1070, 520, "user_id PK\nbusiness_id FK\nemployee_id FK"),
        "Device_Station": (1210, 355, 1550, 500, "station_id PK\nbusiness_id FK"),
        "Face_Profile": (80, 650, 420, 795, "face_profile_id PK\nemployee_id FK"),
        "Attendance_Log": (500, 650, 860, 825, "attendance_id PK\nemployee_id FK\nstation_id FK"),
        "Failed_Attempt": (940, 650, 1320, 825, "failed_attempt_id PK\nstation_id FK\npossible_employee_id FK"),
        "DTR_Report_Log": (350, 940, 710, 1095, "report_id PK\nemployee_id FK\ngenerated_by FK"),
        "Audit_Log": (910, 940, 1250, 1095, "audit_id PK\nuser_id FK"),
    }
    for name, (x1, y1, x2, y2, fields) in entities.items():
        d.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=GRAY, outline=GRAY_D, width=3)
        d.rectangle([x1, y1, x2, y1+42], fill=BLUE, outline=GRAY_D, width=3)
        label(d, ((x1+x2)//2, y1+22), name, F_S)
        for i, line in enumerate(fields.split("\n")):
            d.text((x1+18, y1+58+i*26), line, fill=INK, font=F_XS)
    def mid(name, side):
        x1,y1,x2,y2,_ = entities[name]
        return {"l":(x1,(y1+y2)//2),"r":(x2,(y1+y2)//2),"t":((x1+x2)//2,y1),"b":((x1+x2)//2,y2)}[side]
    rels = [
        ("Business_Profile","b","Employee","t","1:M"),
        ("Business_Profile","b","User_Account","t","1:M"),
        ("Business_Profile","r","Device_Station","t","1:M"),
        ("Employee","l","Face_Profile","t","1:1"),
        ("Employee","r","User_Account","l","1:0..1"),
        ("Employee","b","Attendance_Log","t","1:M"),
        ("Device_Station","b","Attendance_Log","r","1:M"),
        ("Device_Station","b","Failed_Attempt","t","1:M"),
        ("Employee","b","Failed_Attempt","l","0..1:M"),
        ("Employee","b","DTR_Report_Log","t","1:M"),
        ("User_Account","b","Audit_Log","t","1:M"),
        ("User_Account","b","DTR_Report_Log","r","generates"),
    ]
    for a, sa, b, sb, txt in rels:
        arrow(d, mid(a,sa), mid(b,sb), color="#56616f", width=2, both=True, text=txt)
    # Redraw entities after relationship lines for readability.
    for name, (x1, y1, x2, y2, fields) in entities.items():
        d.rounded_rectangle([x1, y1, x2, y2], radius=12, fill=GRAY, outline=GRAY_D, width=3)
        d.rectangle([x1, y1, x2, y1+42], fill=BLUE, outline=GRAY_D, width=3)
        label(d, ((x1+x2)//2, y1+22), name, F_S)
        for i, line in enumerate(fields.split("\n")):
            d.text((x1+18, y1+58+i*26), line, fill=INK, font=F_XS)
    label(d, (1470, 900), "Legend: PK = Primary Key, FK = Foreign Key,\n1:M = one-to-many, 1:1 = one-to-one", F_XS)
    save(img, "05_erd.png")


def architecture():
    img, d = canvas("Figure 6. System Architecture")
    bands = [
        (80, 160, 1720, 330, "Presentation Layer", "#eef7ff"),
        (80, 420, 1720, 690, "Application Layer", "#f1fff5"),
        (80, 790, 1720, 1050, "Data Layer", "#fff9e8"),
    ]
    for x1,y1,x2,y2,t,fill in bands:
        d.rounded_rectangle([x1,y1,x2,y2], radius=20, fill=fill, outline="#c7d2df", width=3)
        label(d, (170, y1+35), t, F_H, anchor="lm")
    for i, t in enumerate(["Admin Dashboard", "Employee Portal", "Attendance Station\nWebcam Page"]):
        box(d, (340+i*420, 205, 640+i*420, 305), t, BLUE, BLUE_D, F_S)
    for i, t in enumerate(["Django/FastAPI Backend", "DeepFace ArcFace\nRecognition Service", "OpenCV Image\nCapture/Processing"]):
        box(d, (230+i*480, 505, 570+i*480, 640), t, GREEN, GREEN_D, F_S)
    for i, t in enumerate(["Supabase/PostgreSQL\nDatabase", "Media Storage\nFace/Failed Images", "PDF Report Storage"]):
        box(d, (250+i*470, 875, 610+i*470, 990), t, YELLOW, YELLOW_D, F_S)
    for x in [490, 910, 1330]:
        arrow(d, (x,330), (x,505), text="HTTP request/response", width=3)
        arrow(d, (x,640), (x,875), text="query/save files", width=3)
    arrow(d, (570,572), (710,572), text="face image", width=3)
    arrow(d, (1050,572), (1190,572), text="processed frame", width=3)
    save(img, "06_system_architecture.png")


def process_flow():
    img, d = canvas("Figure 7. Attendance Time-In/Time-Out Process Flow", (1800, 1300))
    steps = [
        (900, 150, "Start: Employee uses\nAttendance Station", BLUE, BLUE_D),
        (900, 300, "Capture face using\nwebcam", GRAY, GRAY_D),
        (900, 450, "Validate authorized\ndevice station", GRAY, GRAY_D),
        (900, 600, "Generate face embedding\nusing ArcFace", GRAY, GRAY_D),
        (900, 750, "Compare with stored\nFace_Profile records", GRAY, GRAY_D),
        (900, 900, "Face matched?", YELLOW, YELLOW_D),
        (520, 1060, "Save Failed_Attempt\nand show failure", RED, RED_D),
        (1280, 1060, "Check today's\nAttendance_Log", GREEN, GREEN_D),
        (1280, 1210, "Record time-in/time-out\nor reject duplicate", GREEN, GREEN_D),
    ]
    for x,y,t,fill,out in steps:
        box(d, (x-180,y-55,x+180,y+55), t, fill, out, F_S)
    for a,b in [((900,205),(900,245)),((900,355),(900,395)),((900,505),(900,545)),((900,655),(900,695)),((900,805),(900,845))]:
        arrow(d,a,b)
    arrow(d, (780,930), (610,1020), text="No", text_offset=(-20,-15))
    arrow(d, (1020,930), (1190,1020), text="Yes", text_offset=(20,-15))
    arrow(d, (1280,1115), (1280,1155))
    save(img, "07_attendance_process_flow.png")


def support_flows():
    img, d = canvas("Figure 8. Face Registration, Manual Override, and DTR Report Flows", (1800, 1300))
    columns = [
        (300, "Face Registration", ["Admin selects employee", "Capture reference face", "Generate ArcFace embedding", "Save Face_Profile", "Mark registration active"], PURPLE, PURPLE_D),
        (900, "Manual Override", ["Admin selects attendance", "Edit time-in/time-out", "Enter correction reason", "Update Attendance_Log", "Save Audit_Log entry"], GREEN, GREEN_D),
        (1500, "DTR Report Generation", ["Select employee/date range", "Retrieve attendance logs", "Calculate total hours", "Generate PDF report", "Save DTR_Report_Log"], YELLOW, YELLOW_D),
    ]
    for x, title, items, fill, out in columns:
        label(d, (x, 155), title, F_H)
        y = 260
        last = None
        for idx, item in enumerate(items, start=1):
            box(d, (x-205, y-50, x+205, y+50), f"{idx}. {item}", fill, out, F_S)
            if last:
                arrow(d, last, (x, y-50))
            last = (x, y+50)
            y += 170
    save(img, "08_support_process_flows.png")


def ui_wireframes():
    img, d = canvas("Figure 9. UI Mockup / Wireframe Guide", (1800, 1200))
    screens = [
        (80, 150, "Admin Login", ["Email", "Password", "Login"]),
        (500, 150, "Admin Dashboard", ["Total Employees", "Today Time-In", "Failed Attempts", "Recent Logs"]),
        (920, 150, "Employee Management", ["Search", "Employee Table", "Add/Edit"]),
        (1340, 150, "Face Registration", ["Employee Selector", "Webcam Preview", "Capture/Save"]),
        (80, 530, "Attendance Station", ["Webcam Preview", "Scan Button", "Recognition Result"]),
        (500, 530, "Attendance Logs", ["Date Filter", "Employee Filter", "Log Table", "Override"]),
        (920, 530, "DTR Reports", ["Employee", "Date Range", "Generate PDF"]),
        (1340, 530, "Employee Portal", ["My Attendance", "My DTR", "Profile"]),
    ]
    for x,y,title,items in screens:
        d.rounded_rectangle([x,y,x+360,y+285], radius=12, fill="#ffffff", outline="#98a2b3", width=3)
        d.rectangle([x,y,x+360,y+52], fill=BLUE, outline="#98a2b3", width=3)
        label(d, (x+180,y+27), title, F_S)
        yy = y+78
        for item in items:
            d.rounded_rectangle([x+28, yy, x+332, yy+38], radius=7, fill=GRAY, outline="#d0d5dd", width=2)
            d.text((x+45, yy+9), item, fill=INK, font=F_XS)
            yy += 52
    save(img, "09_ui_wireframes.png")


if __name__ == "__main__":
    context_diagram()
    use_case()
    dfd_level0()
    dfd_level1()
    erd()
    architecture()
    process_flow()
    support_flows()
    ui_wireframes()
    print("Created 9 figure files in", OUT.resolve())
