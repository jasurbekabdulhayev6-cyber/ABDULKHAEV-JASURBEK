from pathlib import Path
import re

p = Path("question_7/summary.md")
txt = p.read_text(encoding="utf-8")

replacement = (
    "- Main price-scaled formula:\n\n"
    "$$\n"
    "e^{P}_{i,q} = \\frac{\\mathrm{Est}_{i,q} - \\mathrm{Actual}_{i,q}}{P_{i,t^*-11}}\n"
    "$$\n"
)

new_txt, count = re.subn(
    r"(?m)^-\s*(?:\*\*)?Main price-scaled formula:(?:\*\*)?\s*\$\$[^\n]+\$\$\s*$",
    replacement.rstrip(),
    txt,
)

if count == 0:
    new_txt, count = re.subn(
        r"(?m)^.*?\$\$e\^\{?P\}?[^\n]+\$\$.*$",
        replacement.rstrip(),
        txt,
    )

p.write_text(new_txt, encoding="utf-8")
print(f"Almashtirilgan qatorlar soni: {count}")
for line in new_txt.splitlines():
    if "price-scaled" in line or "mathrm{Est}" in line or "e^{P}" in line:
        print("->", line)