"""Exploratory (not pre-registered): how much more often does a naive early alarm persist than the base rate,
and are alarmed players more likely to disappear from the second window (injury, demotion)? Bootstrap over players."""
import numpy as np
import pandas as pd

import engine as E

OUT = E.ROOT / "output"


def boot(g, f, B=2000, seed=5):
    rng = np.random.default_rng(seed)
    idx = list(g.groupby("player_id").indices.values())
    v = [f(g.iloc[np.concatenate([idx[i] for i in rng.integers(0, len(idx), len(idx))])]) for _ in range(B)]
    return np.nanpercentile(v, [2.5, 97.5]).round(3).tolist()


def lift(g):
    s = g[~g.vanished]
    return s[s.naive].persisted.mean() - s[~s.naive].persisted.mean()


def vanish(g):
    return g[g.naive].vanished.mean() - g[~g.naive].vanished.mean()


t = pd.read_csv(OUT / "test_rows.csv")
rows = []
for (sk, mode), g in t.groupby(["skill", "mode"], sort=False):
    s = g[~g.vanished]
    rows.append({"skill": E.BY_KEY[sk].label, "role": E.BY_KEY[sk].role, "mode": mode, "n_scored": len(s),
                 "alarms": int(s.naive.sum()), "alarm_persist": round(s[s.naive].persisted.mean(), 3),
                 "base_persist": round(s[~s.naive].persisted.mean(), 3), "lift": round(lift(g), 3), "lift_ci": boot(g, lift),
                 "vanish_alarm": round(g[g.naive].vanished.mean(), 3), "vanish_noalarm": round(g[~g.naive].vanished.mean(), 3),
                 "vanish_diff_ci": boot(g, vanish)})
d = pd.DataFrame(rows)
d.to_csv(OUT / "alarm_reliability.csv", index=False)
print(d.to_string())
