#!/usr/bin/env python3
"""Builds the honey guide's payday workbook, blank and as a worked example.
    python3 tools/build_beekeepers_workbook.py      (needs openpyxl)
Then recalculate both files so previews show results, and run
tests/beekeepers_workbook.py."""
import pathlib
from datetime import date
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.formatting.rule import FormulaRule
OUT = pathlib.Path(__file__).resolve().parent.parent / "beekeepers" / "assets"
F = "Arial"; INK = "143229"
YEL = PatternFill("solid", fgColor="FFF6CC"); HEAD = PatternFill("solid", fgColor=INK); GREY = PatternFill("solid", fgColor="F2F5EE")
line = Side(style="thin", color="CFD8CD"); BOX = Border(left=line, right=line, top=line, bottom=line)
USD = '"$"#,##0.00;[Red]-"$"#,##0.00;"-"'; INT = '#,##0;[Red]-#,##0;"-"'
NB, ND, NS, NP = 25, 200, 300, 200   # rows for beekeepers, drop-offs, deliveries, payments

def build(example):
    wb = Workbook()
    def sheet(name, title, note, widths):
        ws = wb.create_sheet(name); ws.sheet_view.showGridLines = False
        ws["A1"] = title; ws["A1"].font = Font(name=F, size=16, bold=True, color=INK)
        ws["A2"] = note; ws["A2"].font = Font(name=F, size=11, color="55665E")
        for i, w in enumerate(widths, 1): ws.column_dimensions[L(i)].width = w
        ws.page_setup.orientation = "landscape"; ws.page_setup.fitToWidth = 1; ws.page_setup.fitToHeight = 0; ws.sheet_properties.pageSetUpPr.fitToPage = True
        return ws
    def head(ws, r, names):
        for i, n in enumerate(names, 1):
            c = ws.cell(r, i, n); c.font = Font(name=F, bold=True, color="FFFFFF"); c.fill = HEAD; c.border = BOX
            c.alignment = Alignment(wrap_text=True, vertical="center")
        ws.row_dimensions[r].height = 34
    def put(ws, ref, v=None, fill=None, fmt=None, bold=False, color="000000"):
        c = ws[ref]
        if v is not None: c.value = v
        c.font = Font(name=F, bold=bold, color=color); c.border = BOX
        if fill: c.fill = fill
        if fmt: c.number_format = fmt
        return c
    wb.remove(wb.active)
    # ---- start
    ws = sheet("Start here", "Honey payday workbook", "Example month: the people, stores and lots are made up." if example else "Free to copy and change. From travisvought.com/beekeepers", [4, 96])
    for r, t in enumerate(["Yellow cells are yours to fill in. Everything else works itself out.",
        "Split: set the price and who gets what per jar. Beekeepers get what's left.",
        "Beekeepers: one line per person. The name here must match the name you use on the other sheets.",
        "Dropped off: one line per lot on a signed drop-off slip.",
        "Delivered: one line per beekeeper's lot at each stop. When the store pays, type the date in Paid on. Nobody is owed anything until you do.",
        "Payments: every payment out of the honey account, to a beekeeper or to one of the jobs.",
        "Payday: what each beekeeper and each job is owed right now.",
        "Check: the three matches. All three should say OK before you pay anyone.",
        "Broken, lost or returned jars go on Delivered with the store named Write-off, a price of 0 and a Paid on date. The beekeeper is still paid from the breakage money."], 4):
        n = ws.cell(r, 1, r - 3); n.font = Font(name=F, bold=True, size=12, color=INK); n.alignment = Alignment(vertical="top"); c = ws.cell(r, 2, t); c.font = Font(name=F, size=12); c.alignment = Alignment(wrap_text=True, vertical="top"); ws.row_dimensions[r].height = 34
    # ---- split
    ws = sheet("Split", "The split, per one-pound jar", "From the agreement everyone signed. Change it here once and every sheet follows.", [44, 14, 88])
    head(ws, 4, ["Who", "Per jar", "Note"])
    rows = [("Store pays", 8.00, "Close to the U.S. average by the case in early 2026, $8.06 (Bee Culture, April 2026)"), ("Drop-off host", .50, "Set in the agreement"), ("Driver", 1.00, "Set in the agreement"),
            ("Bookkeeper", .20, "Set in the agreement"), ("Breakage and returns", .15, "Set in the agreement. Left over at year end goes back to beekeepers"), ("Beekeeper", "=B5-SUM(B6:B9)", "What's left. Worked out for you")]
    for i, (a, b, c) in enumerate(rows, 5):
        put(ws, f"A{i}", a, bold=True); put(ws, f"B{i}", b, None if i == 10 else YEL, USD, color="000000" if i == 10 else "0000FF"); put(ws, f"C{i}", c)
    # ---- beekeepers
    ws = sheet("Beekeepers", "Beekeepers", "Up to 25 people.", [30, 24, 26, 18, 18])
    head(ws, 4, ["Beekeeper", "Phone", "Apiary registration no.", "Checked on", "Jars promised"])
    for r in range(5, 5 + NB):
        for c in "ABCDE": put(ws, f"{c}{r}", None, YEL, "mmm d, yyyy" if c == "D" else INT if c == "E" else None)
    # ---- dropped off
    ws = sheet("Dropped off", "Dropped off", "One line per lot. Take it from the signed slip.", [16, 30, 14, 12, 14, 40])
    head(ws, 4, ["Date", "Beekeeper", "Lot", "Jars", "Moisture %", "Note"])
    for r in range(5, 5 + ND):
        for c in "ABCDEF": put(ws, f"{c}{r}", None, YEL, {"A": "mmm d, yyyy", "D": INT, "E": "0.0"}.get(c))
    # ---- delivered
    ws = sheet("Delivered", "Delivered", "One line per lot at each stop. Fill in Paid on when the money is in the account.", [16, 26, 30, 12, 10, 14, 16, 16])
    head(ws, 4, ["Date", "Store", "Beekeeper", "Lot", "Jars", "Price per jar", "Paid on", "Store owes / paid"])
    for r in range(5, 5 + NS):
        for c in "ABCDEFG": put(ws, f"{c}{r}", None, YEL, {"A": "mmm d, yyyy", "E": INT, "F": USD, "G": "mmm d, yyyy"}.get(c))
        put(ws, f"H{r}", f'=IF(E{r}="","",E{r}*F{r})', GREY, USD)
    # ---- payments
    ws = sheet("Payments", "Payments out", "Every payment from the honey account. For the jobs, type Drop-off host, Driver or Bookkeeper.", [16, 34, 14, 24, 40])
    head(ws, 4, ["Date", "Paid to", "Amount", "How", "Note"])
    for r in range(5, 5 + NP):
        for c in "ABCDE": put(ws, f"{c}{r}", None, YEL, {"A": "mmm d, yyyy", "C": USD}.get(c))
    DV, PY, DO = (lambda c: f"Delivered!${c}$5:${c}${4 + NS}"), (lambda c: f"Payments!${c}$5:${c}${4 + NP}"), (lambda c: f"'Dropped off'!${c}$5:${c}${4 + ND}")
    # ---- payday
    ws = sheet("Payday", "Payday", "Pay the last column. Then record it on Payments and this goes back to zero.", [30, 14, 16, 14, 16, 16, 16])
    head(ws, 4, ["Beekeeper", "Jars dropped off", "Jars sold and paid for, or written off", "Jars with stores, not paid yet", "Jars on the host's shelf", "Paid so far", "Owed now"])
    for i in range(NB):
        r = 5 + i; b = f"Beekeepers!A{r}"
        put(ws, f"A{r}", f'=IF({b}="","",{b})', bold=True)
        put(ws, f"B{r}", f'=IF(A{r}="","",SUMIFS({DO("D")},{DO("B")},A{r}))', fmt=INT)
        put(ws, f"C{r}", f'=IF(A{r}="","",SUMIFS({DV("E")},{DV("C")},A{r},{DV("G")},">0"))', fmt=INT)
        put(ws, f"D{r}", f'=IF(A{r}="","",SUMIFS({DV("E")},{DV("C")},A{r})-C{r})', fmt=INT)
        put(ws, f"E{r}", f'=IF(A{r}="","",B{r}-C{r}-D{r})', fmt=INT)
        put(ws, f"F{r}", f'=IF(A{r}="","",SUMIFS({PY("C")},{PY("B")},A{r}))', fmt=USD)
        put(ws, f"G{r}", f'=IF(A{r}="","",C{r}*Split!$B$10-F{r})', GREY, USD, True)
    t = 5 + NB
    put(ws, f"A{t}", "All beekeepers", bold=True)
    for c in "BCDEFG": put(ws, f"{c}{t}", f"=SUM({c}5:{c}{t - 1})", GREY, USD if c in "FG" else INT, True)
    j = t + 3
    ws.cell(j - 1, 1, "The jobs").font = Font(name=F, size=13, bold=True, color=INK)
    head(ws, j, ["Job", "Per jar", "Jars stores paid for", "Earned", "Paid so far", "Owed now"])
    sold = f'SUMIFS({DV("E")},{DV("G")},">0",{DV("F")},">0")'
    for k, (n, ref) in enumerate((("Drop-off host", "B6"), ("Driver", "B7"), ("Bookkeeper", "B8")), 1):
        r = j + k
        put(ws, f"A{r}", n, bold=True); put(ws, f"B{r}", f"=Split!{ref}", fmt=USD, color="008000"); put(ws, f"C{r}", "=" + sold, fmt=INT)
        put(ws, f"D{r}", f"=B{r}*C{r}", fmt=USD); put(ws, f"E{r}", f'=SUMIFS({PY("C")},{PY("B")},A{r})', fmt=USD); put(ws, f"F{r}", f"=D{r}-E{r}", GREY, USD, True)
    J = j
    # ---- check
    ws = sheet("Check", "The three matches", "Count the shelf and read the bank balance, type both in, then look for three OKs.", [66, 18, 18, 18, 14])
    head(ws, 4, ["Match", "The books say", "You counted", "Difference", "Result"])
    paid_in = f'SUMIFS({DV("H")},{DV("G")},">0")'
    put(ws, "A5", "1. Jars on the host's shelf", bold=True); put(ws, "B5", f"=Payday!E{t}", fmt=INT); put(ws, "C5", None, YEL, INT)
    put(ws, "A6", "2. Honey account balance: money in minus money out", bold=True); put(ws, "B6", f'={paid_in}-SUM({PY("C")})', fmt=USD); put(ws, "C6", None, YEL, USD)
    put(ws, "A7", "3. Money in the account covers everyone who's owed", bold=True); put(ws, "B7", f"=Payday!G{t}+SUM(Payday!F{J + 1}:F{J + 3})+B11", fmt=USD); put(ws, "C7", "=B6", fmt=USD)
    for r in (5, 6): put(ws, f"D{r}", f'=IF(C{r}="","",C{r}-B{r})', fmt=INT if r == 5 else USD); put(ws, f"E{r}", f'=IF(C{r}="","Count it",IF(ABS(D{r})<0.005,"OK","Look"))', bold=True)
    put(ws, "D7", "=C7-B7", fmt=USD); put(ws, "E7", '=IF(ABS(D7)<0.005,"OK","Look")', bold=True)
    head(ws, 10, ["Where things stand", "Amount"])
    put(ws, "A11", "Breakage money held", bold=True)
    wo = f'SUMIFS({DV("E")},{DV("G")},">0",{DV("F")},0)'
    put(ws, "B11", f"={paid_in}-{sold}*(Split!B6+Split!B7+Split!B8+Split!B10)-{wo}*Split!B10", fmt=USD)
    put(ws, "A12", "Stores still owe", bold=True); put(ws, "B12", f'=SUM({DV("H")})-{paid_in}', fmt=USD)
    put(ws, "A13", "Jars stores have paid for", bold=True); put(ws, "B13", "=" + sold, fmt=INT)
    put(ws, "A14", "Jars written off", bold=True); put(ws, "B14", "=" + wo, fmt=INT)
    put(ws, "A15", "Names on Dropped off or Delivered that aren't on Beekeepers", bold=True)
    put(ws, "B15", f'=SUMPRODUCT(({DO("B")}<>"")*(COUNTIF(Beekeepers!$A$5:$A${4 + NB},{DO("B")})=0))+SUMPRODUCT(({DV("C")}<>"")*(COUNTIF(Beekeepers!$A$5:$A${4 + NB},{DV("C")})=0))', fmt='0')
    put(ws, "C15", '=IF(B15=0,"OK","Fix the spelling")', bold=True)
    ok, no = PatternFill("solid", bgColor="CFEBDD"), PatternFill("solid", bgColor="FAD4C4")
    for rng, a in (("E5:E7", "E5"), ("C15", "C15")):
        ws.conditional_formatting.add(rng, FormulaRule(formula=[f'{a}="OK"'], fill=ok)); ws.conditional_formatting.add(rng, FormulaRule(formula=[f'OR({a}="Look",{a}="Fix the spelling")'], fill=no))
    for n in ("Beekeepers", "Dropped off", "Delivered", "Payments", "Payday"): wb[n].freeze_panes = "A5"
    # ---- example data: 240 jars, ten stores, five beekeepers
    if example:
        bees = [f"Beekeeper {c}" for c in "ABCDE"]
        for i, b in enumerate(bees):
            w = wb["Beekeepers"]; w[f"A{5 + i}"] = b; w[f"B{5 + i}"] = "555-0100"; w[f"C{5 + i}"] = f"Example {i + 1}"; w[f"D{5 + i}"] = date(2027, 8, 2); w[f"E{5 + i}"] = 60
            w = wb["Dropped off"]; w[f"A{5 + i}"] = date(2027, 8, 7); w[f"B{5 + i}"] = b; w[f"C{5 + i}"] = "27-A"; w[f"D{5 + i}"] = 50 if i == 0 else 48; w[f"E{5 + i}"] = [17.2, 17.6, 16.9, 17.8, 17.4][i]
        w = wb["Delivered"]
        for s in range(10):
            r = 5 + s
            for c, v in zip("ABCDEFG", (date(2027, 8, 10 if s < 5 else 11), f"Store {s + 1}", bees[s // 2], "27-A", 24, 8.00, date(2027, 8, 10 if s < 5 else 11))): w[f"{c}{r}"] = v
        for c, v in zip("ABCDEFG", (date(2027, 8, 11), "Write-off", bees[0], "27-A", 1, 0, date(2027, 8, 11))): w[f"{c}15"] = v
        w = wb["Payments"]
        for i, (n, a) in enumerate([(b, 301.35 if b == bees[0] else 295.20) for b in bees] + [("Drop-off host", 120), ("Driver", 240)]):
            for c, v in zip("ABCD", (date(2027, 8, 20), n, a, "Check")): w[f"{c}{5 + i}"] = v
        wb["Check"]["C5"] = 1; wb["Check"]["C6"] = 77.85
    p = OUT / ("honey-workbook-example.xlsx" if example else "honey-workbook.xlsx"); wb.save(p); return p
for x in (False, True): print(build(x))
