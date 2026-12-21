"""Figures 1 and 2 from results/summary.json."""
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

S = json.load(open("results/summary.json"))
INK, MUTED, GRID, BG = "#0b0b0b", "#52514e", "#c3c2b7", "#fcfcfb"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 7.5, "axes.linewidth": 0.6,
                     "figure.facecolor": BG, "axes.facecolor": BG})
CL = ["D1", "D2", "D3", "D4", "D5", "D6", "D7"]


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.4, alpha=0.7, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(length=2, width=0.5, colors=MUTED)


# ---------------------------------------------------------------- Figure 1
SER = [("Session as case (OTel)", S["cf"]["session|align|latest|keep"], "#b9b8ae"),
       ("Parsed case id (OTel)", S["cf"]["heuristic|align|any|keep"], "#2a78d6"),
       ("Case id + effect signature (P, F)", S["cf"]["object+F|align|case|keep"], "#eb6834"),
       ("Process + evidence (P, R, C, F, B)", S["factorial"]["PRCFB|checkable|any"]["combined"], "#4a3aa7")]
fig, ax = plt.subplots(figsize=(3.25, 2.6), dpi=300)
x = np.arange(len(CL) + 1)
w = 0.2
for i, (lab, v, col) in enumerate(SER):
    ys = [v["recall"][c] for c in CL] + [v["fa"]]
    ax.bar(x + (i - 1.5) * w, ys, w, color=col, label=lab, zorder=3, linewidth=0)
ax.axvline(len(CL) - 0.5, color=GRID, linewidth=0.6, linestyle=":")
ax.set_xticks(x)
ax.set_xticklabels(CL + ["False\nalarms"], fontsize=6.6)
ax.set_ylim(0, 1.05)
ax.set_ylabel("share of cases flagged", fontsize=7.5, color=MUTED)
style(ax)
ax.legend(frameon=False, fontsize=6.0, loc="lower left", bbox_to_anchor=(-0.02, 1.0), ncol=2,
          labelcolor=MUTED, handlelength=1.2, columnspacing=0.8)
fig.subplots_adjust(left=0.13, right=0.98, top=0.82, bottom=0.14)
fig.savefig("fig1.png", dpi=300, facecolor=BG)

# ---------------------------------------------------------------- Figure 2
led, otel = S["ledger_per_case"], S["bytes_per_case"]["otel"]
CORE = "PRCFBK"
fig, ax = plt.subplots(figsize=(3.25, 2.5), dpi=300)
pts = {}
for k, v in S["factorial"].items():
    name, mode, nop = k.split("|")
    if nop != "any":
        continue
    groups = "" if name == "-" else name
    if mode == "checkable" and "K" in groups:
        continue
    if mode == "any" and "K" not in groups:
        continue
    b = sum(led[g] for g in groups) / otel * 100
    m = v["combined"]["macro"]
    pts[(groups, mode)] = (b, m)
    ax.scatter([b], [m], s=7 if mode == "checkable" else 6, zorder=2, linewidths=0,
               color="#8f8e86" if mode == "checkable" else "#e9b79f",
               marker="o" if mode == "checkable" else "^")
lab = {("", "checkable"): ("OTel", (4, -3)), ("P", "checkable"): ("P", (3, 3)),
       ("PF", "checkable"): ("P F", (-3, -9)), ("RCFB", "checkable"): ("R C F B (no case id)", (4, -9)),
       ("PRCFB", "checkable"): ("P R C F B", (6, -10)), ("PFK", "any"): ("P F K (asserted)", (-3, 4))}
for key, (t, off) in lab.items():
    bx, by = pts[key]
    ax.plot([bx], [by], marker="o" if key[1] == "checkable" else "^", markersize=4.2,
            color=INK if key[1] == "checkable" else "#eb6834", markeredgecolor=BG, markeredgewidth=0.7, zorder=4)
    ax.annotate(t, (bx, by), xytext=off, textcoords="offset points", fontsize=6.2, color=MUTED,
                ha="left" if off[0] >= 0 else "right")
ax.axvline(sum(led[g] for g in "VMH") / otel * 100, color=GRID, linewidth=0.6, linestyle="--")
ax.annotate("governance layer V M H\n(no detection gain)", (sum(led[g] for g in "VMH") / otel * 100, 0.62),
            xytext=(-3, 0), textcoords="offset points", fontsize=6.0, color=MUTED, ha="right")
style(ax)
ax.set_ylim(0.6, 1.05)
ax.set_xlim(-2, 70)
ax.set_xlabel("serialised bytes above OTel GenAI spans (%)", fontsize=7.5, color=MUTED)
ax.set_ylabel("macro detection score", fontsize=7.5, color=MUTED)
fig.subplots_adjust(left=0.14, right=0.97, top=0.96, bottom=0.16)
fig.savefig("fig2.png", dpi=300, facecolor=BG)
print("saved")
