from pathlib import Path
import re

p = Path("question_7/summary.md")
lines = p.read_text(encoding="utf-8").splitlines()

new_block = [
    "- Main price-scaled formula:",
    "",
    "$$",
    r"e^{P}_{i,q} = \frac{\mathrm{Est}_{i,q} - \mathrm{Actual}_{i,q}}{P_{i,t^*-11}}",
    "$$",
]

out = []
replaced = False
for line in lines:
    if "Main price-scaled formula:" in line or ("$$" in line and "e^" in line):
        if not replaced:
            out.extend(new_block)
            replaced = True
        continue
    out.append(line)

p.write_text("\n".join(out) + "\n", encoding="utf-8")
print("Replaced:", replaced)
for i, l in enumerate(out):
    if 8 <= i <= 18:
        print(f"{i}: {l}")