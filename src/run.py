"""Run the pre-registered tests on real data and build the 2027 watchlist."""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import engine as E

OUT = E.ROOT / "output"
DESIGN = {
    "in_season": {"train": [y for y in range(2016, 2023) if y != 2020], "test": [2023, 2024, 2025, 2026], "H": "H1"},
    "offseason": {"train": list(range(2016, 2022)), "test": [2022, 2023, 2024, 2025], "H": "H3"},
}


def ci(a):
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    return [round(float(np.percentile(a, 2.5)), 3), round(float(np.percentile(a, 97.5)), 3)] if len(a) > 100 else [None, None]


def label(diff, c):
    return "CONFIRMED" if (diff is not None and not np.isnan(diff) and diff >= 0.10 and c[0] is not None and c[0] > 0) else "NOT CONFIRMED"


def main():
    OUT.mkdir(exist_ok=True)
    w = E.load_windows()
    results, table, allrows = {}, [], []
    for sk in E.SKILLS:
        results[sk.key] = {"label": sk.label, "role": sk.role, "T": sk.T}
        for mode, cfg in DESIGN.items():
            d = E.pairs(w, sk, mode)
            K = E.fit_K(d[d.year.isin(cfg["train"])])
            c = E.classify(d[d.year.isin(cfg["test"])], K, sk.T)
            s = E.stats_for(c)
            b = E.bootstrap(c)
            r = {"K": K, "n_scored": int((~c.vanished).sum()), "n_vanished": int(c.vanished.sum()),
                 **{k: (None if np.isnan(v) else round(v, 3)) for k, v in s.items()},
                 "H1_ci": ci(b.H1_diff), "H2_ci": ci(b.H2_diff)}
            sc0 = c[~c.vanished]
            r["n_real_among_naive"] = int((sc0.naive & sc0.engine).sum())
            r["n_fluct"] = int(sc0.fluct.sum())
            r["n_engine"] = int(sc0.engine.sum())
            r["primary_label"] = label(s["H1_diff"], r["H1_ci"])
            if min(r["n_real_among_naive"], r["n_fluct"]) < 20:
                r["primary_label"] = "NOT TESTABLE (a group has fewer than 20 players)"
            if mode == "in_season":
                r["H2_label"] = label(s["H2_diff"], r["H2_ci"])
            ns = len(cfg["test"])
            sc = c[~c.vanished]
            r["naive_alarms_per_season"] = round(sc.naive.sum() / ns, 1)
            r["naive_false_alarms_per_season"] = round((sc.naive & ~sc.persisted).sum() / ns, 1)
            r["fluct_recovered_per_season"] = round((sc.fluct & ~sc.persisted).sum() / ns, 1)
            r["fluct_persisted_per_season"] = round((sc.fluct & sc.persisted).sum() / ns, 1)
            r["vanish_rate"] = {k: round(float(c[c.cls == k].vanished.mean()), 3) if (c.cls == k).any() else None
                                for k in ("real decline", "fluctuation", "no alarm")}
            results[sk.key][mode] = r
            allrows.append(c.assign(skill=sk.key, mode=mode))
            table.append({"skill": sk.label, "role": sk.role, "mode": mode, "K": K, **{k: r[k] for k in (
                "n_scored", "persist_real_among_naive", "persist_fluct", "H1_diff", "precision_engine", "precision_naive",
                "recall_engine", "recall_naive", "naive_false_alarms_per_season", "fluct_recovered_per_season",
                "fluct_persisted_per_season", "n_real_among_naive", "n_fluct", "n_engine")}, "H1_ci": r["H1_ci"], "label": r["primary_label"]})
            print(sk.key, mode, "K", K, "n", r["n_scored"], "H1", r["H1_diff"], r["H1_ci"], r["primary_label"],
                  "| prec", r["precision_engine"], r["precision_naive"], "rec", r["recall_engine"], r["recall_naive"])
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    pd.DataFrame(table).to_csv(OUT / "summary.csv", index=False)
    pd.concat(allrows).to_csv(OUT / "test_rows.csv", index=False)

    # 2027 offseason watchlist: second half 2026 vs second half 2025, K fit on every completed offseason
    wl = []
    for sk in E.SKILLS:
        d = E.pairs(w, sk, "offseason")
        K = E.fit_K(d[d.year.between(2016, 2025)])
        c = E.classify(d[d.year == 2026], K, sk.T)
        c = c[c.cls != "no alarm"].assign(skill=sk.label, role=sk.role, K=K)
        wl.append(c[["player_id", "name", "role", "skill", "d1", "n_early", "c_hat", "cls", "K"]])
    wl = pd.concat(wl, ignore_index=True)
    wl["d1"], wl["c_hat"] = wl.d1.round(3), wl.c_hat.round(3)
    wl["n_early"] = wl.n_early.round(0)
    wl.sort_values(["cls", "role", "skill", "c_hat"]).to_csv(OUT / "watchlist_2027.csv", index=False)
    print(wl.groupby(["role", "skill", "cls"]).size())


if __name__ == "__main__":
    main()
