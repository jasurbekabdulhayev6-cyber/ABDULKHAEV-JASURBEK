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

def fix_markdown_math(text: str) -> str:
    # 1. Ro'yxat ichida qolib ketgan $$...$$ ni alohida bo'sh qatorli display blokka chiqarish
    text = re.sub(
        r"([:\-])\s*\$\$(.*?)\$\$",
        lambda m: f"{m.group(1)}\n\n$$\n{m.group(2).strip()}\n$$\n",
        text,
        flags=re.S,
    )
    # 2. Alohida qatordagi "- $$...$$" larni ro'yxatdan chiqarish
    text = re.sub(
        r"(?m)^\s*-\s+([^$\n]+?):\s*\n?\s*\$\$\s*(.*?)\s*\$\$",
        lambda m: f"- {m.group(1).strip()}:\n\n$$\n{m.group(2).strip()}\n$$\n",
        text,
        flags=re.S,
    )
    # 3. Inline $...$ larni GitHub uchun xavfsiz $`...`$ ga o'tkazish (allaqachon $`...`$ bo'lmasa)
    # Avval $$...$$ larni vaqtincha himoyalaymiz
    disp_blocks = []
    def save_disp(m):
        disp_blocks.append(m.group(0))
        return f"@@DISP_{len(disp_blocks)-1}@@"

    tmp = re.sub(r"\$\$.*?\$\$", save_disp, text, flags=re.S)

    # Allaqachon $`...`$ bo'lganlarni ham himoyalaymiz
    bt_blocks = []
    def save_bt(m):
        bt_blocks.append(m.group(0))
        return f"@@BT_{len(bt_blocks)-1}@@"

    tmp = re.sub(r"\$`[^`]+?`\$", save_bt, tmp)

    # Endi oddiy $...$ larni $`...`$ ga o'tkazamiz
    tmp = re.sub(
        r"(?<!\$)\$(?!\$)([^\n$]+?)(?<!\$)\$(?!\$)",
        lambda m: f"$`{m.group(1).strip()}`$",
        tmp,
    )

    # Himoyalangan bloklarni qaytaramiz
    for i, b in enumerate(bt_blocks):
        tmp = tmp.replace(f"@@BT_{i}@@", b)
    for i, d in enumerate(disp_blocks):
        tmp = tmp.replace(f"@@DISP_{i}@@", d)

    return tmp

for p in files:
    if not p.exists():
        print(f"[TOPILMADI] {p}")
        continue
    old = p.read_text(encoding="utf-8")
    new = fix_markdown_math(old)
    if new != old:
        p.write_text(new, encoding="utf-8")
        print(f"[TUZATILDI] {p}")
    else:
        print(f"[O'ZGARISH YO'Q] {p}")