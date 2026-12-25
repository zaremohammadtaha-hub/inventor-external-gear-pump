"""Shared helpers for the Gear Pump drawing package (inv_fast_draw based)."""
import os, sys, time, json
sys.path.insert(0, r"<WORKSPACE>\scripts\gear_pump")
from gp_common import *
import inv_fast_draw as fd
import inv_drawing_kit as kit
import pymupdf


def bind_app(a):
    fd.bind(a)
    return a


def make_sheet(title, partno, desc, author="OpenCode", size='A3', rev="A"):
    d, s = fd.new_sheet(title, partno, desc, rev=rev, author=author)
    try:
        ps = d.PropertySets.Item("Design Tracking Properties")
        for k, v in [("Designer", author), ("Company", "Gear Pump Project"), ("Checked By", "QA Review"), ("Approved By", "Project Lead"), ("Keywords", "Gear Pump; ISO; First Angle")]:
            try: ps.Item(k).Value = v
            except Exception: pass
    except Exception:
        pass
    if size == 'A2':
        try:
            s.Size = C.kA2DrawingSheetSize
            print("  sheet size -> A2", round(s.Width, 2), round(s.Height, 2))
        except Exception as e:
            print("  A2 size warn", str(e)[:80])
    elif size == 'A3':
        try: s.Size = C.kA3DrawingSheetSize
        except Exception: pass
    try: s.Name = title[:28]
    except Exception: pass
    return d, s


from xml.sax.saxutils import escape as _xml_escape
def gn(s, x, y, text, size=0.26):
    """General note with XML font-size override (text escaped for Inventor's note XML)."""
    txt = f"<StyleOverride FontSize='{size}'>{_xml_escape(str(text))}</StyleOverride>"
    try:
        s.DrawingNotes.GeneralNotes.AddFitted(fd.p2(x, y), txt)
    except Exception as e:
        print("  gn warn", str(e)[:80], text[:40])


def table(s, x, y, title, headers, rows, widths=None, size=0.21, lh=0.36):
    """Draw a readable text table using GeneralNotes rows (monospaced-like separators)."""
    if widths is None:
        widths = [max(len(str(h)), *(len(str(r[i])) for r in rows)) for i, h in enumerate(headers)]
    def fmt(vals):
        out = []
        for i, v in enumerate(vals):
            t = str(v)
            out.append(t.ljust(widths[i]) if i == len(vals) - 1 else t[:widths[i]].ljust(widths[i]))
        return " | ".join(out)
    yy = y
    if title:
        gn(s, x, yy, title, size + 0.03); yy -= lh * 1.05
    gn(s, x, yy, fmt(headers), size); yy -= lh * 0.55
    # separator line
    total_w = sum(widths) * 0.155 * (size / 0.21) + 3 * (len(widths) - 1) * 0.1
    gn(s, x, yy, "-" * int(min(130, total_w / 0.08)), size * 0.9); yy -= lh * 0.55
    for r in rows:
        gn(s, x, yy, fmt(r), size); yy -= lh
    return yy


def add_section(s, parent, pos, sheet_line, scale, style=None, name="A-A"):
    """Create native section view from one straight section line in sheet coords (cm)."""
    style = fd.HLR if style is None else style
    sk = parent.Sketches.Add()
    sk.SketchLines.AddByTwoPoints(fd.p2(*sheet_line[0]), fd.p2(*sheet_line[1]))
    v = s.DrawingViews.AddSectionView(parent, sk, fd.p2(*pos), style, scale, True, name, False, True, None)
    time.sleep(0.8)
    return v


def add_section_edit(s, parent, pos, local_line, scale, style=None, name="A-A"):
    """Assembly views: section line sketch must be created in sketch Edit mode
    (sketch-space coordinates relative to view center, cm)."""
    style = fd.HLR if style is None else style
    tg = fd.app.TransientGeometry
    sk = parent.Sketches.Add()
    sk.Edit()
    sk.SketchLines.AddByTwoPoints(tg.CreatePoint2d(*local_line[0]), tg.CreatePoint2d(*local_line[1]))
    sk.ExitEdit()
    v = s.DrawingViews.AddSectionView(parent, sk, fd.p2(*pos), style, scale, True, name, False, True, None)
    try:
        v.ShowLabel = False
    except Exception as e:
        print("  section label warn", str(e)[:80])
    try:
        v.Position = fd.p2(*pos)
    except Exception as e:
        print("  section position warn", str(e)[:80])
    time.sleep(0.8)
    return v


def grid_table(s, x, y, title, headers, rows, col_w, size=0.16, lh=0.36, title_size=None):
    """Fixed-column text table: each cell is a separate note placed at column x offset (cm)."""
    yy = y
    if title:
        gn(s, x, yy, title, title_size or (size + 0.05)); yy -= lh * 1.05
    xx = x
    for h, w in zip(headers, col_w):
        gn(s, xx, yy, str(h)[:max(4, int(w / 0.16))], size + 0.005); xx += w
    yy -= lh * 0.55
    gn(s, x, yy, "-" * 145, size * 0.95); yy -= lh * 0.55
    for r in rows:
        xx = x
        for val, w in zip(r, col_w):
            txt = str(val)
            lim = max(4, int(w / 0.155))
            if len(txt) > lim:
                txt = txt[:lim - 1] + "."
            gn(s, xx, yy, txt, size); xx += w
        yy -= lh
    return yy


def try_dim(fn, *args, **kwargs):
    try:
        return fn(*args, **kwargs)
    except Exception as e:
        print("  DIM SKIP", args[1] if len(args) > 1 else "", str(e)[:110])
        return None


def export_one(d, name, subdir="05_Drawings"):
    out_dir = os.path.join(OUT, subdir)
    os.makedirs(out_dir, exist_ok=True)
    files = fd.export_sheet(d, out_dir, name, manifest=False)
    try:
        if fd._MANIFEST["dims"]:
            fd.save_manifest(os.path.join(out_dir, name + ".dims.json"))
    except Exception:
        pass
    return files


def merge_pdfs(list_of_pdfs, out_pdf):
    doc = pymupdf.open()
    for p in list_of_pdfs:
        if os.path.exists(p):
            src = pymupdf.open(p); doc.insert_pdf(src); src.close()
    doc.save(out_pdf)
    n = len(doc); doc.close()
    return out_pdf, n
