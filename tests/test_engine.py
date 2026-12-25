"""Known-answer checks on synthetic players, in both directions."""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import engine as E  # noqa: E402

SK = E.BY_KEY["fb_velo"]   # T = 1.0 mph, down is bad


def synth(change_sd: float, n_players=1500, noise=2.0, seed=3) -> pd.DataFrame:
    """Per-pitch noise `noise` mph; true level changes between seasons by N(0, change_sd), constant within a season."""
    rng = np.random.default_rng(seed)
    level = rng.normal(94, 2, n_players)
    rows = []
    for y in E.YEARS:
        level = level + rng.normal(0, change_sd, n_players)
        for h in (1, 2):
            n = rng.integers(150, 700, n_players).astype(float)
            obs = level + rng.normal(0, noise, n_players) / np.sqrt(n)
            rows.append(pd.DataFrame({"player_id": np.arange(n_players), "name": "x", "role": "pitcher", "year": y,
                                      "half": h, "skill": SK.key, "num": obs * n, "n": n}))
    return pd.concat(rows, ignore_index=True)


def run(w, mode="in_season", train=range(2016, 2023), test=range(2023, 2027)):
    d = E.pairs(w, SK, mode)
    K = E.fit_K(d[d.year.isin(train)])
    c = E.classify(d[d.year.isin(test)], K, SK.T)
    return K, c


def test_real_change_is_separated_from_noise():
    K, c = run(synth(change_sd=1.0, noise=12.0))
    s = E.stats_for(c)
    assert s["H1_diff"] > 0.10
    assert c.engine.mean() > 0.05


def test_pure_noise_gives_no_real_declines():
    K, c = run(synth(change_sd=0.0))
    assert K > 5_000                     # early changes carry almost nothing
    assert c.engine.mean() < 0.01        # and almost nobody is called a real decline


def test_shared_baseline_fakes_persistence():
    """Why the addendum: against the previous full season, pure noise still 'persists',
    because the first and second half share the baseline's error. Same-window baselines remove it."""
    w = synth(change_sd=0.0, noise=6.0)
    K_shared, _ = run(w, "season_baseline")
    K_indep, _ = run(w, "in_season")
    assert K_shared < K_indep / 10


def test_offseason_mode_uses_independent_windows():
    K, c = run(synth(change_sd=1.0, noise=12.0), "offseason", train=range(2016, 2022), test=range(2022, 2026))
    assert E.stats_for(c)["H1_diff"] > 0.10


def test_classify_arithmetic():
    d = pd.DataFrame({"player_id": [1, 2, 3], "d1": [-2.0, -1.2, -0.2], "n_early": [400, 100, 400],
                      "d2": [-1.0, 0.0, 0.0], "vanished": [False] * 3})
    c = E.classify(d, K=400, T=1.0)
    assert list(c.cls) == ["real decline", "fluctuation", "no alarm"]   # -2*0.5=-1.0 ; -1.2*0.2=-0.24
    assert list(c.persisted) == [True, False, False]
