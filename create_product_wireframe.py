from pathlib import Path
from PIL import Image, ImageDraw, ImageFont


OUT = Path("wireframes")
OUT.mkdir(exist_ok=True)
LOGO = Path("static/images/oro-chamber.jpg")


def font(size=24, bold=False):
    candidates = [
        r"C:\Windows\Fonts\arialbd.ttf" if bold else r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibrib.ttf" if bold else r"C:\Windows\Fonts\calibri.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


F_TITLE = font(40, True)
F_H = font(24, True)
F = font(18)
F_S = font(15)
F_XS = font(13)

GREEN = "#0b6b3a"
INK = "#17211c"
MUTED = "#667085"
LINE = "#cfd8d3"
SOFT = "#f4f7f5"
WHITE = "#ffffff"
DARK = "#101513"


def rounded(d, xy, fill=WHITE, outline=LINE, r=16, w=2):
    d.rounded_rectangle(xy, radius=r, fill=fill, outline=outline, width=w)


def text(d, xy, value, f=F, fill=INK, anchor="la"):
    d.text(xy, value, font=f, fill=fill, anchor=anchor)


def line(d, start, end, fill=GREEN, width=3):
    d.line([start, end], fill=fill, width=width)
    # simple arrow head
    x1, y1 = start
    x2, y2 = end
    if abs(x2 - x1) > abs(y2 - y1):
        direction = 1 if x2 > x1 else -1
        d.polygon([(x2, y2), (x2 - 14 * direction, y2 - 8), (x2 - 14 * direction, y2 + 8)], fill=fill)
    else:
        direction = 1 if y2 > y1 else -1
        d.polygon([(x2, y2), (x2 - 8, y2 - 14 * direction), (x2 + 8, y2 - 14 * direction)], fill=fill)


def draw_logo(d, img, x, y, size=42):
    if LOGO.exists():
        logo = Image.open(LOGO).convert("RGB").resize((size, size))
        mask = Image.new("L", (size, size), 0)
        md = ImageDraw.Draw(mask)
        md.ellipse((0, 0, size, size), fill=255)
        img.paste(logo, (x, y), mask)
    else:
        d.ellipse((x, y, x + size, y + size), fill=GREEN)
        text(d, (x + size / 2, y + size / 2), "OC", font(14, True), WHITE, "mm")


def mini_screen(d, img, x, y, title, subtitle, blocks, kind="admin"):
    w, h = 390, 280
    rounded(d, (x, y, x + w, y + h), WHITE, "#b8c4be", 18, 2)
    d.rectangle((x, y, x + w, y + 46), fill=SOFT, outline="#b8c4be")
    draw_logo(d, img, x + 14, y + 8, 30)
    text(d, (x + 52, y + 16), title, F_S, INK)
    text(d, (x + 18, y + 68), subtitle, F_S, MUTED)
    if kind == "admin":
        d.rectangle((x + 18, y + 100, x + 98, y + h - 18), fill=DARK)
        yy = y + 116
        for _ in range(5):
            d.rounded_rectangle((x + 32, yy, x + 84, yy + 9), radius=4, fill="#dce6e0")
            yy += 26
        bx = x + 118
        by = y + 102
        for label in blocks[:6]:
            rounded(d, (bx, by, bx + 115, by + 46), "#f8faf9", "#d9e1dd", 8, 1)
            text(d, (bx + 10, by + 14), label, F_XS, INK)
            bx += 125
            if bx + 115 > x + w - 18:
                bx = x + 118
                by += 58
    elif kind == "station":
        d.rectangle((x + 22, y + 92, x + 224, y + 218), fill="#111a16")
        d.ellipse((x + 90, y + 122, x + 156, y + 188), outline=GREEN, width=4)
        rounded(d, (x + 245, y + 102, x + 356, y + 150), GREEN, GREEN, 8, 1)
        text(d, (x + 300, y + 127), "Time-In", F_XS, WHITE, "mm")
        rounded(d, (x + 245, y + 168, x + 356, y + 216), DARK, DARK, 8, 1)
        text(d, (x + 300, y + 193), "Time-Out", F_XS, WHITE, "mm")
    elif kind == "form":
        yy = y + 104
        for label in blocks[:4]:
            text(d, (x + 24, yy - 18), label, F_XS, MUTED)
            rounded(d, (x + 24, yy, x + w - 24, yy + 28), "#fbfdfc", LINE, 6, 1)
            yy += 52
        rounded(d, (x + 24, y + h - 52, x + 150, y + h - 20), GREEN, GREEN, 8, 1)
        text(d, (x + 87, y + h - 36), "Submit", F_XS, WHITE, "mm")
    else:
        yy = y + 102
        for label in blocks[:5]:
            rounded(d, (x + 22, yy, x + w - 22, yy + 28), "#f8faf9", LINE, 6, 1)
            text(d, (x + 34, yy + 8), label, F_XS, INK)
            yy += 38
    return (x, y, x + w, y + h)


def main():
    img = Image.new("RGB", (1800, 1580), "#eef3f0")
    d = ImageDraw.Draw(img)
    text(d, (50, 42), "Oro Chamber DTR Attendance Monitoring System - Prototype Wireframe", F_TITLE, INK)
    text(d, (52, 92), "Finished-product screen map based on the implemented Django prototype", F, MUTED)
    draw_logo(d, img, 1650, 28, 78)

    screens = [
        mini_screen(d, img, 60, 150, "1. Landing Page", "Product entry for SME owners", ["Hero", "Features", "Problem/Solution"], "list"),
        mini_screen(d, img, 505, 150, "2. Login Page", "Role-based access", ["Username", "Password", "Role redirect"], "form"),
        mini_screen(d, img, 950, 150, "3. Admin Dashboard", "Operational summary", ["Employees", "Present", "Failed", "Reports", "Quick Actions"], "admin"),
        mini_screen(d, img, 1395, 150, "4. Employee Mgmt", "Admin employee records", ["Search", "Add/Edit", "Status", "Face link"], "list"),
        mini_screen(d, img, 60, 520, "5. Face Registration", "Capture five samples", ["Employee", "Webcam/Image", "Demo Seed", "Save"], "form"),
        mini_screen(d, img, 505, 520, "6. Attendance Station", "Authorized webcam DTR", ["Time-In", "Time-Out"], "station"),
        mini_screen(d, img, 950, 520, "7. Attendance Logs", "Successful scan records", ["Date", "Employee", "Time-In", "Time-Out", "Status"], "list"),
        mini_screen(d, img, 1395, 520, "8. Failed Attempts", "Review failed scans", ["Captured Time", "Reason", "Score", "Review"], "list"),
        mini_screen(d, img, 60, 890, "9. Manual Override", "Admin correction", ["Employee", "Date", "Time", "Reason"], "form"),
        mini_screen(d, img, 505, 890, "10. DTR Reports", "Printable PDF export", ["Employee", "Date Range", "Preview/Export"], "form"),
        mini_screen(d, img, 950, 890, "11. Employee Portal", "Own records only", ["My Attendance", "My DTR", "Download"], "list"),
        mini_screen(d, img, 1395, 890, "12. Audit + Stations", "Traceability and device control", ["Audit Trail", "Station ID", "Token", "Authorized"], "list"),
    ]

    # Workflow arrows
    for i in range(3):
        line(d, (screens[i][2] + 12, 290), (screens[i + 1][0] - 12, 290))
    line(d, (255, 430), (255, 520))
    line(d, (700, 430), (700, 520))
    line(d, (1145, 430), (1145, 520))
    line(d, (1590, 430), (1590, 520))
    for i in range(4, 7):
        line(d, (screens[i][2] + 12, 660), (screens[i + 1][0] - 12, 660))
    line(d, (255, 800), (255, 890))
    line(d, (700, 800), (700, 890))
    line(d, (1145, 800), (1145, 890))
    line(d, (1590, 800), (1590, 890))
    for i in range(8, 11):
        line(d, (screens[i][2] + 12, 1030), (screens[i + 1][0] - 12, 1030))

    rounded(d, (60, 1265, 1740, 1485), WHITE, LINE, 14, 2)
    text(d, (90, 1295), "Prototype Completion Flow", F_H, INK)
    bullets = [
        "Admin logs in -> adds employee -> enrolls face profile -> station records Time-In/Time-Out.",
        "Recognized scans create Attendance_Log records; unrecognized scans create Failed_Attempt records.",
        "Admin reviews failed attempts, applies manual override when valid, and exports DTR PDF reports.",
        "Employee portal is restricted to the logged-in employee's own attendance and DTR records.",
    ]
    y = 1336
    for item in bullets:
        d.ellipse((92, y + 5, 102, y + 15), fill=GREEN)
        text(d, (116, y), item, F, INK)
        y += 36

    png = OUT / "oro_chamber_finished_product_wireframe.png"
    pdf = OUT / "oro_chamber_finished_product_wireframe.pdf"
    img.save(png, quality=95)
    img.save(pdf, "PDF", resolution=100)
    print(png.resolve())
    print(pdf.resolve())


if __name__ == "__main__":
    main()
