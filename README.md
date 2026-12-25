# Which early-season alarms can a Player Development department trust?

**Headline: a fastball that is 1 mph slower by the end of June than in the same months last year stays down in the second half 78% of the time, against 29% for pitchers without that alarm. Most other skill alarms are right about half the time. A half-season drop in a hitter's xwOBA persists no more often than no alarm at all, yet those hitters are more than twice as likely to disappear from the second half.**

![Alarm reliability](figures/alarm_reliability.png)

**Decision question:** which players show a real decline in a skill, which are going through a temporary fluctuation, and where should Player Development intervene?

**What was tested:** every MLB player-season 2016–2026. Each player's first half is compared with the **same months of the previous season**. An *alarm* fires when a skill is worse by a fixed threshold (for example, 1 mph of fastball velocity or 3 points of whiff%). The outcome is whether the decline was still at least half that size in the second half. Out-of-sample test seasons: 2023–2026.

| Skill (in-season) | Alarm persisted | No alarm (base rate) | Lift (95% CI) | Missing from 2nd half: alarm vs none |
|:--|--:|--:|:--|:--|
| **P · Fastball velocity (−1 mph)** | **78%** | 29% | **+49 pts (41 to 57)** | 26% vs 17% |
| H · Chase% (+3 pts) | 55% | 32% | +22 pts (14 to 31) | 21% vs 16% |
| H · Whiff% (+3 pts) | 51% | 30% | +21 pts (13 to 30) | 20% vs 13% |
| P · Whiff% (−3 pts) | 55% | 38% | +16 pts (7 to 25) | 20% vs 20% |
| H · K% (+3 pts) | 52% | 36% | +16 pts (7 to 25) | 23% vs 14% |
| H · Hard-hit% (−5 pts) | 48% | 34% | +13 pts (5 to 22) | 21% vs 15% |
| H · Average exit velocity (−1.5 mph) | 42% | 32% | +10 pts (1 to 18) | 21% vs 15% |
| P · K% (−3 pts) | 53% | 44% | +9 pts (−0.4 to 18) | 26% vs 18% |
| P · Chase% induced (−3 pts) | 41% | 35% | +6 pts (−9 to 21) | 36% vs 18% |
| P · Hard-hit% allowed (+4 pts) | 42% | 36% | +6 pts (−5 to 17) | 19% vs 20% |
| **H · xwOBA (−.025)** | **41%** | 38% | **+3 pts (−5 to 11)** | **27% vs 12%** |

P = pitcher, H = hitter. The lift and missing-player columns are exploratory (not pre-registered); the alarm persistence rates are pre-registered outputs.

## Findings

1. **Fastball velocity is the one early alarm to act on.** A 1-mph drop by June persisted 78% of the time in-season. A late-season drop (second half vs the same months last year) carried into the next season's first half 84% of the time. It also becomes reliable fast: about **190 fastballs** in each window (roughly 3–4 starts for a starter) are enough for half of the observed change to be real. Pitchers with a velocity alarm were also more likely to be missing from the second half (26% vs 17%).

2. **Most other alarms are a coin flip, with real but modest lift.** Hitter chase, whiff and K% alarms persist about half the time, 16–22 points above the base rate. For those skills a half season is far from enough: half of an early change becomes reliable only after roughly 1,300–1,600 swings or PA in each window, more than a full season.

3. **Do not act on a half-season xwOBA drop.** It persisted 41% of the time against 38% without an alarm, a gap that could be zero. But those hitters were missing from the second half **27% of the time against 12%** (95% CI of the gap: +10 to +22 points). `INTERPRETATION`: clubs appear to react to early xwOBA drops (benching, demotion), even though the drop alone says little about where the skill is going. Some of those players may have recovered if they had kept playing.

4. **The pre-registered engine mostly did not beat the simple alarm (`NOT CONFIRMED`).** The engine shrinks each early change by its sample size to split "real decline" from "fluctuation".
   - It worked for **pitcher K%** in-season: its "real declines" persisted 62% of the time vs 42% for its "fluctuations" (difference +20 points, 95% CI +5 to +34) `CONFIRMED`.
   - For 4 skills the difference was not significant. For 6 one of the groups had fewer than 20 players, so the test could not be run (`NOT TESTABLE`). For velocity, almost every alarm is real, so there is no fluctuation group left to compare.
   - The offseason version was not confirmed for any skill.
   - Full results: `output/summary.csv` and `output/results.json`.

## How long to wait before trusting a change

K is the effective sample at which half of an early change is real (fit on 2016–2022). With two equal windows (this year vs the same months last year), each window needs about 2K.

| Skill | K (in-season) | Each window needs about |
|:--|--:|:--|
| P · Fastball velocity | 94 fastballs | ~190 fastballs (3–4 starts) |
| P · K% | 299 batters faced | ~600 BF (about a full season) |
| P · Whiff% | 335 swings | ~670 swings |
| H · Average exit velocity | 323 balls in play | ~650 BIP |
| H · K% | 683 PA | ~1,370 PA |
| H · Chase% | 765 out-of-zone pitches | ~1,530 |
| H · Whiff% | 794 swings | ~1,590 swings |
| H · xwOBA | 994 PA | ~2,000 PA |

All values: `output/summary.csv`.

## Where to intervene (`INTERPRETATION`, not tested)

Public data cannot show whether an intervention works. This map turns the findings into a starting point for a PD staff.

| Alarm | Trust level | First check | Then |
|:--|:--|:--|:--|
| Fastball velocity −1 mph | High: act | Arm health and workload (alarmed pitchers go missing more often) | Strength and power, mechanics (release, extension), recovery |
| Hitter chase% / whiff% / K% up | Medium: watch and confirm | Pitch mix and locations faced, vision | Swing decisions and approach work |
| Hitter exit velocity / hard-hit% down | Medium: watch and confirm | Hand and wrist health | Bat speed and strength, contact point |
| Pitcher whiff% down | Medium: watch and confirm | Pitch shape and release changes | Arsenal and sequencing review |
| Hitter xwOBA down | Low: do not act on it alone | Look at the components above | Avoid benching on xwOBA alone |

## 2027 watchlist

`output/watchlist_2027.csv` classifies every 2026 second-half change against the second half of 2025, using the offseason engine fit on 2016–2025. 60 pitchers have a velocity drop classed as real.

**Case check of the velocity list** (`output/watchlist_2027_velocity_checked.csv`, with a public source for each case). I checked the top 12 by estimated real drop, plus three more further down the list: Hunter Greene, Max Fried and Mitch Keller.

| Result of the check | Pitchers |
|:--|:--|
| **Injury in 2026** (8) | Bailey Ober (elbow inflammation, flexor strain), Casey Mize (groin, adductor, ankle), Clay Holmes (fractured fibula), Caleb Ferguson (oblique), Tony Santillan (oblique, then hip labral tear), Hunter Greene (UCL surgery in August), Max Fried (elbow bone bruise, twice), Mitch Keller (season-ending arm injury) |
| **Role change**, which explains part of the drop (2) | Reid Detmers (reliever to starter), Carmen Mlodzinski (rotation and bulk relief) |
| **No injury reported** (3) | Paul Skenes, Shane Baz, Ryan Walker |

Four more on the list (Griffin Jax, Kyle Leahy, Miles Mikolas, Justin Wrobleski) changed role according to their 2025 and 2026 starts; they were not checked in the news. The other 43 were not checked.

`INTERPRETATION`: in this check, most "real" velocity drops came with a documented injury, which matches the higher disappearance rate of velocity alarms. This was not a systematic test: the pitchers checked were the top of the list, and injuries were found through news searches. Skenes, Baz and Walker are the cases a PD staff would investigate first, because the drop has no public explanation.

## Method

- **Data:** Baseball Savant Statcast search, regular season, grouped by player, per half (opening day to June 30; July 1 to the end), 2015–2026 (`src/pull_data.py`).
- **Three queries per window:** all pitches, out-of-zone pitches (zones 11–14) and, for pitchers, four-seam fastballs and sinkers.
- **Engine:** early change d1 shrunk to ĉ = d1 · n / (n + K), where n is the effective sample of both windows and K is fit by least squares on training seasons (`src/engine.py`).
- **Classes:** "real decline" if ĉ is worse than half the threshold; "fluctuation" if the raw change crosses the threshold but ĉ does not.
- **Uncertainty:** bootstrap over players, 2,000 draws.
- **Pre-registration:** `PREREGISTRATION.md` was committed before the data was downloaded. The addendum was committed after the synthetic checks and before any real-data fit. The git history shows the order.
- **Known-answer tests** (`tests/`, 5):
  - When part of each change is real, the engine must separate real from noise.
  - On pure noise, almost nothing may be called real.
  - Comparing with the previous full season must fake persistence. This test is what led to the addendum.

```bash
pip install -r requirements.txt
python src/pull_data.py
cd src && python run.py && python reliability.py && python figure.py
python -m pytest tests -q
```

## Decisions made after pre-registration (before real data)
- **Baseline changed from the previous full season to the same months of the previous season.** The synthetic check showed that comparing both halves with the same full season shares its sampling error and makes pure noise look persistent. This also removes normal in-season patterns: fastball velocity rises into the summer.
- **The shrinkage uses the effective sample of both windows,** not the current window alone.

## Limitations
- **"Missing from the second half"** means falling below the minimum sample, so it mixes injury, demotion, benching and a lighter role. It is not a confirmed injury.
- **Savant rounds average velocity to 0.1 mph,** so the 1-mph threshold has ties.
- **Thresholds** were set in advance from practice, not optimized. Other thresholds would give other rates.
- **Hard-hit% is combined across windows** using balls in play as the denominator; Savant's own denominator may differ slightly.
- **Bat speed and sprint speed** are not included. Bat tracking starts in 2024, too few seasons to train and test; sprint speed is published only per season.
- **Survivorship:** players who lose their job are not scored for persistence, for any rule.

---

# ¿Qué alarmas tempranas puede creer un departamento de desarrollo? (ES)

**Titular: una recta que al cierre de junio va 1 mph más lenta que en los mismos meses del año anterior sigue abajo en la segunda mitad el 78% de las veces, contra 29% en los pitchers sin esa alarma. Casi todas las demás alarmas aciertan cerca de la mitad de las veces. Una caída de xwOBA en media temporada no se mantiene más que no tener alarma, pero esos bateadores tienen más del doble de probabilidad de desaparecer de la segunda mitad.**

## Hallazgos
1. **La velocidad de la recta es la única alarma temprana para actuar.**
   - Una caída de 1 mph se mantuvo el 78% de las veces en la temporada y el 84% hacia el año siguiente.
   - Se vuelve confiable rápido: con unas 190 rectas en cada periodo, entre 3 y 4 aperturas.
2. **Casi todas las demás alarmas son una moneda al aire.** En chase%, whiff% y K% de bateadores, la alarma se mantiene cerca de la mitad de las veces, entre 16 y 22 puntos por encima de la tasa base. Media temporada no alcanza para confiar en esos cambios.
3. **No hay que actuar solo por una caída de xwOBA en media temporada.**
   - La caída se mantuvo 41% de las veces, contra 38% sin alarma.
   - Pero esos bateadores desaparecieron de la segunda mitad el 27% de las veces, contra 12%.
   - `INTERPRETATION`: los equipos parecen reaccionar a esa caída aunque diga poco del futuro.
4. **El motor prerregistrado casi nunca le ganó a la alarma simple (`NOT CONFIRMED`).**
   - Funcionó en el K% de los pitchers: 62% contra 42% (`CONFIRMED`).
   - En las demás habilidades no fue significativo o no se pudo probar.

## Dónde intervenir (`INTERPRETATION`)
| Alarma | Qué hacer |
|:--|:--|
| Velocidad de la recta | Actuar: revisar primero la salud del brazo y la carga de trabajo; después fuerza, potencia y mecánica |
| Chase%, whiff% o K% de bateadores | Vigilar y confirmar antes de actuar |
| Exit velocity o hard-hit% de bateadores | Vigilar y confirmar antes de actuar |
| xwOBA de bateadores | No actuar con ese dato solo |

## Limitaciones
- "Desaparecer de la segunda mitad" mezcla lesión, bajada a las menores, banca o menos uso.
- Los umbrales se fijaron de antemano, sin optimizarlos.
- De la lista de velocidad 2027 revisé 15 pitchers: 8 tuvieron una lesión en 2026, 2 cambiaron de rol y 3 no tienen lesión reportada (Skenes, Baz y Walker). Los demás no se revisaron.

---
*Emerson Jimenez · Emerson Performance · https://ejimenezperformance.github.io*
