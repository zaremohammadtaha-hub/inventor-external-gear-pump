"""Overlay titles/stage captions/progress bar on animation v2 frames and encode 1080p30 MP4."""
import os, json, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
import imageio_ffmpeg

WORK = r"<WORKSPACE>\work\gear_pump"
PRES = r"<REPO_ROOT>\04_Presentation"
SRC = os.path.join(WORK, "frames_v2")
DST = os.path.join(WORK, "frames_v2_ov")
os.makedirs(DST, exist_ok=True)
for f in glob.glob(os.path.join(DST, "*.png")):
    os.remove(f)
plan = json.load(open(os.path.join(WORK, "anim_v2_plan.json")))
FPS = plan["fps"]; NF = plan["frames"]; T = plan["duration_s"]

F_TITLE = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 34)
F_STEP = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 27)
F_SUB = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 19)
F_SMALL = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 16)
F_BADGE = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 16)

STAGES = [
    (0.0, 0.5, "GEAR PUMP ASSEMBLY SEQUENCE", "External gear pump · coupling guard · motor base · Autodesk Inventor 2027", "INTRO"),
    (0.5, 4.0, "STEP 1 / 5  —  PUMP SUBASSEMBLY", "Body + covers + DA spur gears + bushings + O-rings + seal + pins + 6 × M6 cover bolts", "01"),
    (4.0, 6.2, "STEP 2 / 5  —  JAW COUPLING", "2 × coupling half (Ø32×24, bore Ø14 H7, keyway) + NBR spider + 2 × keys 5×5×25", "02"),
    (6.2, 9.0, "STEP 3 / 5  —  MOTOR", "Simplified motor housing (Al 6061, Ø96×136, fins, terminal box) + shaft Ø14 g6 × 125", "03"),
    (9.0, 11.4, "STEP 4 / 5  —  COUPLING GUARD", "Sheet metal U-guard 150×100×80, t=2, R=2, custom style GP_Guard_2mm_R2, vent slot patterns", "04"),
    (11.4, 14.6, "STEP 5 / 5  —  MOUNTING HARDWARE", "4 × M8×30 pump + 4 × M8×45 motor + 8 × M5×25 guard, with ISO 7089 washers & ISO 4032 nuts", "05"),
    (14.6, 99.0, "ASSEMBLY COMPLETE", "14.905 kg · 26 unique parts · 88 standard hardware pieces · zero unintended interference", "OK"),
]

def stage_at(t):
    for s in STAGES:
        if s[0] <= t < s[1]:
            return s
    return STAGES[-1]

def rr(draw, box, radius, fill):
    draw.rounded_rectangle(box, radius=radius, fill=fill)

for f in range(NF):
    p = os.path.join(SRC, f"f_{f:04d}.png")
    if not os.path.exists(p):
        continue
    im = Image.open(p).convert("RGBA")
    W, H = im.size
    ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(ov)
    t = f / FPS
    s = stage_at(t)
    # top-left title panel
    x0, y0, w, h = 42, 36, 1160, 148
    rr(d, [x0, y0, x0 + w, y0 + h], 14, (10, 26, 42, 185))
    # accent bar
    d.rectangle([x0, y0 + 14, x0 + 7, y0 + h - 14], fill=(0, 190, 255, 255))
    d.text((x0 + 24, y0 + 14), s[2], font=F_TITLE, fill=(255, 255, 255, 240))
    d.text((x0 + 24, y0 + 64), s[3], font=F_STEP, fill=(92, 214, 255, 255))
    d.text((x0 + 24, y0 + 106), "AUTODESK INVENTOR PROFESSIONAL 2027  ·  GEAR PUMP GP-100  ·  REV A", font=F_SUB, fill=(214, 228, 240, 235))
    # top-right badge
    bw, bh = 430, 64
    bx = W - bw - 42
    rr(d, [bx, 40, bx + bw, 40 + bh], 12, (10, 26, 42, 170))
    d.text((bx + 18, 48), "GEAR PUMP GP-100  |  26 UNIQUE PARTS", font=F_BADGE, fill=(255, 255, 255, 235))
    d.text((bx + 18, 72), "ASSEMBLY SEQUENCE  ·  1920 × 1080  ·  30 fps", font=F_SMALL, fill=(150, 220, 255, 235))
    # stage chip with number
    num = s[4]
    rr(d, [bx + bw - 80, 48, bx + bw - 12, 96], 10, (0, 140, 200, 220))
    tw = d.textlength(num, font=F_TITLE)
    d.text((bx + bw - 46 - tw / 2, 50), num, font=F_TITLE, fill=(255, 255, 255, 255))
    # bottom progress bar
    px0, px1, py = 60, W - 60, H - 46
    rr(d, [px0 - 8, py - 22, px1 + 8, py + 24], 12, (10, 26, 42, 170))
    d.rounded_rectangle([px0, py - 4, px1, py + 4], radius=4, fill=(255, 255, 255, 55))
    prog = max(0.0, min(1.0, t / T))
    d.rounded_rectangle([px0, py - 4, px0 + (px1 - px0) * prog, py + 4], radius=4, fill=(0, 190, 255, 255))
    # stage boundaries ticks & labels
    bounds = [s0[0] for s0 in STAGES[1:]] + [T]
    labels = ["INTRO", "PUMP", "COUPLING", "MOTOR", "GUARD", "HARDWARE", "COMPLETE"]
    prev = 0.0
    for i, b in enumerate(bounds):
        xx = px0 + (px1 - px0) * b / T
        d.line([xx, py - 10, xx, py + 10], fill=(10, 26, 42, 230), width=2)
        mid = px0 + (px1 - px0) * (prev + b) / 2.0 / T
        tw = d.textlength(labels[i], font=F_SMALL)
        col = (120, 235, 255, 255) if prev <= t < b else (210, 220, 230, 190)
        d.text((mid - tw / 2, py - 33), labels[i], font=F_SMALL, fill=col)
        prev = b
    d.text((px0, py + 12), f"t = {t:04.1f} s / {T:.1f} s", font=F_SMALL, fill=(220, 232, 242, 230))
    tw = d.textlength("ASSEMBLY SEQUENCE  ·  AUTODESK INVENTOR 2027", font=F_SMALL)
    d.text((px1 - tw, py + 12), "ASSEMBLY SEQUENCE  ·  AUTODESK INVENTOR 2027", font=F_SMALL, fill=(220, 232, 242, 230))
    out = Image.alpha_composite(im, ov).convert("RGB")
    out.save(os.path.join(DST, f"f_{f:04d}.png"))
    if f % 40 == 0:
        print("overlay", f)

ff = imageio_ffmpeg.get_ffmpeg_exe()
mp4 = os.path.join(PRES, "GearPump_Assembly_Sequence_1080p30.mp4")
cmd = [ff, "-y", "-framerate", str(FPS), "-i", os.path.join(DST, "f_%04d.png"),
       "-vf", "fps=30,fade=t=in:st=0:d=0.45,fade=t=out:st=15.2:d=0.8",
       "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4]
r = subprocess.run(cmd, capture_output=True, text=True)
print("ffmpeg rc", r.returncode, r.stderr[-250:])
# also copy old file name to new for compatibility
import shutil
shutil.copyfile(mp4, os.path.join(PRES, "GearPump_Assembly_1080p.mp4"))
print("DONE", mp4, os.path.getsize(mp4))
