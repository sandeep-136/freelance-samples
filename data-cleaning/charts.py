import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import FuncFormatter

INK, MUTED, ACCENT, WARN, GRID = "#1c2430", "#6b7280", "#2f6f6a", "#a8442f", "#e5e7eb"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9, "axes.edgecolor": GRID,
                     "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": MUTED})

log = json.load(open("cleaning-log.json"))
blank = log["blank_before"]
rows = log["input_rows"]

# Chart 1: empty cells by column, before cleaning
items = sorted(blank.items(), key=lambda kv: kv[1])
labels = [k for k, _ in items]
vals = [v / rows * 100 for _, v in items]
fig, ax = plt.subplots(figsize=(6.6, 2.9), dpi=300)
bars = ax.barh(labels, vals, color=ACCENT, height=0.62)
for b, (k, v) in zip(bars, items):
    ax.text(b.get_width() + 1.2, b.get_y() + b.get_height() / 2, f"{v/rows*100:.1f}%  ({v:,})",
            va="center", fontsize=7.5, color=INK)
ax.set_xlim(0, 100)
ax.set_xlabel("Share of the 17,880 rows where the cell is empty")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:.0f}%"))
ax.grid(axis="x", color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
ax.tick_params(axis="y", length=0, labelsize=8.5, colors=INK)
plt.tight_layout()
plt.savefig("charts/missing-values-before.png", bbox_inches="tight", facecolor="white")
plt.close()

# Chart 2: rows kept against rows dropped
kept = log["rows_after_dedup"]
exact = log["exact_duplicates_removed"]
near = log["near_duplicates_removed"]
fig, ax = plt.subplots(figsize=(6.6, 1.9), dpi=300)
left = 0
for value, color, label in ((kept, ACCENT, f"Kept  {kept:,}"), (exact, WARN, f"Exact duplicates  {exact:,}"),
                            (near, "#c98a76", f"Case/spacing duplicates  {near:,}")):
    ax.barh([0], [value], left=left, color=color, height=0.42)
    ax.text(left + value / 2, 0, label, ha="center", va="center", color="white", fontsize=8.5,
            fontweight="bold" if color == ACCENT else "normal")
    left += value
ax.set_xlim(0, rows)
ax.set_ylim(-0.5, 0.5)
ax.set_yticks([])
ax.set_xlabel(f"Rows in the file: {rows:,}.  Removed: {exact + near:,} ({(exact+near)/rows*100:.1f}%).")
ax.xaxis.set_major_formatter(FuncFormatter(lambda v, p: f"{v:,.0f}"))
ax.grid(axis="x", color=GRID, linewidth=0.8)
ax.set_axisbelow(True)
for s in ("top", "right", "left"):
    ax.spines[s].set_visible(False)
plt.tight_layout()
plt.savefig("charts/rows-kept-vs-dropped.png", bbox_inches="tight", facecolor="white")
plt.close()
print("charts written")
