from pathlib import Path

fixes = {
    Path("question 1-4/q1/summary.md"): [
        (
            r"Random baseline: $\overline{|\Delta R|}_{\mathrm{perm}} = \frac{1}{N}\sum_{i=1}^N \left|R_{i,\mathrm{start}} - \pi(R_{i,\mathrm{end}})\right|$",
            "Random baseline:\n  $$\\overline{|\\Delta R|}_{\\mathrm{perm}} = \\frac{1}{N}\\sum_{i=1}^{N} \\left|R_{i,\\mathrm{start}} - \\pi(R_{i,\\mathrm{end}})\\right|$$",
        ),
        (
            r"Top-30 turnover: $\mathrm{Turnover}_{30} = \frac{|\mathrm{Top30}_{\mathrm{end}} \setminus \mathrm{Top30}_{\mathrm{start}}|}{30}$",
            "Top-30 turnover:\n  $$\\mathrm{Turnover}_{30} = \\frac{|\\mathrm{Top30}_{\\mathrm{end}} \\setminus \\mathrm{Top30}_{\\mathrm{start}}|}{30}$$",
        ),
    ],
    Path("question 1-4/q2/summary.md"): [
        (
            r"Monthly dispersion: $\sigma_t = \text{sd}_s(r_{s,t})$.",
            "Monthly dispersion:\n  $$\\sigma_t = \\mathrm{sd}_{s}(r_{s,t})$$",
        ),
    ],
    Path("question 5-6/q6/summary.md"): [
        (
            r"Cumulative abnormal return: $\mathrm{CAR}_i[a,b] = \sum_{\tau=a}^b AR_{i,\tau}$.",
            "Cumulative abnormal return:\n  $$\\mathrm{CAR}_{i}[a,b] = \\sum_{\\tau=a}^{b} AR_{i,\\tau}$$",
        ),
        (
            r"Surprise spread: $g(\tau) = \overline{\mathrm{CAR}}_{\mathrm{Beat}}(\tau) - \overline{\mathrm{CAR}}_{\mathrm{Miss}}(\tau)$.",
            "Surprise spread:\n  $$g(\\tau) = \\overline{\\mathrm{CAR}}_{\\mathrm{Beat}}(\\tau) - \\overline{\\mathrm{CAR}}_{\\mathrm{Miss}}(\\tau)$$",
        ),
    ],
    Path("question_7/summary.md"): [
        (
            r"Main price-scaled formula: $$e^{P}_{i,q} = \frac{Est_{i,q} - Actual_{i,q}}{P_{i,t^*-11}}$$",
            "Main price-scaled formula:\n  $$e^{P}_{i,q} = \\frac{\\mathrm{Est}_{i,q} - \\mathrm{Actual}_{i,q}}{P_{i,t^*-11}}$$",
        ),
    ],
    Path("question_9/summary.md"): [
        (
            r"Initial cohort satisfies $0 < \text{PBR}_{start} < 1$; *recovered* means ending $\text{PBR}_{end} \ge 1$, *stayed low* means ending $\text{PBR}_{end} < 1$",
            "Initial cohort satisfies $`0 < \\mathrm{PBR}_{\\mathrm{start}} < 1`$; *recovered* means ending $`\\mathrm{PBR}_{\\mathrm{end}} \\ge 1`$, *stayed low* means ending $`\\mathrm{PBR}_{\\mathrm{end}} < 1`$",
        ),
    ],
}

# Agar ayrim fayllarda '_' belgisi allaqachon tushib qolgan bo'lsa, ular uchun ham zaxira qidiruv:
import re
for path, pairs in fixes.items():
    if not path.exists():
        print(f"[TOPILMADI] {path}")
        continue
    txt = path.read_text(encoding="utf-8")
    orig = txt
    for old, new in pairs:
        if old in txt:
            txt = txt.replace(old, new)
    # Q9 dagi soddaroq regex (agar kursiv aralashgan bo'lsa)
    if path.name == "summary.md" and "question_9" in str(path):
        txt = re.sub(
            r"\$0\s*<\s*\\text\{PBR\}_?\{start\}\s*<\s*1\$",
            r"$`0 < \\mathrm{PBR}_{\\mathrm{start}} < 1`$",
            txt,
        )
        txt = re.sub(
            r"\$\\text\{PBR\}_?\{end\}\s*\\ge\s*1\$",
            r"$`\\mathrm{PBR}_{\\mathrm{end}} \\ge 1`$",
            txt,
        )
    if txt != orig:
        path.write_text(txt, encoding="utf-8")
        print(f"[TUZATILDI] {path}")
    else:
        print(f"[O'ZGARISH YO'Q / QO'LDA KO'RING] {path}")