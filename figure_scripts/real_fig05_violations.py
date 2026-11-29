"""Real Figure 5, panel (a) only: feasibility-violation rate per router, test split (243 x 3 contracts).
Measured offline from the typed stand-in (no model calls). The retry-tax panel is NOT built here:
it needs real S2 retry runs, which the free tier did not provide.
Reads logs/violations_offline.json; writes ../paper/figures/real_fig05_violation_rate.png.
"""
import json, os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(HERE, "logs", "violations_offline.json")))
names = list(d["policies"].keys())
vals = [d["policies"][n]["violation_rate"] for n in names]
fig, ax = plt.subplots(figsize=(5.2, 2.8))
b = ax.bar(range(len(names)), vals, color=["#1f8a55", "#c0392b", "#d9822b", "#7a4fd1"])
ax.set_xticks(range(len(names)))
ax.set_xticklabels([n.replace(" ", "\n", 1) for n in names], fontsize=7)
ax.set_ylabel("feasibility-violation rate", fontsize=7)
ax.set_ylim(0, 0.8)
ax.tick_params(labelsize=7)
for rect, v in zip(b, vals):
    ax.text(rect.get_x() + rect.get_width() / 2, v, f"{v:.3f}", ha="center", va="bottom", fontsize=6)
ax.set_title(f"Test split, {d['rows']} rows (243 items x 3 contracts). Measured; no model calls.", fontsize=7)
fig.tight_layout()
fig.savefig(os.path.join(HERE, "..", "paper", "figures", "real_fig05_violation_rate.png"), dpi=200)
print("wrote real_fig05_violation_rate.png")
