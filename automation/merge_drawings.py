import os, json
import pymupdf
from PIL import Image, ImageDraw

D = r"<REPO_ROOT>\05_Drawings"
names = [
    "GA_Assembly_Sheet1_A2.pdf", "GA_Assembly_Sheet2_A2.pdf",
    "GP-101_Pump_Body_A3.pdf", "GP-102_Cover_Front_A3.pdf", "GP-103_Cover_Rear_A3.pdf",
    "GP-104_Gear_Shaft_Drive_A3.pdf", "GP-105_Gear_Shaft_Driven_A3.pdf",
    "GP-106_Bushing_Bronze_A3.pdf", "GP-107_Shaft_Seal_A3.pdf", "GP-108_Dowel_Pin_5x44_A3.pdf",
    "GP-109_Key_5x5x25_A3.pdf", "GP-110_Base_Plate_A3.pdf", "GP-111_Coupling_Half_A3.pdf",
    "GP-112_Coupling_Spider_A3.pdf", "GP-113_Motor_Housing_A3.pdf", "GP-114_Motor_Shaft_A3.pdf",
    "GP-120_Guard_FlatPattern_A3.pdf", "ISO3601_B0850G_ORing_A3.pdf", "GP-HW-001_Hardware_Schedule_A3.pdf",
]
out = pymupdf.open()
meta = []
for n in names:
    p = os.path.join(D, n)
    if not os.path.exists(p):
        print("MISSING", n); continue
    src = pymupdf.open(p); out.insert_pdf(src); src.close()
    meta.append(n)
pkg = os.path.join(D, "GearPump_Drawing_Package.pdf")
out.save(pkg, deflate=True)
npages = len(out); out.close()
print("PACKAGE pages", npages, "expected", len(names), "size", os.path.getsize(pkg))
# contact sheet
doc = pymupdf.open(pkg)
cols = 4; rows = (npages + cols - 1) // cols
tw, th = 560, 400
sheet = Image.new("RGB", (cols * tw, rows * th), "white")
draw = ImageDraw.Draw(sheet)
for i, page in enumerate(doc):
    pix = page.get_pixmap(matrix=pymupdf.Matrix(tw / page.rect.width, th / page.rect.height))
    im = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    x = (i % cols) * tw; y = (i // cols) * th
    sheet.paste(im, (x, y))
    draw.rectangle([x, y, x + tw - 1, y + th - 1], outline=(120, 120, 120), width=1)
    draw.text((x + 6, y + 4), f"{i+1}. {names[i]}", fill=(180, 0, 0))
sheet.save(os.path.join(D, "GearPump_Drawing_Package_contact_sheet.png"))
doc.close()
json.dump({"pages": npages, "sheets": names}, open(os.path.join(D, "package_manifest.json"), "w", encoding="utf-8"), indent=2)
print("contact sheet saved")
