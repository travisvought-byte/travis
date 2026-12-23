#!/usr/bin/env python3
"""Checks the saved results in the honey workbooks against arithmetic done here."""
import pathlib, sys
from openpyxl import load_workbook
A = pathlib.Path(__file__).resolve().parent.parent / "beekeepers" / "assets"
bad = []
for f in ("honey-workbook.xlsx", "honey-workbook-example.xlsx"):
    v, w = load_workbook(A / f, data_only=True), load_workbook(A / f)
    for ws in w:
        for row in ws.iter_rows():
            for c in row:
                if c.data_type == "f":
                    x = v[ws.title][c.coordinate].value
                    if isinstance(x, str) and x.startswith("#"): bad.append(f"{f} {ws.title}!{c.coordinate} {x}")
                    if x is None and '""' not in c.value: bad.append(f"{f} {ws.title}!{c.coordinate} has no stored result")
    S = v["Split"]; price = S["B5"].value; host, drv, bk, res = (S[f"B{i}"].value for i in (6, 7, 8, 9)); bee = price - host - drv - bk - res
    def rows(n, cols, last): return [r for r in v[n].iter_rows(min_row=5, max_row=last, max_col=cols, values_only=True) if r[0]]
    names = [r[0] for r in rows("Beekeepers", 5, 29)]; dr = rows("Dropped off", 6, 204); de = rows("Delivered", 7, 304); pa = rows("Payments", 5, 204)
    P, C = v["Payday"], v["Check"]; eq = lambda got, want, what: abs((got or 0) - want) > .005 and bad.append(f"{f} {what}: {got} should be {want}")
    tot = [0] * 6
    for i in range(25):
        n = names[i] if i < len(names) else None; r = 5 + i
        if not n:
            if any(P.cell(r, c).value not in (None, "") for c in range(1, 8)): bad.append(f"{f} Payday row {r} not blank")
            continue
        off = sum(x[3] for x in dr if x[1] == n); mine = [x for x in de if x[2] == n]; paid = sum(x[4] for x in mine if x[6]); out = sum(x[4] for x in mine) - paid; got = sum(x[2] for x in pa if x[1] == n)
        want = [off, paid, out, off - paid - out, got, paid * bee - got]
        for c, x in enumerate(want): eq(P.cell(r, c + 2).value, x, f"Payday {n} col {c + 2}"); tot[c] += x
    for c, x in enumerate(tot): eq(P.cell(30, c + 2).value, x, f"Payday total col {c + 2}")
    sold = sum(x[4] for x in de if x[6] and x[5]); wo = sum(x[4] for x in de if x[6] and not x[5]); cash = sum(x[4] * x[5] for x in de if x[6]); owed = tot[5]
    for k, (n, rate) in enumerate((("Drop-off host", host), ("Driver", drv), ("Bookkeeper", bk))):
        got = sum(x[2] for x in pa if x[1] == n); eq(P.cell(34 + k, 4).value, sold * rate, n + " earned"); eq(P.cell(34 + k, 6).value, sold * rate - got, n + " owed"); owed += sold * rate - got
    held = cash - sold * (host + drv + bk + bee) - wo * bee
    eq(C["B5"].value, tot[3], "shelf"); eq(C["B6"].value, cash - sum(x[2] for x in pa), "balance"); eq(C["B7"].value, owed + held, "owed"); eq(C["B11"].value, held, "breakage"); eq(C["B12"].value, sum(x[4] * x[5] for x in de) - cash, "stores owe")
    print(f, "shelf", C["B5"].value, "balance", C["B6"].value, "owed", C["B7"].value, "held", C["B11"].value, [C[f"E{i}"].value for i in (5, 6, 7)], C["C15"].value)
    if "example" in f and [C[f"E{i}"].value for i in (5, 6, 7)] != ["OK"] * 3: bad.append("example doesn't balance")
print("\n".join(bad) or "workbooks pass"); sys.exit(bool(bad))
