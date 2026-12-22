from pathlib import Path
import numpy as np
import pandas as pd

p = Path("question 1-4/q1/data/q1_market_cap_ranks.csv")
out_md = Path("question 1-4/q1/summary.md")
if p.exists():
    df = pd.read_csv(p)
    if {"rank_start", "rank_end"}.issubset(df.columns) and df["rank_start"].notna().sum() >= 30:
        w = df.dropna(subset=["rank_start", "rank_end"]).copy()
        obs = float((w["rank_end"] - w["rank_start"]).abs().mean())
        rng = np.random.default_rng(42)
        perms = [float(np.mean(np.abs(rng.permutation(w["rank_end"].values) - w["rank_start"].values))) for _ in range(1000)]
        perm_mean = float(np.mean(perms))
        p_val = float(np.mean([x <= obs for x in perms]))
        extra = (
            f"\n\n## Permutation Check (Chan et al., 2003 adaptation)\n"
            f"- Observed mean |rank move|: **{obs:.2f}**\n"
            f"- 1,000-shuffle mean: **{perm_mean:.2f}** (empirical p-value: **{p_val:.4f}**)\n"
        )
        out_md.write_text(out_md.read_text(encoding="utf-8") + extra, encoding="utf-8")
        print("Q1 permutation check qo'shildi:", obs, perm_mean, p_val)
    else:
        print("Q1 da rank_start/rank_end yetarli emas; faqat mavjud summary saqlandi.")