# External Gear Pump — 13.7 cm³/rev with Coupling Guard & Motor Base

**External spur-gear pump (m = 2.5 mm, z = 14, 25 mm face) on a base plate with motor housing, jaw coupling and sheet-metal guard — full assembly, 19 drawing sheets, FEA and a 115-check QA report.**

![External gear pump — assembled view](media/hero.png)

![Autodesk Inventor 2027](https://img.shields.io/badge/Autodesk%20Inventor-2027-FF6A00)
![Status](https://img.shields.io/badge/status-CAD%20%2B%20QA%20complete%20%C2%B7%20prototype-yellow)
![License](https://img.shields.io/badge/license-not%20specified-lightgrey)

[English](README.md) | [فارسی](README.fa.md)

---

## At a glance

| | |
|---|---|
| **Type** | External gear pump with drive: pump body, front/rear covers, drive & driven gear-shafts, bronze bushings, O-ring, shaft seal, dowel pins and key; base plate, motor housing, motor shaft, jaw coupling (2 hubs + spider) and coupling guard |
| **Key part numbers** | `GP-102` Cover Front · `GP-103` Cover Rear · `GP-104/105` Gear Shaft Drive/Driven · `GP-110` Base Plate · `GP-111…114` Coupling & Motor · `GP-120` Guard · `GP-HW-001` hardware · `ISO3601_B0850G` O-ring |
| **Revision** | Model v1 — CAD, drawings, analysis and QA complete |
| **Tooling** | Autodesk Inventor Professional 2027 · mm, L/min, rpm, MPa |
| **QA** | **115 PASS / 0 FAIL / 4 INFO** ([`reports/qa_report.txt`](reports/qa_report.txt)) |
| **Designed by** | Taha Zare |

> **Scope note:** this is a prototype-level CAD and engineering exercise, not a certified or production-released pump. See [Status, limitations & open items](#status-limitations--open-items) for the honest list of simplifications.

---

## Overview

The assembly models a complete motor-driven gear pump package:

- **Pump** — a 14-tooth, module 2.5 mm gear pair in a 25.2 mm thick body with Ø40.4 mm bores, supported on Ø14 g6 shafts in Ø14 H7 / Ø18 p6 × 10 mm bronze bushings, sealed with an O-ring and a shaft seal, located by dowel pins.
- **Drive** — motor housing and motor shaft, connected through a jaw coupling (two hubs + spider) to the drive gear-shaft, enclosed by a 2 mm sheet-metal U-shaped guard (150 × 100 × 80 mm, R2 bends).
- **Mounting** — base plate carrying the pump, motor housing and guard feet.
- **Deliverables** — 27 part files, 6 assemblies, 14 native drawings + a 19-sheet drawing package, 16 STEP files, a design report, analysis results and QA.

The original detailed Persian README is preserved at [`docs/DETAILED_README_FA.md`](docs/DETAILED_README_FA.md).

---

## Key specifications

| Parameter | Value |
|---|---|
| Gear module / teeth / pressure angle / face width | m = 2.5 mm · z = 14 · α = 20° · b = 25 mm |
| Pitch / tip / root / base diameter | 35.000 / 40.000 / 28.750 / 32.889 mm |
| Centre distance | **35.000 mm** |
| Contact ratio εα | 1.463 |
| Body bore / body thickness | Ø40.4 mm / 25.2 mm |
| Shaft diameter | Ø14 g6 |
| Bushings | Ø14 H7 bore / Ø18 p6 OD × 10 mm, bronze |
| Displacement | **13.744 cm³/rev** |
| Theoretical flow | **19.93 L/min at 1450 rpm** |
| Coupling guard | U-section 150 × 100 × 80 mm, 2 mm sheet, R2 |
| Assembly mass (model) | 14.9054 kg |
| BOM / assembly size | 26 unique BOM items · 27 IPT parts · 6 assemblies · `Main_Assy` 69 occurrences |
| Interference | Zero unintended interference (intentional thread/tooth contacts; negligible washer/screw contact effects recorded) |

---

## Verification & analysis summary

- **QA — PASS 115 / FAIL 0 / INFO 4.** Highlights: centre distance 35.0000 mm; tip diameter 40.0000 mm; body bore 40.4000 mm; body thickness 25.2000 mm; theoretical flow 19.9295 L/min; master parameters recalculate correctly for m = 3.0 / b = 30 and restore; ≥ 15 unique parts; expected part files present and sized. Full log: [`reports/qa_report.txt`](reports/qa_report.txt).
- **Mass properties** — [`reports/analysis/mass_properties.json`](reports/analysis/mass_properties.json) and `.csv`.
- **Interference results** — [`reports/analysis/main_interference.json`](reports/analysis/main_interference.json) and [`interference_raw.json`](reports/analysis/interference_raw.json).
- **FEA — Pump_Body under 1 MPa internal pressure** (independent Python Gmsh / scikit-fem model, **not** Inventor Stress Analysis):

| Mesh | Nodes / elements | Max von Mises | Min safety factor (vs yield) | Max displacement | Plot |
|---|---|---:|---:|---:|---|
| 7.0 mm | 2,889 / 10,150 | 3.979 MPa | 62.83 | 0.001403 mm | [`stress_7_0mm.png`](reports/analysis/stress_7_0mm.png) |
| 4.5 mm | 5,618 / 21,796 | 4.453 MPa | 56.15 | 0.001463 mm | [`stress_4_5mm.png`](reports/analysis/stress_4_5mm.png) |

  Results JSON: [`reports/analysis/stress_results.json`](reports/analysis/stress_results.json); third mesh plot `stress_3_2mm.png`.
- **Design report** — [`docs/design_report/GearPump_Design_Report.pdf`](docs/design_report/GearPump_Design_Report.pdf) (+ HTML source and page previews).

---

## Status, limitations & open items

This is a **prototype / educational CAD package**; it has not been validated for production. Known simplifications and gaps:

- **No IPN.** The exploded view is a static assembly (`Exploded_Display.iam`) plus presentation videos; there is no native `.ipn` presentation file.
- **No Bolted Connection Generator.** Fasteners are modelled and placed manually as simplified parts.
- **FEA method.** Linear-elastic FEA of the pump body was performed with an independent Gmsh / scikit-fem model at 1 MPa internal pressure — it is not an Autodesk Inventor Stress Analysis study. Fatigue, thermal, pressure-pulsation and rotor-contact loads were not analysed.
- **No iLogic / iFeature / Studio / Contact Set** automation or contact definitions.
- **Master parameters** recalculate correctly (verified for m = 3.0 / b = 30 and restored), but standalone part files are **not live-linked** to the master parameter model.
- **Cosmetic/simplified threads** on fasteners and ports; the **O-ring is modelled uncompressed** (no squeeze/installation deformation).
- **GD&T** is presented mostly as readable dimension tables and notes on the sheets rather than a fully tolerance-schemed drawing set; drawings are not released for manufacture.
- **No physical test** (flow, pressure, leakage, efficiency, temperature rise) was performed; theoretical displacement and flow are geometric/mathematical values.
- **Catalog claims** (motor, coupling, seal, bronze grades) should be verified against manufacturers' data before any build.

---

## Repository layout

```text
inventor-external-gear-pump/
├─ cad/                              native Inventor model
│  ├─ 01_Design/                     master parameters / design part + JSON
│  ├─ 02_Parts/                      27 .ipt parts
│  ├─ 03_Assemblies/                 6 .iam assemblies (+ assembly PDF)
│  ├─ 04_Presentation/               GearPump_Presentation.ipn
│  └─ 05_Drawings/                   14 .idw + *.dims.json manifests + package_manifest.json
├─ docs/                             DETAILED_README_FA.md, checklist_FA.md, design_report/
├─ drawings/                         GearPump_Drawing_Package.pdf, contact sheet, 15 PDF + 15 PNG
├─ exports/step/                     16 STEP files (Main_Assy + 15 parts)
├─ media/                            hero.png, 2 MP4 videos, renders/, snapshots/
├─ reports/                          qa_report.txt, analysis/ (mass, interference, stress JSON + plots)
└─ automation/                       Python build scripts (reference copy, 39 files)
```

Excluded from publication: `OldVersions/`, `*.bak`, `*.000N.*`, probe/fix scripts and scratch files.

---

## Deliverables

| Deliverable | Where |
|---|---|
| Drawing package (19 sheets) | [`drawings/GearPump_Drawing_Package.pdf`](drawings/GearPump_Drawing_Package.pdf) · contact sheet: [`drawings/GearPump_Drawing_Package_contact_sheet.png`](drawings/GearPump_Drawing_Package_contact_sheet.png) |
| Per-sheet drawings (PDF + PNG) | [`drawings/`](drawings) — GA sheets 1–2 (A2), GP-102…GP-120, GP-HW-001, ISO3601 O-ring |
| STEP exports | [`exports/step/Main_Assy.step`](exports/step/Main_Assy.step) + 15 part STEP files in [`exports/step/`](exports/step) |
| Design report | [`docs/design_report/GearPump_Design_Report.pdf`](docs/design_report/GearPump_Design_Report.pdf) · [`.html`](docs/design_report/GearPump_Design_Report.html) |
| Detailed Persian README (original) | [`docs/DETAILED_README_FA.md`](docs/DETAILED_README_FA.md) · checklist: [`docs/checklist_FA.md`](docs/checklist_FA.md) |
| QA report | [`reports/qa_report.txt`](reports/qa_report.txt) |
| Analysis | [`reports/analysis/mass_properties.json`](reports/analysis/mass_properties.json) · [`main_interference.json`](reports/analysis/main_interference.json) · [`stress_results.json`](reports/analysis/stress_results.json) |
| Renders & snapshots | [`media/renders/`](media/renders) · [`media/snapshots/`](media/snapshots) · [`media/hero.png`](media/hero.png) |
| Videos | [`media/GearPump_Assembly_1080p.mp4`](media/GearPump_Assembly_1080p.mp4) · [`media/GearPump_Assembly_Sequence_1080p30.mp4`](media/GearPump_Assembly_Sequence_1080p30.mp4) |
| Automation scripts | [`automation/`](automation) |

---

## Opening the CAD

1. Clone the repository (or download the ZIP and extract the **whole folder**).
2. In Autodesk Inventor Professional 2027 open the main assembly from `cad/03_Assemblies/` (e.g. `Main_Assy.iam`). Parts are referenced from `cad/02_Parts/`; if a link is not resolved, add `cad/` to the project search paths or resolve it once in the Resolve Link dialog.
3. **Keep the `cad/` folder structure intact.** Drawings are in `cad/05_Drawings/`; the presentation file is in `cad/04_Presentation/`.
4. Using an older Inventor release? Use [`exports/step/Main_Assy.step`](exports/step/Main_Assy.step) (geometry only).

---

## Automation scripts

`automation/` contains the Python/COM build scripts used to generate and check the model (the master-parameter script and part/assembly builders). They are a **reference copy**:

- Written for Autodesk Inventor Professional 2027 + `win32com` and the author's original workspace layout (`<WORKSPACE>` / `<REPO_ROOT>` / `<USERPROFILE>` replace local paths).
- Output paths follow the original layout rather than this repository's normalized folders.
- Shared helper modules from the authoring workspace are not all bundled; probe and one-off fix scripts were intentionally omitted.
- Several scripts rewrite model files — never run them against your only copy.

---

## Credits & license

- **Design, CAD modelling, analysis and documentation:** Taha Zare.
- **Automation:** Python + Autodesk Inventor COM scripts (`automation/`).
- **License:** no license has been selected for this repository yet. No `LICENSE` file is included, so all rights are reserved by default; add a license before reusing or redistributing the files.
