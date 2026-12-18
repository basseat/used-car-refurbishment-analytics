import pandas as pd
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment

ROOT = Path(__file__).parent
O = ROOT / "outputs"
base = pd.read_csv(O / "06_scenario_inputs.csv").set_index("grp")
matched = pd.read_csv(O / "07_late_found_matched.csv").set_index("damage_band").loc["weighted"]
stages = pd.read_csv(O / "02_stage_breakdown.csv")
parts = stages[stages.stage == "parts_wait"].set_index("centre_id")["days_per_car"]
rework = pd.read_csv(O / "05_rework_by_centre.csv").set_index("centre_id")

F = "Arial"
BLUE, BLACK, GREEN = "0000FF", "000000", "008000"
NAVY = "1F3864"
YELLOW = PatternFill("solid", fgColor="FFFF00")
HEAD = PatternFill("solid", fgColor=NAVY)
thin = Border(bottom=Side(style="thin", color="B8C2D6"))
EUR, PCT, NUM1, NUM0 = '€#,##0;(€#,##0);-', '0.0%;(0.0%);-', '#,##0.0;(#,##0.0);-', '#,##0;(#,##0);-'

wb = Workbook()


def header(ws, row, labels, widths=None):
    for i, l in enumerate(labels, 1):
        c = ws.cell(row=row, column=i, value=l)
        c.font = Font(name=F, bold=True, color="FFFFFF")
        c.fill = HEAD
    if widths:
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[chr(64 + i)].width = w


def title(ws, text, sub):
    ws["A1"] = text
    ws["A1"].font = Font(name=F, bold=True, size=14, color=NAVY)
    ws["A2"] = sub
    ws["A2"].font = Font(name=F, italic=True, size=9, color="555555")


def put(ws, ref, value, fmt=None, color=BLACK, bold=False, fill=None, note=None):
    c = ws[ref]
    c.value = value
    c.font = Font(name=F, color=color, bold=bold)
    if fmt:
        c.number_format = fmt
    if fill:
        c.fill = fill
    if note:
        c.comment = Comment(note, "model")
    return c


# ---------------- Inputs ----------------
ws = wb.active
ws.title = "Inputs"
title(ws, "Baseline inputs from SQL analysis",
      "Synthetic data: 26 weeks, 6 production centres, 26,720 cars. Blue = values pulled from outputs/*.csv. Yellow = assumptions you can change.")
header(ws, 4, ["Input", "Value", "Source"], [46, 14, 58])
rows = [
    ("Cars refurbished in 26 weeks (network)", base.loc["all", "cars"], NUM0, "06_scenario_inputs.csv"),
    ("Share of cars with damage found late", base.loc["late_found", "cars"] / base.loc["all", "cars"], PCT, "06_scenario_inputs.csv"),
    ("Avg labour hours per car", base.loc["all", "avg_labour_hours"], NUM1, "06_scenario_inputs.csv"),
    ("Avg gross margin per car (€)", base.loc["all", "margin_per_car"], EUR, "06_scenario_inputs.csv"),
    ("Holding cost per car per day (€)", base.loc["all", "holding_cost_per_day"], '€#,##0.00', "0.08% of purchase price per day (assumption, see README)"),
    ("Late-found: extra days in production", matched.extra_days, NUM1, "07_late_found_matched.csv, controlled for damage severity"),
    ("Late-found: extra labour hours", matched.extra_labour_hours, NUM1, "07_late_found_matched.csv, controlled for damage severity"),
    ("Late-found: extra labour cost (€)", matched.extra_labour_cost, EUR, "07_late_found_matched.csv, controlled for damage severity"),
    ("Late-found: extra parts cost (€)", matched.extra_parts_cost, EUR, "07_late_found_matched.csv, controlled for damage severity"),
    ("IT-1 cars in 26 weeks", base.loc["centre_IT-1", "cars"], NUM0, "06_scenario_inputs.csv"),
    ("IT-1 parts-wait days per car", parts["IT-1"], NUM1, "02_stage_breakdown.csv"),
    ("ES-1 cars in 26 weeks", base.loc["centre_ES-1", "cars"], NUM0, "06_scenario_inputs.csv"),
    ("ES-1 rework rate", rework.loc["ES-1", "rework_rate"], PCT, "05_rework_by_centre.csv"),
    ("ES-1 cost per rework (€)", base.loc["centre_ES-1", "cost_per_rework"], EUR, "06_scenario_inputs.csv"),
]
for i, (lab, val, fmt, src) in enumerate(rows, 5):
    put(ws, f"A{i}", lab)
    put(ws, f"B{i}", round(float(val), 4), fmt, BLUE)
    put(ws, f"C{i}", src).font = Font(name=F, size=9, color="555555")
    for col in "ABC":
        ws[f"{col}{i}"].border = thin
ws["A21"] = "Network parts-wait days per car by centre (for reference)"
ws["A21"].font = Font(name=F, bold=True, color=NAVY)
header(ws, 22, ["Centre", "Parts-wait days per car", "Rework rate"])
for i, cid in enumerate(parts.index, 23):
    put(ws, f"A{i}", cid)
    put(ws, f"B{i}", float(parts[cid]), NUM1, BLUE)
    put(ws, f"C{i}", float(rework.loc[cid, "rework_rate"]), PCT, BLUE)
I = {lab: f"Inputs!$B${i}" for i, (lab, *_) in enumerate(rows, 5)}
keys = [r[0] for r in rows]
(CARS, LATE, HRS, MARGIN, HOLD, XDAYS, XHRS, XLAB, XPARTS, ITCARS, ITPARTS, ESCARS, ESRW, ESCOST) = [I[k] for k in keys]

# ---------------- Scenarios ----------------
s = wb.create_sheet("Scenarios")
title(s, "Financial impact of three production improvements (per year)",
      "Change the yellow cells. Everything else is a formula linked to Inputs.")
header(s, 4, ["Line", "Value", "Note"], [52, 16, 60])


def block(r, name):
    s[f"A{r}"] = name
    s[f"A{r}"].font = Font(name=F, bold=True, size=11, color=NAVY)


r = 6
block(r, "A. Find damage at inspection (AI damage detection)")
put(s, "A7", "Reduction in late-found damage"); put(s, "B7", 0.5, PCT, BLUE, fill=YELLOW)
put(s, "C7", "Lever: share of late-found cases caught at inspection instead")
put(s, "A8", "Share of extra parts cost avoidable"); put(s, "B8", 0.0, PCT, BLUE, fill=YELLOW)
put(s, "C8", "0% = parts are still needed, only ordered earlier (conservative)")
put(s, "A9", "Share of freed capacity that is sold"); put(s, "B9", 0.5, PCT, BLUE, fill=YELLOW)
put(s, "C9", "Extra cars only earn margin if there is demand for them")
put(s, "A10", "Cars per year (network)"); put(s, "B10", f"={CARS}*52/26", NUM0, GREEN)
put(s, "A11", "Late-found cars per year"); put(s, "B11", f"=B10*{LATE}", NUM0)
put(s, "A12", "Late-found cars avoided"); put(s, "B12", "=B11*B7", NUM0)
put(s, "A13", "Holding cost saved (€)"); put(s, "B13", f"=B12*{XDAYS}*{HOLD}", EUR)
put(s, "A14", "Labour cost saved (€)"); put(s, "B14", f"=B12*{XLAB}", EUR)
put(s, "A15", "Parts cost saved (€)"); put(s, "B15", f"=B12*{XPARTS}*B8", EUR)
put(s, "A16", "Direct cost saving (€)", bold=True); put(s, "B16", "=SUM(B13:B15)", EUR, bold=True)
put(s, "A17", "Labour hours freed"); put(s, "B17", f"=B12*{XHRS}", NUM0)
put(s, "A18", "Extra cars that capacity allows"); put(s, "B18", f"=IFERROR(B17/{HRS},0)", NUM0)
put(s, "A19", "Margin from extra cars sold (€)"); put(s, "B19", f"=B18*B9*{MARGIN}", EUR)
put(s, "A20", "Total impact A (€)", bold=True); put(s, "B20", "=B16+B19", EUR, bold=True)

block(22, "B. Bring IT-1 parts lead time to network level")
put(s, "A23", "Target parts-wait days per car"); put(s, "B23", 1.9, NUM1, BLUE, fill=YELLOW)
put(s, "C23", "DE-1 and FR-1 run at about 1.9 days per car")
put(s, "A24", "IT-1 cars per year"); put(s, "B24", f"={ITCARS}*52/26", NUM0, GREEN)
put(s, "A25", "Days saved per car"); put(s, "B25", f"=MAX({ITPARTS}-B23,0)", NUM1)
put(s, "A26", "Total impact B: holding cost saved (€)", bold=True); put(s, "B26", f"=B24*B25*{HOLD}", EUR, bold=True)
put(s, "C26", "Also shortens time to sale; not valued here")

block(28, "C. Bring ES-1 rework rate to network level")
put(s, "A29", "Target rework rate"); put(s, "B29", 0.09, PCT, BLUE, fill=YELLOW)
put(s, "C29", "FR-1 and IT-1 sit at about 9 to 10%")
put(s, "A30", "ES-1 cars per year"); put(s, "B30", f"={ESCARS}*52/26", NUM0, GREEN)
put(s, "A31", "Reworks avoided"); put(s, "B31", f"=B30*MAX({ESRW}-B29,0)", NUM0)
put(s, "A32", "Total impact C: rework cost saved (€)", bold=True); put(s, "B32", f"=B31*{ESCOST}", EUR, bold=True)

block(34, "Summary")
header(s, 35, ["Initiative", "Annual impact (€)", "Share of total"])
summ = [("A. AI damage detection at inspection", "=B20"), ("B. IT-1 parts lead time", "=B26"), ("C. ES-1 rework quality", "=B32")]
for i, (lab, f) in enumerate(summ, 36):
    put(s, f"A{i}", lab); put(s, f"B{i}", f, EUR); put(s, f"C{i}", f"=IFERROR(B{i}/$B$39,0)", PCT)
put(s, "A39", "Total", bold=True); put(s, "B39", "=SUM(B36:B38)", EUR, bold=True)

# ---------------- Sensitivity ----------------
t = wb.create_sheet("Sensitivity")
title(t, "Initiative A: how the impact changes with detection performance",
      "Rows = share of late-found damage caught at inspection. Uses the other levers from Scenarios.")
header(t, 4, ["Reduction in late-found damage", "Cars avoided", "Direct saving (€)", "Margin from capacity (€)", "Total (€)"],
       [30, 14, 18, 24, 16])
for i, red in enumerate([0.25, 0.5, 0.75, 1.0], 5):
    put(t, f"A{i}", red, PCT, BLUE)
    put(t, f"B{i}", f"=Scenarios!$B$11*A{i}", NUM0)
    put(t, f"C{i}", f"=B{i}*({XDAYS}*{HOLD}+{XLAB}+{XPARTS}*Scenarios!$B$8)", EUR)
    put(t, f"D{i}", f"=IFERROR(B{i}*{XHRS}/{HRS},0)*Scenarios!$B$9*{MARGIN}", EUR)
    put(t, f"E{i}", f"=C{i}+D{i}", EUR, bold=True)

for w in (ws, s, t):
    w.sheet_view.showGridLines = False
wb.save(O / "refurbishment_scenario_model.xlsx")
print("saved")
