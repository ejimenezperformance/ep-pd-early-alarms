# Pre-registration: MLB Player Development Decision Engine

Written and committed before any model was fit and before any half-season data was downloaded.
Only one sample query (2025 first half, 2016 first half) was run to confirm the columns exist.

## Decision question
Which players show a **real decline** in a skill, which are going through a **temporary statistical fluctuation**,
and in which should the Player Development department intervene?

## Data
Baseball Savant Statcast search, regular season, grouped by player, 2015–2026, split into two windows per season:
first half (opening day to June 30) and second half (July 1 to the end). Three queries per window:
all pitches, out-of-zone pitches (zones 11–14, for chase rate) and, for pitchers, fastballs (four-seam and sinker).

## Skills and thresholds (fixed in advance)
A *decline* is a change in the bad direction. **T** is the smallest change a PD staff would act on.

| Role | Skill | Bad direction | T | Sample unit (n) | Min n, half | Min n, baseline season |
|:--|:--|:--|--:|:--|--:|--:|
| Pitcher | Fastball velocity (mph) | down | 1.0 | fastballs | 100 | 300 |
| Pitcher | Whiff% (whiffs / swings) | down | 3.0 pts | swings | 150 | 400 |
| Pitcher | Chase% induced | down | 3.0 pts | out-of-zone pitches | 250 | 600 |
| Pitcher | K% | down | 3.0 pts | batters faced | 100 | 250 |
| Pitcher | Hard-hit% allowed | up | 4.0 pts | balls in play | 75 | 200 |
| Hitter | Average exit velocity (mph) | down | 1.5 | balls in play | 75 | 200 |
| Hitter | Hard-hit% | down | 5.0 pts | balls in play | 75 | 200 |
| Hitter | Whiff% | up | 3.0 pts | swings | 150 | 400 |
| Hitter | Chase% | up | 3.0 pts | out-of-zone pitches | 250 | 600 |
| Hitter | K% | up | 3.0 pts | plate appearances | 100 | 250 |
| Hitter | xwOBA | down | 0.025 | plate appearances | 100 | 250 |

## In-season engine (primary)
- **Baseline:** the player's previous full season.
- **Early change:** d1 = first-half value − baseline, signed so that negative is a decline.
- **Persistent change estimate:** ĉ = d1 · n1 / (n1 + K), where n1 is the first-half sample and K is a
  per-skill constant fit by weighted least squares of the second-half change d2 on d1, using **training seasons only**.
- **Classes:**
  - **Real decline:** ĉ worse than T/2. The engine expects at least half the threshold to stay.
  - **Fluctuation:** raw d1 worse than T, but ĉ not worse than T/2.
  - **No alarm:** everyone else.
- **Naive rule (what most dashboards do):** alarm if raw d1 is worse than T.
- **Outcome ("persisted"):** second-half change d2 worse than T/2, against the same baseline.
- **Training seasons:** 2016–2022 (2020 has no first half and is skipped). **Test seasons:** 2023, 2024, 2025, 2026.
- Players must meet the minimum n in the first half, the second half and the baseline season to be scored.
  Players who disappear in the second half are counted separately for every class.

## Offseason engine (secondary)
Same structure at season level. Change = season *t* − season *t*−1, outcome = season *t*+1 − season *t*−1.
K is fit on *t* = 2016–2021 and tested on *t* = 2022–2025. Minimum n is the baseline-season minimum for all three seasons.

## Hypotheses and decision rules
Uncertainty: bootstrap over players, 2,000 draws, pooled over the test seasons.

| | Hypothesis | `CONFIRMED` if |
|:--|:--|:--|
| H1 | Among players the naive rule flags, "real decline" persists more often than "fluctuation" (per skill) | difference ≥ 10 points **and** 95% CI > 0 |
| H2 | The engine's alarms are more precise than the naive rule's: P(persisted given alarm) (per skill) | difference ≥ 10 points **and** 95% CI > 0 |
| H3 | Same as H1 for the offseason engine (per skill) | same rule |

Results are reported per skill. A skill that fails is reported as `NOT CONFIRMED`, with the estimate.
The recall of each rule (the share of persisted declines it caught) is reported next to precision, so a precise but blind engine cannot look good.

## Outputs fixed in advance
- Per skill: K, the sample needed before half of an early change can be trusted (n = K), precision and recall of both rules, and false alarms avoided per season.
- **2027 offseason watchlist:** 2026 vs 2025 changes classified as real decline or fluctuation.
- **Intervention map** (labeled `INTERPRETATION`, not tested): for each skill with a real decline, the type of PD response and what to check first. Public data cannot show whether an intervention works.

## Known-answer checks before real data
Synthetic players: when part of each early change is real, the engine's "real decline" group must persist more than its "fluctuation" group. When early changes are pure noise, K must come out very large and almost nothing should be classed as real decline.

## Addendum (after the synthetic checks, before any real-data fit)
The synthetic checks found two problems with the design above. Both are fixed for every rule (engine and naive) alike.

1. **Shared baseline fakes persistence.** When the first and second half are both compared with the previous
   *full season*, they share that season's sampling error. On pure-noise synthetic data this made early changes look
   persistent (K about 50 times smaller than it should be). **Fix:** each window is compared with the **same window
   of the previous season**, whose errors are independent:
   - In-season: d1 = first half *t* − first half *t*−1; outcome d2 = second half *t* − second half *t*−1.
   - Offseason: d1 = second half *t* − second half *t*−1; outcome d2 = first half *t*+1 − first half *t*−1.
   This also removes the normal in-season pattern (for example, fastball velocity rises into the summer).
   Both windows of each comparison, and the baseline season, must meet the minimum n.
2. **Both windows add noise.** The shrinkage uses the effective sample n = 1 / (1/n_current + 1/n_baseline window),
   not the current window alone.

The offseason test seasons become *t* = 2022–2025 (outcome in the first half of *t*+1 ≤ 2026), training *t* = 2016–2021.
The 2027 watchlist uses the offseason engine: second half 2026 vs second half 2025.

Note: H2 compares two different targets (the engine flags an expected persistent change of T/2; the naive rule flags
a raw drop of T), so it can fail even when the engine is well calibrated. It stays as written and is reported as is.
