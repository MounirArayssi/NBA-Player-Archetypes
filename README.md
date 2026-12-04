# NBA Player Archetypes

Positions describe a player's size, not his job. This project labels every NBA
player-season from **2013-14 to 2025-26** by the role he actually played, using nine
archetypes built from NBA.com tracking, play-type and box-score data.

Every qualified player-season gets two scores per archetype:

- **Fit** (0-100): how closely his style matches the role.
- **Quality** (0-100): how well he performs it.

The two are kept apart on purpose. Stephen Curry's 2017-18 season is the
highest-quality Scoring Creator season in the data (99.6), but his fit for the role is
only 68.2.

| Archetype | In short |
|---|---|
| Offensive Engine | High-usage creator the offense runs through, as scorer *and* passer |
| Scoring Creator | Creates his own shot (starters and efficient bench scorers alike) |
| Facilitator | Pass-first ball handler |
| Pure Shooter | Movement and catch-and-shoot specialist |
| Stretch Big | Big who spaces the floor with the three |
| Interior Anchor | Big who protects the rim and finishes inside |
| Defensive Specialist | Low-usage player whose value is defense |
| 3&D | Perimeter player who spaces the floor and defends |
| Connector | Low-usage, do-a-bit-of-everything glue player |

A player-season holds at most one offensive and one defensive label, plus any hybrid
labels (3&D, Connector). Over the 13 seasons, 4,706 player-seasons qualify (500+
minutes) and 2,199 receive at least one label.

**Figures:**
- `outputs/archetype_publication/figures/`: the final charts.
- `outputs/archetype_visual_review/figures/`: the wider set of draft charts.

The chart code itself is not part of this repository.

*An independent, non-commercial project for research and entertainment, built entirely
from publicly available data. See the [disclaimer](#disclaimer).*

---

## Setup

Requires Python 3.10 or newer.

```powershell
python -m venv .venv
.venv\Scripts\pip install -r requirements.txt
```

On macOS or Linux, use `.venv/bin/python` in place of `.venv\Scripts\python` in the
commands below.

## Reproducing the data

The data is not in the repository. Running the pipeline rebuilds it on your machine in
`data/`. There are three steps.

### 1. Download the public data

```powershell
.venv\Scripts\python -m src.fetch_all
```

This command downloads:
- NBA.com stats, through [`nba_api`](https://github.com/swar/nba_api);
- position shares from Basketball-Reference;
- shot and foul data from pbpstats.com.

How the download behaves:
- **It's slow on purpose.** Requests are paced and retried because NBA.com throttles fast clients, so the first run takes a while.
- **It can be stopped and restarted.** Every response is saved under `data/raw/`, and a re-run only downloads what is missing.
- **It reports what went wrong.** Failed calls are listed at the end and retried on the next run.

You can limit a run with options, for example
`--seasons 2024-25 2025-26` or `--sources general tracking`.

### 2. Add DARKO (manual)

[DARKO](https://www.darko.app) impact ratings are used for quality scores and part of
the defense scores. They are not downloaded automatically.

For each season:
1. Open the DARKO leaderboard.
2. Open its Time Machine and set it to the **last day of that regular season**, for example `https://www.darko.app/?asof=2019-04-10`.
3. Click *Download CSV*.
4. Save the file with the season at the end of its name:

```
data/external/darko_eos/darko-dpm-leaderboard_18-19.csv
```

Use end-of-season files: opening-day exports are preseason projections, and the loader
warns if a file looks like one.

The pipeline still runs without DARKO, but quality scores will be blank and the defense
scores fall back to tracking and matchup data, so the results will differ from the
published figures.

### 3. Build, classify and report

```powershell
.venv\Scripts\python -m src.build_player_seasons   # merge every source into one table
.venv\Scripts\python -m src.quality_report         # data quality report
.venv\Scripts\python -m src.features               # metrics the rules use
.venv\Scripts\python -m src.classify               # requirements, fit, labels, quality
.venv\Scripts\python -m src.eras                   # consecutive same-label seasons
.venv\Scripts\python -m src.archetype_report       # validation report
.venv\Scripts\python -m src.post1_numbers          # summary numbers per archetype
.venv\Scripts\python -m src.rotations              # each team's top 7 with labels
.venv\Scripts\python -m src.team_report            # archetypes by team tier vs the league
```

These steps only read local files and finish in seconds to minutes. After changing a
rule, re-run from `src.classify` on.

**Adding a season:**
1. Set `seasons.last` in `config/settings.yaml`.
2. Run `src.fetch_all` for that season.
3. Add its DARKO file.
4. Rebuild from step 3.

---

## How it works

```
config/endpoints.yaml -----------------------+
                                             v
1. Fetch     src.fetch_all               ->  data/raw/                   (cached downloads)
                                             |
data/external/darko_eos/  (DARKO, manual) ---+
                                             v
2. Build     src.build_player_seasons    ->  player_seasons.parquet      (one row per player-season)
                                             |
config/archetypes.yaml ----------------------+
                                             v
3. Classify  src.features                ->  player_features.parquet
             src.classify                ->  player_archetypes.parquet   (labels, fit, quality)
                                             |
                                             v
4. Teams     src.rotations               ->  team_rotations.parquet      (top 7 per team-season)
                                             |
                                             v
5. Report    report scripts              ->  reports/*.md
```

Each step reads the output of the one above it. Each input on the left joins the
pipeline at the step that uses it. The report scripts are `src.quality_report`,
`src.archetype_report`, `src.post1_numbers` and `src.team_report`. All output tables are
written to `data/processed/`.

**Qualified.** 500+ regular-season minutes, scaled down for the shortened 2019-20 and
2020-21 seasons.

**Percentiles.** Every stat is ranked against qualified players **of the same season**:
league-wide, or within a position group (perimeter or frontcourt, from
Basketball-Reference position shares). The rules move with the league instead of being
fixed to one era. For example, the share of frontcourt players taking 3+ threes per 100
possessions rose from 29.5% (2013-16) to 67.2% (2023-26).

For every qualified player-season:

1. **Role minimum.** He must have had a real rotation role. Otherwise he is *Below
   minimum*, though his fit scores are still computed. He needs both:
   - regular-season plus playoff games of at least 50% of the season; and
   - any one of these:
     - 20+ MPG;
     - 20+ MPG over 8+ playoff games;
     - top 8 on his team in minutes at 14+ MPG;
     - started at least half the season's games.
2. **Requirements.** Each archetype has pass/fail requirements, for example *usage at
   or above the 85th percentile*. He must meet all of them. A requirement whose data is
   missing counts as failed.
3. **Fit.** The average of his percentiles on the archetype's style stats. If a stat
   isn't available that season, it is left out of the average rather than counted as 0.
4. **Labels.** From the archetypes he qualifies for, he keeps at most one offensive and
   one defensive label, plus any hybrids:
   - **Offense:** Offensive Engine wins outright. Otherwise Scoring Creator vs
     Facilitator, higher fit wins. Otherwise Pure Shooter vs Stretch Big, higher fit
     wins.
   - **Defense:** Interior Anchor wins over Defensive Specialist.
   - **Hybrid:** 3&D and Connector are always kept.

   For example, Draymond Green 2021-22 is a Facilitator, a Defensive Specialist and a
   Connector.
5. **No label.** A player who meets the role minimum but qualifies for no archetype is
   either:
   - *Leans X*: he meets every requirement of X except one, missed by 5 percentile
     points or less; or
   - *Role Player*: everyone else.
6. **Quality.** For label holders: 50% DARKO overall-impact percentile plus 50% role
   skill. Role skill is the stats that measure the job, for example points per 100 and
   true shooting for a Scoring Creator. Quality ranks label holders. It never adds or
   removes a label. It is blank when a player has no DARKO value.

**Defense scores.** Two blends are used:
- **3&D defense (`def_3d`):**
  - From 2017-18: 40% DARKO defensive DPM + 30% matchup difficulty (who he guarded) +
    30% defensive tracking.
  - Before 2017-18, when there is no matchup data: 60% DARKO + 40% tracking.
- **Defensive impact (`def_impact`):** 60% DARKO defensive DPM + 40% defensive tracking.

**Team rotations.** Each team-season's top 7 players by minutes played for that team.
For playoff teams, regular-season and playoff minutes are weighted 50/50. Each player
carries his full-season labels.

Team tiers, highest reached:
- Champion
- Finalist
- Conference finalist
- Successful: 50-win pace or won a playoff series
- Rest

### Reports

| File | Contents |
|---|---|
| `reports/data_quality.md` | Missing data by source and season, name matching, spot checks |
| `reports/archetype_report.md` | Cutoffs, which requirements block the most players, labels per season, top fits |
| `reports/post1_numbers.md` | Per archetype: counts, top quality and fit seasons, most seasons held, overlaps |
| `reports/team_report.md` | Archetype shares of rotation spots by team tier vs the league |

---

## Look up a player

```powershell
.venv\Scripts\python -m src.player "Jayson Tatum"
```

This prints his labels for every season, with fit and quality for every archetype. Add
an archetype, and optionally a season, to see each requirement with his value, the
cutoff and how far he missed by:

```powershell
.venv\Scripts\python -m src.player "tatum" --archetype "scoring creator" --season 2018-19
```

Part of a name is enough if it's unique, and accents don't matter (`jokic`). The
archetype can be given in three ways:
- its name;
- the start of its name (`scor`);
- a short code: `eng`, `sc`, `fac`, `3&d`, `ia`, `sb`, `ds`, `con`, `ps`.

---

## Customizing the archetypes

All rules live in **`config/archetypes.yaml`**. Edit it, then re-run `src.classify` and
`src.archetype_report`.

### Requirement syntax

```yaml
- {metric: usg, op: ">=", threshold: P85}
```

| `threshold` | Meaning |
|---|---|
| `P85` | 85th percentile of qualified players that season |
| `P65 (PER)` / `P55 (FRONT)` | ... among perimeter / frontcourt players only |
| `P85 (GROUP)` | ... within the player's own position group |
| `P65 (REF)` | fixed value: that percentile in 2018-19, used for every season |
| `LG-0.02` | league average that season minus 0.02 (used for 3P%) |
| `1.0` | a fixed number |

`op` can be `>=`, `<=`, `>` or `<`.

Other requirement types:

| Syntax | Meaning |
|---|---|
| `{group: perimeter}` | position group |
| `{any: [req, req]}` | one must pass |
| `{all: [req, req]}` | every one must pass (useful inside `any`) |
| `{at_least: 2, of: [req, req, req]}` | at least that many must pass |

YAML anchors (`&name` / `*name`) reuse a block of requirements.

### Fit metrics

```yaml
fit:
  - {metric: pot_ast_p100, dir: up}     # higher = better fit
  - {metric: ast_usg, dir: down}        # lower = better fit
```

`pool` sets who the percentiles are compared against: `league`, `perimeter`,
`frontcourt` or `group`.

`half: <name>` splits the fit into two halves that count equally. 3&D, for example, is
split into shooting and defense.

### Using a new stat

1. Find the column in `data/processed/player_seasons.parquet` (for example
   `misc_PTS_PAINT`).
2. Add a metric in `build_features()` in `src/features.py`:
   ```python
   f["paint_pts_p100"] = ps["misc_PTS_PAINT"] / ps["adv_POSS"] * 100
   ```
3. Use `paint_pts_p100` in `archetypes.yaml`.
4. Run `src.features`, `src.classify` and `src.archetype_report`.

### Other settings

| File | Contents |
|---|---|
| `config/settings.yaml` | Seasons, the 500-minute rule, the reference season, request pacing, folder paths, rotation and tier rules |
| `config/endpoints.yaml` | Which NBA.com datasets are downloaded, and from which season each exists |
| `config/name_overrides.csv` | Manual Basketball-Reference to NBA.com name matches |

---

## File map

### Download (`src/fetch_all.py` runs all of these)

| File | Downloads |
|---|---|
| `src/collect/general.py` | Totals, per-100, advanced, scoring splits, misc, games started |
| `src/collect/shot_locations.py` | Shots by zone |
| `src/collect/tracking.py` | Time of possession, touches, passing, drives, catch-and-shoot, pull-ups, rebounding |
| `src/collect/defense.py` | Rim protection, opponent FG% vs expected |
| `src/collect/playtypes.py` | Synergy play types (isolation, pick-and-roll, spot-up, ...) |
| `src/collect/hustle.py` | Deflections, loose balls, screen assists (2016-17+) |
| `src/collect/matchups.py` | Who guarded whom (2017-18+) |
| `src/collect/teams.py` | Team game logs, player minutes per team |
| `src/collect/playoffs.py` | Playoff minutes and series results |
| `src/collect/pbpstats.py` | Assisted shots by zone, charges and loose-ball fouls drawn |
| `src/collect/bbref_positions.py` | Basketball-Reference position shares, matched to NBA.com IDs |
| `src/collect/nba_common.py` | Shared NBA.com fetch and table-flattening code |

### Build, classify and report

| File | Purpose |
|---|---|
| `src/config.py` | Reads the config files; seasons and paths |
| `src/http_client.py` | NBA.com requests with pacing and retries |
| `src/cache.py` | Saves downloads to `data/raw/` and logs them in `data/raw/manifest.csv` |
| `src/build_player_seasons.py` | Merges every source into the processed tables |
| `src/external.py` | Loads the DARKO files from `data/external/` |
| `src/quality_report.py` | Writes `reports/data_quality.md` |
| `src/features.py` | Builds the metrics the rules refer to |
| `src/classify.py` | Applies `archetypes.yaml`: role minimum, requirements, fit, labels, quality |
| `src/eras.py` | Collapses consecutive same-label seasons into eras |
| `src/archetype_report.py` | Writes `reports/archetype_report.md` |
| `src/post1_numbers.py` | Writes `reports/post1_numbers.md` |
| `src/player.py` | Player lookup (see above) |
| `src/rotations.py` | Top-7 rotation per team-season, with labels, results and tier |
| `src/team_report.py` | Writes `reports/team_report.md` |

### Output tables (`data/processed/`)

| File | One row per |
|---|---|
| `player_seasons.parquet` | player-season (all merged stats) |
| `player_features.parquet` | player-season (classification metrics) |
| `player_archetypes.parquet` | player-season (requirements met, fit, labels, quality) |
| `player_eras.parquet` | player era per label track |
| `player_team_stints.parquet` | player-team-season |
| `player_playoff_stints.parquet` | player-team-season (playoffs) |
| `team_seasons.parquet` | team-season, including playoff results |
| `team_rotations.parquet` | rotation player per team-season |
| `matchup_pairs.parquet` | defender-attacker pair per season |

---

## Limitations

- **The requirements are judgment calls.** They were set by hand and checked against
  players with well-known roles, not fitted to an outcome. Players near a cutoff can flip
  with small changes.
- **Quality and the defense scores lean on DARKO.** Plus-minus-based ratings partly
  credit a player for his team's results.
- **Early seasons have less data.** Hustle stats start in 2016-17 and matchup data in
  2017-18, so early fit scores can rest on fewer stats.
- **Play types.** A player below Synergy's listing threshold counts as 0 for that play
  type. The exception is the incomplete 2023-24 spot-up, cut and transition lists,
  where unlisted players are left blank.
- **Labels are full-season.** A player traded mid-season carries the same labels for
  both teams.

## Stat conventions

All possessions, per-100 stats and ratings come from NBA.com. Basketball-Reference
estimates possessions with a formula, so its per-100 numbers differ slightly. Here it is
used only for position shares.

## Data sources

- NBA.com stats via [`nba_api`](https://github.com/swar/nba_api), including Second
  Spectrum tracking and Synergy play types
- [Basketball-Reference](https://www.basketball-reference.com): position shares
- [pbpstats.com](https://www.pbpstats.com): assisted shots by zone, charges and
  loose-ball fouls (data via pbpstats.com)
- [DARKO](https://www.darko.app): end-of-regular-season player impact ratings
  (downloaded manually; not redistributed here)

## Disclaimer

This is an independent, non-commercial project made for research and entertainment. It
is built entirely from publicly available data, listed above. It is not affiliated with
or endorsed by the NBA, its teams, or any of the data sources above. All data belongs
to its respective owners.

The archetypes are one way of describing player roles, not a definitive judgment of any
player. Nothing here is betting, financial or professional advice.
