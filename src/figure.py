"""README figure in EP colors: in-season alarms, persistence vs base rate, and disappearance."""
import ast

import matplotlib.pyplot as plt
import pandas as pd

import engine as E

NAVY, GOLD, GRAY, OFF, INK, LIGHT = "#0B1B33", "#B8862A", "#8A8F98", "#F5F3EC", "#1E2530", "#C9CED8"


def main():
    d = pd.read_csv(E.ROOT / "output" / "alarm_reliability.csv")
    d = d[d["mode"] == "in_season"].copy()
    d["who"] = d.role.map({"pitcher": "P", "batter": "H"}) + " · " + d.skill.str.replace(" (mph)", "", regex=False)
    d = d.sort_values("lift")
    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9.5})
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.6), dpi=170, gridspec_kw={"width_ratios": [1.35, 1]}, sharey=True)
    fig.patch.set_facecolor(OFF)
    y = range(len(d))

    ax = axes[0]
    for i, r in zip(y, d.itertuples()):
        lo, hi = ast.literal_eval(r.lift_ci)
        sig = lo > 0
        ax.plot([r.base_persist * 100, r.alarm_persist * 100], [i, i], color=NAVY if sig else LIGHT, lw=2.2, zorder=1)
        ax.scatter([r.base_persist * 100], [i], s=42, color=OFF, edgecolor=GRAY, lw=1.2, zorder=2)
        ax.scatter([r.alarm_persist * 100], [i], s=60, color=GOLD if sig else GRAY, edgecolor=NAVY, lw=0.8, zorder=3)
        ax.text(max(r.alarm_persist, r.base_persist) * 100 + 1.5, i,
                f"{r.alarm_persist*100:.0f}% vs {r.base_persist*100:.0f}%" + ("" if sig else "  (no clear lift)"),
                va="center", fontsize=8.6, color=INK)
    ax.set_yticks(list(y))
    ax.set_yticklabels(d.who)
    ax.set_xlim(20, 100)
    ax.set_xlabel("Share whose decline was still there in the second half (%)", color=INK)
    ax.set_title("Early alarm (gold) vs players without an alarm (white)", loc="left", fontsize=10.5, color=INK)

    ax = axes[1]
    for i, r in zip(y, d.itertuples()):
        lo, hi = ast.literal_eval(r.vanish_diff_ci)
        sig = lo > 0
        ax.plot([r.vanish_noalarm * 100, r.vanish_alarm * 100], [i, i], color=NAVY if sig else LIGHT, lw=2.2, zorder=1)
        ax.scatter([r.vanish_noalarm * 100], [i], s=42, color=OFF, edgecolor=GRAY, lw=1.2, zorder=2)
        ax.scatter([r.vanish_alarm * 100], [i], s=60, color=GOLD if sig else GRAY, edgecolor=NAVY, lw=0.8, zorder=3)
        ax.text(max(r.vanish_alarm, r.vanish_noalarm) * 100 + 1.2, i, f"{r.vanish_alarm*100:.0f}% vs {r.vanish_noalarm*100:.0f}%",
                va="center", fontsize=8.6, color=INK)
    ax.set_xlim(5, 50)
    ax.set_xlabel("Share missing from the second half: injury, demotion or benching (%)", color=INK)
    ax.set_title("Who disappears after an alarm", loc="left", fontsize=10.5, color=INK)

    for ax in axes:
        ax.set_facecolor(OFF)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(colors=INK)
    fig.suptitle("A 1-mph fastball drop by June is real 78% of the time. A half-season xwOBA drop is barely better than no alarm.",
                 x=0.01, ha="left", fontsize=12.5, fontweight="bold", color=NAVY)
    fig.text(0.01, 0.012, "Alarm = first half worse than the same months last year by the skill's threshold. Statcast 2023–2026 test seasons. "
             "Gray line = 95% CI includes no difference.  ·  Emerson Performance", fontsize=8, color=INK)
    fig.tight_layout(rect=(0, 0.03, 1, 0.94))
    fig.savefig(E.ROOT / "figures" / "alarm_reliability.png", facecolor=OFF)


if __name__ == "__main__":
    main()
