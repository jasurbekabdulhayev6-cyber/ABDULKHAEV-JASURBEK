from pathlib import Path
import re

files = [
    Path("question 1-4/q1/summary.md"),
    Path("question 1-4/q2/summary.md"),
    Path("question 1-4/q3/summary.md"),
    Path("question 1-4/q4/summary.md"),
    Path("question 5-6/q5/summary.md"),
    Path("question 5-6/q6/summary.md"),
    Path("question_7/summary.md"),
    Path("question_8/summary.md"),
    Path("question_9/summary.md"),
]

print("=== SUMMARY MATEMATIK FORMULALAR AUDITI ===\n")
for p in files:
    if not p.exists():
        print(f"[TOPILMADI] {p}")
        continue

    txt = p.read_text(encoding="utf-8")
    issues = []

    # 1. Juft bo'lmagan $$ yoki $ tekshiruvi
    n_display = len(re.findall(r"(?<!\\)\$\$", txt))
    if n_display % 2 != 0:
        issues.append(f"$$ juft emas ({n_display} ta)")

    txt_no_disp = re.sub(r"\$\$.*?\$\$", "", txt, flags=re.S)
    n_inline = len(re.findall(r"(?<!\\)\$", txt_no_disp))
    if n_inline % 2 != 0:
        issues.append(f"inline $ juft emas ({n_inline} ta)")

    # 2. Ortiqcha ikkita teskari slesh (\\text, \\sum kabi)
    bad_double = re.findall(r"\\\\(?:text|mathrm|sum|frac|sqrt|Delta|sigma|rho|tau|overline|left|right|setminus)", txt)
    if bad_double:
        issues.append(f"Ortiqcha \\\\ bor: {sorted(set(bad_double))}")

    # 3. Formula ichidagi { } qavslar soni
    formulas = re.findall(r"\$\$(.*?)\$\$", txt, flags=re.S) + re.findall(r"(?<!\$)\$(?!\$)([^\n$]+?)(?<!\$)\$(?!\$)", txt_no_disp)
    for f in formulas:
        if f.count("{") != f.count("}"):
            issues.append(f"Qavs mos emas: {f.strip()[:60]}")

    status = "OK" if not issues else "XATO"
    print(f"[{status}] {p}  (formulalar: {len(formulas)})")
    for iss in issues:
        print(f"    -> {iss}")
    for f in formulas:
        print(f"    $ {f.strip()} $")
    print()