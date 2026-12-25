"""Player Development Decision Engine: real decline vs. fluctuation, per skill.
Implements PREREGISTRATION.md (see its addendum for the baseline definition)."""
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
YEARS = list(range(2015, 2027))


@dataclass(frozen=True)
class Skill:
    key: str
    role: str
    label: str
    down_is_bad: bool
    T: float
    m_half: int
    m_season: int
    unit: str


SKILLS = [
    Skill("fb_velo", "pitcher", "Fastball velocity (mph)", True, 1.0, 100, 300, "mph"),
    Skill("p_whiff", "pitcher", "Whiff%", True, 3.0, 150, 400, "pts"),
    Skill("p_chase", "pitcher", "Chase% induced", True, 3.0, 250, 600, "pts"),
    Skill("p_k", "pitcher", "K%", True, 3.0, 100, 250, "pts"),
    Skill("p_hardhit", "pitcher", "Hard-hit% allowed", False, 4.0, 75, 200, "pts"),
    Skill("h_ev", "batter", "Average exit velocity (mph)", True, 1.5, 75, 200, "mph"),
    Skill("h_hardhit", "batter", "Hard-hit%", True, 5.0, 75, 200, "pts"),
    Skill("h_whiff", "batter", "Whiff%", False, 3.0, 150, 400, "pts"),
    Skill("h_chase", "batter", "Chase%", False, 3.0, 250, 600, "pts"),
    Skill("h_k", "batter", "K%", False, 3.0, 100, 250, "pts"),
    Skill("h_xwoba", "batter", "xwOBA", True, 0.025, 100, 250, ""),
]
BY_KEY = {s.key: s for s in SKILLS}


def _num(df):
    for c in df.columns:
        if c != "player_name":
            df[c] = pd.to_numeric(df[c], errors="coerce")
    return df


def load_windows(raw: Path = RAW) -> pd.DataFrame:
    """Long table: player_id, name, role, year, half (1, 2), skill, value, n.
    Values are kept as numerator/denominator so halves combine exactly into seasons."""
    rows = []
    for role in ("batter", "pitcher"):
        p = "h" if role == "batter" else "p"
        for y in YEARS:
            for h in (1, 2):
                f_all = raw / f"{role}_{y}_h{h}_all.csv"
                if not f_all.exists() or f_all.stat().st_size < 10:
                    continue
                a = _num(pd.read_csv(f_all))
                if a.empty:
                    continue
                oz = _num(pd.read_csv(raw / f"{role}_{y}_h{h}_oz.csv"))
                base = a[["player_id", "player_name"]].copy()
                parts = {
                    f"{p}_whiff": (a.whiffs * 100, a.swings),
                    f"{p}_k": (a.so * 100, a.pa),
                    f"{p}_hardhit": (a.hardhit_percent * a.bip, a.bip),
                }
                if role == "batter":
                    parts["h_ev"] = (a.launch_speed * a.bip, a.bip)
                    parts["h_xwoba"] = (a.xwoba * a.pa, a.pa)
                o = oz.set_index("player_id").reindex(a.player_id)
                parts[f"{p}_chase"] = (o.swings.to_numpy() * 100, o.pitches.to_numpy())
                if role == "pitcher":
                    fb = _num(pd.read_csv(raw / f"pitcher_{y}_h{h}_fb.csv")).set_index("player_id").reindex(a.player_id)
                    parts["fb_velo"] = (fb.velocity.to_numpy() * fb.pitches.to_numpy(), fb.pitches.to_numpy())
                for k, (num, den) in parts.items():
                    d = base.copy()
                    d["role"], d["year"], d["half"], d["skill"] = role, y, h, k
                    d["num"], d["n"] = np.asarray(num, float), np.asarray(den, float)
                    rows.append(d)
    w = pd.concat(rows, ignore_index=True)
    w = w[(w.n > 0) & w.num.notna()]
    w = w.drop_duplicates(["player_id", "role", "year", "half", "skill"])
    return w.rename(columns={"player_name": "name"})


def seasons(w: pd.DataFrame) -> pd.DataFrame:
    s = w.groupby(["player_id", "role", "year", "skill"], as_index=False).agg(num=("num", "sum"), n=("n", "sum"), name=("name", "last"))
    s["value"] = s.num / s.n
    return s


def pairs(w: pd.DataFrame, skill: Skill, mode: str = "in_season") -> pd.DataFrame:
    """One row per player-year with the early change d1, its sample n1, and the outcome change d2.
    Changes are signed so that negative = decline.

    in_season : d1 = first half t vs first half t-1; d2 = second half t vs second half t-1
    offseason : d1 = second half t vs second half t-1; d2 = first half t+1 vs first half t-1
    season_baseline (pre-registered v1, kept for the synthetic check): d1 = first half t vs season t-1,
        d2 = second half t vs season t-1 (both share the baseline's sampling error)."""
    x = w[w.skill == skill.key].copy()
    x["value"] = x.num / x.n
    sign = 1.0 if skill.down_is_bad else -1.0
    H = x.pivot_table(index=["player_id", "year"], columns="half", values=["value", "n"])
    H.columns = [f"{a}{b}" for a, b in H.columns]
    H = H.reset_index()
    S = seasons(x)[["player_id", "year", "value", "n"]].rename(columns={"value": "sv", "n": "sn"})
    names = x.groupby("player_id").name.last()

    def get(df, yr_shift, cols):
        g = df.copy()
        g["year"] = g.year + yr_shift
        return g[["player_id", "year"] + cols].rename(columns={c: f"{c}_l{-yr_shift}" if yr_shift < 0 else f"{c}_p{yr_shift}" for c in cols})

    d = H.merge(get(H, 1, ["value1", "value2", "n1", "n2"]), on=["player_id", "year"], how="left")
    d = d.merge(get(S, 1, ["sv", "sn"]), on=["player_id", "year"], how="left")
    d = d.merge(get(H, -1, ["value1", "n1"]), on=["player_id", "year"], how="left")
    # after merges: *_p1 = previous year (t-1), *_l1 = next year (t+1)
    m1, m0 = skill.m_half, skill.m_season
    if mode == "in_season":
        ok = (d.n1 >= m1) & (d.n1_p1 >= m1) & (d.n2_p1 >= m1) & (d.sn_p1 >= m0)
        d = d[ok].copy()
        d["d1"] = sign * (d.value1 - d.value1_p1)
        d["n_early"] = 1 / (1 / d.n1 + 1 / d.n1_p1)      # both windows add noise to d1
        has = d.n2 >= m1
        d["d2"] = np.where(has, sign * (d.value2 - d.value2_p1), np.nan)
    elif mode == "offseason":
        ok = (d.n2 >= m1) & (d.n2_p1 >= m1) & (d.n1_p1 >= m1) & (d.sn_p1 >= m0)
        d = d[ok].copy()
        d["d1"] = sign * (d.value2 - d.value2_p1)
        d["n_early"] = 1 / (1 / d.n2 + 1 / d.n2_p1)
        has = d.n1_l1 >= m1
        d["d2"] = np.where(has, sign * (d.value1_l1 - d.value1_p1), np.nan)
    elif mode == "season_baseline":
        ok = (d.n1 >= m1) & (d.sn_p1 >= m0)
        d = d[ok].copy()
        d["d1"] = sign * (d.value1 - d.sv_p1)
        d["n_early"] = 1 / (1 / d.n1 + 1 / d.sn_p1)
        has = d.n2 >= m1
        d["d2"] = np.where(has, sign * (d.value2 - d.sv_p1), np.nan)
    else:
        raise ValueError(mode)
    d["vanished"] = d.d2.isna()
    d["name"] = d.player_id.map(names)
    return d[["player_id", "name", "year", "d1", "n_early", "d2", "vanished"]].reset_index(drop=True)


K_GRID = np.unique(np.round(np.logspace(0, 6.5, 400)))


def fit_K(d: pd.DataFrame) -> float:
    """K in c_hat = d1 * n / (n + K), least squares of d2 on that, over a log grid."""
    d = d.dropna(subset=["d2"])
    d1, n, d2 = d.d1.to_numpy(), d.n_early.to_numpy(), d.d2.to_numpy()
    sse = [np.sum((d2 - d1 * n / (n + K)) ** 2) for K in K_GRID]
    return float(K_GRID[int(np.argmin(sse))])


def classify(d: pd.DataFrame, K: float, T: float) -> pd.DataFrame:
    d = d.copy()
    d["c_hat"] = d.d1 * d.n_early / (d.n_early + K)
    d["naive"] = d.d1 <= -T
    d["engine"] = d.c_hat <= -T / 2
    d["fluct"] = d.naive & ~d.engine
    d["cls"] = np.select([d.engine, d.fluct], ["real decline", "fluctuation"], "no alarm")
    d["persisted"] = d.d2 <= -T / 2
    return d


def rate(x: pd.Series) -> float:
    return float(x.mean()) if len(x) else np.nan


def stats_for(c: pd.DataFrame) -> dict:
    s = c[~c.vanished]
    out = {
        "persist_real_among_naive": rate(s[s.naive & s.engine].persisted),
        "persist_fluct": rate(s[s.fluct].persisted),
        "precision_engine": rate(s[s.engine].persisted),
        "precision_naive": rate(s[s.naive].persisted),
        "recall_engine": rate(s[s.persisted].engine),
        "recall_naive": rate(s[s.persisted].naive),
    }
    out["H1_diff"] = out["persist_real_among_naive"] - out["persist_fluct"]
    out["H2_diff"] = out["precision_engine"] - out["precision_naive"]
    return out


def bootstrap(c: pd.DataFrame, B=2000, seed=11) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    g = c.groupby("player_id").indices
    idx = list(g.values())
    res = []
    for _ in range(B):
        pick = rng.integers(0, len(idx), len(idx))
        res.append(stats_for(c.iloc[np.concatenate([idx[i] for i in pick])]))
    return pd.DataFrame(res)
