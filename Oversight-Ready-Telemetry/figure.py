"""Figures 1 and 2 from results/results.json."""
import json, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

r = json.load(open("results/results.json"))
INK, MUTED, GRID, BG = "#0b0b0b", "#52514e", "#c3c2b7", "#fcfcfb"
plt.rcParams.update({"font.family": "serif", "font.serif": ["Times New Roman", "DejaVu Serif"],
                     "font.size": 7.5, "axes.linewidth": 0.6,
                     "figure.facecolor": BG, "axes.facecolor": BG})


def style(ax):
    ax.grid(axis="y", color=GRID, linewidth=0.4, alpha=0.7, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color(GRID)
    ax.tick_params(length=2, width=0.5, colors=MUTED)


# ---------------------------------------------------------------- Figure 1
fac = r["factorial"]
base = r["cost_ledger"]["base_bytes_per_traj"]
fig, ax = plt.subplots(figsize=(3.25, 2.75), dpi=300)
xs = [(f["bytes"] / base - 1) * 100 for f in fac]
ax.scatter(xs, [f["joint_checkable"] for f in fac], s=3, color="#b9b8ae", linewidths=0,
           zorder=2, label="all designs")
for mode, col, ls, lab in (("checkable", "#4a3aa7", "-", "checkable frontier"),
                           ("any", "#eb6834", "--", "assertion frontier")):
    fr = r["pareto"][mode]
    px, py = [], []
    for i, p in enumerate(fr):
        x = (p["bytes"] / base - 1) * 100
        if i:
            px.append(x); py.append(py[-1])
        px.append(x); py.append(p["joint"])
    ax.plot(px, py, color=col, linestyle=ls, linewidth=1.4, zorder=3, label=lab)
named = r["named"]
pts = {"OTEL": (0, named["OTEL"]["joint"]),
       "GUARD": ((named["GUARD"]["bytes_per_traj"] / base - 1) * 100, named["GUARD"]["joint"]),
       "TYPED": ((named["TYPED"]["bytes_per_traj"] / base - 1) * 100, 1.0),
       "MIN-CHECK": ((named["MIN-CHECK"]["bytes_per_traj"] / base - 1) * 100, 1.0),
       "MIN-ASSERT": ((named["MIN-ASSERT"]["bytes_per_traj"] / base - 1) * 100, 1.0)}
off = {"OTEL": (4, -7), "GUARD": (-6, 5), "TYPED": (-6, -9),
       "MIN-CHECK": (5, -10), "MIN-ASSERT": (4, 4)}
for k, (x, y) in pts.items():
    ax.plot([x], [y], marker="o", markersize=4, color=INK, markeredgecolor=BG,
            markeredgewidth=0.8, zorder=4)
    ax.annotate(k, (x, y), xytext=off[k], textcoords="offset points", fontsize=6.2,
                color=MUTED, ha="left" if off[k][0] >= 0 else "right")
style(ax)
ax.set_ylim(0, 1.08)
ax.set_xlim(-2, 76)
ax.set_xlabel("serialised bytes above OTel GenAI spans (%)", fontsize=7.5, color=MUTED)
ax.set_ylabel("joint resolve-and-correct rate", fontsize=7.5, color=MUTED)
ax.legend(frameon=False, fontsize=6.2, loc="lower left", labelcolor=MUTED, ncol=3,
          bbox_to_anchor=(-0.17, 1.02), markerscale=2.5, columnspacing=0.8, handlelength=1.8, handletextpad=0.4)
fig.subplots_adjust(left=0.15, right=0.97, top=0.85, bottom=0.15)
fig.savefig("fig1.png", dpi=300, facecolor=BG)

# ---------------------------------------------------------------- Figure 2
deg = r["degradation"]
ps = sorted(deg.keys(), key=float)
x = [float(p) for p in ps]
SER = [("TYPED (gap-unaware)", "TYPED, no gap check", "#2a78d6", ":", "o"),
       ("MIN-CHECK", "MIN-CHECK", "#eb6834", "--", "s"),
       ("MIN-ASSERT", "MIN-ASSERT", "#1baf7a", "-.", "^"),
       ("TYPED", "TYPED, gap check", "#4a3aa7", "-", "D")]
fig, axes = plt.subplots(2, 1, figsize=(3.25, 3.7), sharex=True, dpi=300)
for ax, k, ttl, lim in ((axes[0], "coverage", "(a) Coverage", 1.05),
                        (axes[1], "wrong", "(b) Wrong answers, share of all determinations", 0.05)):
    for name, lab, col, ls, mk in SER:
        ax.plot(x, [deg[p][name][k] for p in ps], color=col, linestyle=ls, marker=mk,
                linewidth=1.5, markersize=3.6, markeredgewidth=0, label=lab, zorder=3,
                clip_on=False)
    ax.set_ylim(0, lim)
    style(ax)
    ax.set_title(ttl, fontsize=8, loc="left", color=INK, pad=4)
    ax.set_ylabel("proportion", fontsize=7.5, color=MUTED)
axes[1].set_yticks([0, 0.01, 0.02, 0.03, 0.04, 0.05])
axes[1].set_xlabel("fraction of spans lost", fontsize=7.5, color=MUTED)
axes[1].set_xticks(x)
axes[1].set_xticklabels(["0", "", ".05", ".10", ".20", ".40"], fontsize=6.5)
axes[0].legend(frameon=False, fontsize=6.2, ncol=2, loc="lower left",
               bbox_to_anchor=(0, 1.12), handlelength=2.4, columnspacing=1.0,
               labelcolor=MUTED)
fig.subplots_adjust(left=0.16, right=0.97, top=0.865, bottom=0.115, hspace=0.32)
fig.savefig("fig2.png", dpi=300, facecolor=BG)
print("saved")
