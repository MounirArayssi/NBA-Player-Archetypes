# Data quality report - player_seasons.parquet

6,942 player-seasons x 521 columns; 4,706 qualified; seasons 2013-14 to 2025-26.

## 1. Rows and qualified players per season

| index | players | qualified | min threshold | traded (n_teams>1) | qual. frontcourt | qual. perimeter |
|---|---|---|---|---|---|---|
| 2013-14 | 482 | 337 | 500 | 63 | 142 | 195 |
| 2014-15 | 492 | 366 | 500 | 76 | 145 | 221 |
| 2015-16 | 476 | 350 | 500 | 50 | 140 | 210 |
| 2016-17 | 486 | 355 | 500 | 53 | 146 | 209 |
| 2017-18 | 540 | 353 | 500 | 59 | 140 | 213 |
| 2018-19 | 530 | 361 | 500 | 86 | 143 | 218 |
| 2019-20 | 529 | 358 | 430 | 60 | 146 | 212 |
| 2020-21 | 540 | 371 | 439 | 79 | 148 | 223 |
| 2021-22 | 605 | 375 | 500 | 97 | 148 | 227 |
| 2022-23 | 539 | 367 | 500 | 70 | 150 | 217 |
| 2023-24 | 572 | 360 | 500 | 78 | 136 | 224 |
| 2024-25 | 569 | 375 | 500 | 81 | 154 | 221 |
| 2025-26 | 582 | 378 | 500 | 72 | 149 | 229 |
| TOTAL | 6942 | 4706 |  | 924 | 1887 | 2819 |

## 2. Missing-value rates by season (%)

Source-group average of column missing rates. Left: all players. Right: qualified players only. 100 = source not available that season.


### All players

| index | 2013-14 | 2014-15 | 2015-16 | 2016-17 | 2017-18 | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base totals | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| per 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| advanced | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| usage share | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scoring splits | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| misc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| shot zones | 1 | 1 | 0 | 1 | 1 | 1 | 1 | 0 | 2 | 1 | 1 | 1 | 0 |
| tracking: possessions | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: passing | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: drives | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: catch&shoot | 5 | 5 | 4 | 3 | 4 | 3 | 2 | 2 | 4 | 1 | 3 | 2 | 3 |
| tracking: pull-up | 7 | 6 | 5 | 4 | 5 | 5 | 4 | 3 | 5 | 3 | 5 | 4 | 4 |
| tracking: rebounding | 1 | 1 | 1 | 0 | 2 | 2 | 1 | 1 | 3 | 1 | 2 | 1 | 1 |
| rim protection | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| defense <6ft | 2 | 1 | 1 | 1 | 3 | 2 | 1 | 1 | 4 | 2 | 2 | 2 | 1 |
| defense overall vs exp. | 0 | 0 | 1 | 0 | 1 | 1 | 0 | 1 | 2 | 1 | 1 | 0 | 0 |
| pbpstats (counts) | 0 | 0 | 0 | 0 | 7 | 6 | 5 | 7 | 17 | 7 | 13 | 12 | 14 |
| play types (POSS) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 15 | 0 | 0 |
| hustle | 100 | 100 | 100 | 0 | 1 | 1 | 1 | 0 | 1 | 1 | 1 | 0 | 0 |
| matchups | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BBRef positions | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Qualified players

| index | 2013-14 | 2014-15 | 2015-16 | 2016-17 | 2017-18 | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| base totals | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| per 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| advanced | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| usage share | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| scoring splits | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| misc | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| shot zones | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: possessions | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: passing | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: drives | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| tracking: catch&shoot | 3 | 3 | 2 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| tracking: pull-up | 4 | 4 | 3 | 2 | 2 | 2 | 1 | 1 | 1 | 1 | 2 | 1 | 1 |
| tracking: rebounding | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| rim protection | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| defense <6ft | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| defense overall vs exp. | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pbpstats (counts) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| play types (POSS) | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 7 | 0 | 0 |
| hustle | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| matchups | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| BBRef positions | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### Per-column detail (qualified players; columns with any missing value)

<details><summary>Show table</summary>

| index | 2013-14 | 2014-15 | 2015-16 | 2016-17 | 2017-18 | 2018-19 | 2019-20 | 2020-21 | 2021-22 | 2022-23 | 2023-24 | 2024-25 | 2025-26 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| pt_cs_CATCH_SHOOT_FG_PCT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| pt_cs_CATCH_SHOOT_FG3M | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| pt_cs_CATCH_SHOOT_FG3A | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| pt_cs_CATCH_SHOOT_FG3_PCT | 10 | 9 | 7 | 5 | 5 | 4 | 2 | 2 | 3 | 2 | 3 | 3 | 3 |
| pt_cs_CATCH_SHOOT_EFG_PCT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 1 | 0 | 0 |
| pt_pu_PULL_UP_FG_PCT | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 2 | 1 | 1 |
| pt_pu_PULL_UP_FG3M | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| pt_pu_PULL_UP_FG3A | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| pt_pu_PULL_UP_FG3_PCT | 20 | 17 | 15 | 13 | 8 | 9 | 7 | 8 | 7 | 7 | 8 | 6 | 7 |
| pt_pu_PULL_UP_EFG_PCT | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 0 | 1 | 2 | 1 | 1 |
| syn_iso_PPP | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_FG_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_EFG_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_FT_POSS_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_TOV_POSS_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_SF_POSS_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_PLUSONE_POSS_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_iso_SCORE_POSS_PCT | 19 | 23 | 23 | 25 | 30 | 29 | 37 | 40 | 39 | 37 | 37 | 33 | 33 |
| syn_prbh_PPP | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_FG_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_EFG_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_FT_POSS_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_TOV_POSS_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_SF_POSS_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_PLUSONE_POSS_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prbh_SCORE_POSS_PCT | 41 | 39 | 34 | 35 | 32 | 32 | 29 | 32 | 29 | 29 | 28 | 26 | 24 |
| syn_prrm_PPP | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_FG_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_EFG_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_FT_POSS_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_TOV_POSS_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_SF_POSS_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_PLUSONE_POSS_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_prrm_SCORE_POSS_PCT | 50 | 50 | 51 | 51 | 54 | 53 | 49 | 48 | 46 | 37 | 37 | 32 | 34 |
| syn_spot_GP | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| syn_spot_POSS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| syn_spot_POSS_PCT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| syn_spot_PPP | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_PTS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| syn_spot_FG_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_EFG_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_FT_POSS_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_TOV_POSS_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_SF_POSS_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_PLUSONE_POSS_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_SCORE_POSS_PCT | 5 | 5 | 5 | 6 | 4 | 4 | 4 | 5 | 5 | 4 | 19 | 5 | 6 |
| syn_spot_listed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| syn_offscr_PPP | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_FG_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_EFG_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_FT_POSS_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_TOV_POSS_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_SF_POSS_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_PLUSONE_POSS_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_offscr_SCORE_POSS_PCT | 36 | 33 | 35 | 35 | 37 | 45 | 42 | 48 | 47 | 45 | 48 | 44 | 49 |
| syn_hoff_PPP | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_FG_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_EFG_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_FT_POSS_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_TOV_POSS_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_SF_POSS_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_PLUSONE_POSS_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_hoff_SCORE_POSS_PCT | 49 | 43 | 36 | 38 | 33 | 34 | 33 | 34 | 32 | 32 | 29 | 33 | 34 |
| syn_post_PPP | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_FG_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_EFG_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_FT_POSS_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_TOV_POSS_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_SF_POSS_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_PLUSONE_POSS_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_post_SCORE_POSS_PCT | 39 | 45 | 44 | 52 | 53 | 54 | 61 | 62 | 61 | 59 | 61 | 65 | 64 |
| syn_cut_GP | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 0 | 0 |
| syn_cut_POSS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 0 | 0 |
| syn_cut_POSS_PCT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 0 | 0 |
| syn_cut_PPP | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_PTS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 0 | 0 |
| syn_cut_FG_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_EFG_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_FT_POSS_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_TOV_POSS_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_SF_POSS_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_PLUSONE_POSS_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_SCORE_POSS_PCT | 14 | 17 | 15 | 15 | 16 | 14 | 18 | 21 | 15 | 16 | 27 | 17 | 17 |
| syn_cut_listed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 0 | 0 |
| syn_trans_GP | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| syn_trans_POSS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| syn_trans_POSS_PCT | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| syn_trans_PPP | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_PTS | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| syn_trans_FG_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_EFG_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_FT_POSS_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_TOV_POSS_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_SF_POSS_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_PLUSONE_POSS_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_SCORE_POSS_PCT | 3 | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 2 | 1 | 18 | 3 | 3 |
| syn_trans_listed | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |
| pbp_AtRimPctAssisted | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| pbp_ShortMidRangePctAssisted | 2 | 2 | 3 | 3 | 2 | 1 | 2 | 1 | 1 | 1 | 0 | 0 | 0 |
| pbp_LongMidRangePctAssisted | 2 | 5 | 4 | 6 | 4 | 8 | 13 | 12 | 13 | 13 | 13 | 16 | 15 |
| pbp_Corner3PctAssisted | 27 | 22 | 18 | 17 | 13 | 11 | 7 | 9 | 7 | 9 | 8 | 9 | 6 |
| pbp_Arc3PctAssisted | 24 | 21 | 18 | 14 | 11 | 8 | 6 | 7 | 6 | 7 | 8 | 8 | 6 |
| hus_G | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_MIN | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CONTESTED_SHOTS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CONTESTED_SHOTS_2PT | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CONTESTED_SHOTS_3PT | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_DEFLECTIONS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CHARGES_DRAWN | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_SCREEN_ASSISTS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_SCREEN_AST_PTS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_OFF_LOOSE_BALLS_RECOVERED | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_DEF_LOOSE_BALLS_RECOVERED | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_LOOSE_BALLS_RECOVERED | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_OFF_BOXOUTS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_DEF_BOXOUTS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_BOX_OUTS | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mu_pct_G | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mu_pct_F | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mu_pct_C | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| mu_partial_poss | 100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| corner3_share | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| pt_cs_CATCH_SHOOT_FG3A_p100 | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| pt_pu_PULL_UP_FG3A_p100 | 8 | 8 | 5 | 4 | 4 | 4 | 2 | 1 | 2 | 1 | 2 | 2 | 3 |
| hus_DEFLECTIONS_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_SCREEN_ASSISTS_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_SCREEN_AST_PTS_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_LOOSE_BALLS_RECOVERED_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CHARGES_DRAWN_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CONTESTED_SHOTS_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CONTESTED_SHOTS_2PT_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_CONTESTED_SHOTS_3PT_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| hus_BOX_OUTS_p100 | 100 | 100 | 100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| syn_spot_POSS_p100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 19 | 0 | 0 |
| syn_cut_POSS_p100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 27 | 0 | 0 |
| syn_trans_POSS_p100 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 18 | 0 | 0 |

</details>

## 3. Play types: % of qualified players NOT listed (filled with 0 possessions)

Synergy only lists players above a minimum-possession floor per play type. High values for e.g. PRRollman / Postup are expected (guards rarely roll or post). 'unknown' = NBA.com's player list is known to be incomplete for that season/type (endpoints.yaml synergy.incomplete_player_data), so unlisted players are left missing, not 0.

| index | Isolation | PRBallHandler | PRRollman | Spotup | OffScreen | Handoff | Postup | Cut | Transition |
|---|---|---|---|---|---|---|---|---|---|
| 2013-14 | 19 | 41 | 50 | 5 | 36 | 49 | 39 | 14 | 3 |
| 2014-15 | 23 | 39 | 50 | 5 | 33 | 43 | 45 | 17 | 2 |
| 2015-16 | 23 | 34 | 51 | 5 | 35 | 36 | 44 | 15 | 2 |
| 2016-17 | 25 | 35 | 51 | 6 | 35 | 38 | 52 | 15 | 3 |
| 2017-18 | 30 | 32 | 54 | 4 | 37 | 33 | 53 | 16 | 3 |
| 2018-19 | 29 | 32 | 53 | 4 | 45 | 34 | 54 | 14 | 2 |
| 2019-20 | 37 | 29 | 49 | 4 | 42 | 33 | 61 | 18 | 1 |
| 2020-21 | 40 | 32 | 48 | 5 | 48 | 34 | 62 | 21 | 2 |
| 2021-22 | 39 | 29 | 46 | 5 | 47 | 32 | 61 | 15 | 2 |
| 2022-23 | 37 | 29 | 37 | 4 | 45 | 32 | 59 | 16 | 1 |
| 2023-24 | 37 | 28 | 37 | 0 (+19 unknown) | 48 | 29 | 61 | 0 (+27 unknown) | 0 (+18 unknown) |
| 2024-25 | 33 | 26 | 32 | 5 | 44 | 33 | 65 | 17 | 3 |
| 2025-26 | 33 | 24 | 34 | 6 | 49 | 34 | 64 | 17 | 3 |

## 4. Basketball-Reference position matching

| SEASON | last_name+games | name | override |
|---|---|---|---|
| 2013-14 | 4 | 477 | 1 |
| 2014-15 | 1 | 491 | 0 |
| 2015-16 | 0 | 476 | 0 |
| 2016-17 | 0 | 486 | 0 |
| 2017-18 | 1 | 539 | 0 |
| 2018-19 | 3 | 527 | 0 |
| 2019-20 | 0 | 529 | 0 |
| 2020-21 | 1 | 539 | 0 |
| 2021-22 | 2 | 603 | 0 |
| 2022-23 | 0 | 539 | 0 |
| 2023-24 | 1 | 571 | 0 |
| 2024-25 | 1 | 567 | 1 |
| 2025-26 | 3 | 579 | 0 |

**Unmatched rows (reports/unmatched_bbref.csv): 0**

Non-exact matches (check by eye):

| SEASON | bbref_match_method | bbref_name | PLAYER_NAME | bbref_MP | MIN |
|---|---|---|---|---|---|
| 2013-14 | override | Hamady N'Diaye | Hamady Ndiaye | 74 | 74 |
| 2013-14 | last_name+games | Jeff Taylor | Jeffery Taylor | 629 | 629 |
| 2013-14 | last_name+games | Tony Mitchell | Tony Mitchell | 79 | 79 |
| 2013-14 | last_name+games | Tony Mitchell | Tony Mitchell | 10 | 10 |
| 2013-14 | last_name+games | Vítor Luiz Faverani | Vitor Faverani | 488 | 488 |
| 2014-15 | last_name+games | Jeff Taylor | Jeffery Taylor | 430 | 430 |
| 2017-18 | last_name+games | Vince Hunter | Vincent Hunter | 7 | 7 |
| 2018-19 | last_name+games | Cameron Reynolds | Cam Reynolds | 259 | 259 |
| 2018-19 | last_name+games | Mitch Creek | Mitchell Creek | 48 | 47 |
| 2018-19 | last_name+games | Vince Edwards | Vincent Edwards | 16 | 16 |
| 2020-21 | last_name+games | Cameron Reynolds | Cam Reynolds | 40 | 40 |
| 2021-22 | last_name+games | RJ Nembhard Jr. | Ruben Nembhard Jr. | 63 | 63 |
| 2021-22 | last_name+games | Tre Scott | Trevon Scott | 11 | 11 |
| 2023-24 | last_name+games | Matthew Hurt | Matt Hurt | 113 | 113 |
| 2024-25 | override | Cui Yongxi | Cui Cui | 10 | 10 |
| 2024-25 | last_name+games | Ron Holland | Ronald Holland II | 1266 | 1266 |
| 2025-26 | last_name+games | Adama-Alpha Bal | Adama Bal | 241 | 241 |
| 2025-26 | last_name+games | Ron Holland | Ronald Holland II | 1551 | 1550 |
| 2025-26 | last_name+games | Tre Scott | Trevon Scott | 182 | 182 |

## 5. Spot checks

Rates are fractions (0.25 = 25%); *_p100 = per 100 player possessions; positions are BBRef % of minutes.

### Draymond Green

| index | 2015-16 | 2018-19 | 2023-24 |
|---|---|---|---|
| team(s) | GSW | GSW | GSW |
| MIN | 2.81e+03 | 2.06e+03 | 1.49e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 0/0/0/80/20 | 0/0/59/39/2 | 0/0/3/80/17 |
| group | frontcourt | perimeter | frontcourt |
| USG% | 0.184 | 0.128 | 0.148 |
| AST% | 0.277 | 0.261 | 0.276 |
| TS% | 0.587 | 0.526 | 0.587 |
| AST/USG | 1.51 | 2.04 | 1.86 |
| 3PA rate | 0.315 | 0.391 | 0.347 |
| 3PA/100 | 4.3 | 3.7 | 4 |
| corner3 share | 0.0969 | 0.133 | 0.318 |
| RA FGA share | 0.52 | 0.391 | 0.376 |
| %FGM unassisted | 0.297 | 0.239 | 0.184 |
| %FGM unast. outside rim | 0.171 | 0.115 | 0.132 |
| touches/100 | 111 | 104 | 102 |
| sec/touch | 2.14 | 1.96 | 1.98 |
| pot. AST/100 | 18.5 | 17 | 18.2 |
| drives/100 | 5.37 | 2.16 | 4.64 |
| C&S 3PA/100 | 4.02 | 3.37 | 3.74 |
| top play types | spot 20%, trans 18%, prrm 13% | spot 28%, trans 20%, cut 14% | spot 26%, cut 17%, prrm 10% |
| rim contests/100 | 6.56 | 6.32 | 6.35 |
| opp FG% at rim | 0.546 | 0.58 | 0.603 |
| BLK/100 | 1.9 | 1.6 | 1.5 |
| STL/100 | 2 | 2.1 | 1.7 |
| opp FG% vs exp. (all) | -0.058 | -0.041 | -0.065 |
| deflections/100 |  | 4.77 | 3.58 |
| screen ast/100 |  | 3.1 | 4.33 |
| charges drawn/100 | 0.151 | 0.247 | 0.654 |
| contested reb share | 0.406 | 0.324 | 0.336 |
| guarding G/F/C |  | 24%/56%/20% | 24%/48%/27% |

### Derrick White

| index | 2018-19 | 2019-20 | 2023-24 |
|---|---|---|---|
| team(s) | SAS | SAS | BOS |
| MIN | 1.73e+03 | 1.68e+03 | 2.38e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 83/17/0/0/0 | 9/84/7/0/0 | 20/77/4/0/0 |
| group | perimeter | perimeter | perimeter |
| USG% | 0.178 | 0.183 | 0.183 |
| AST% | 0.206 | 0.203 | 0.209 |
| TS% | 0.555 | 0.593 | 0.611 |
| AST/USG | 1.16 | 1.11 | 1.14 |
| 3PA rate | 0.262 | 0.391 | 0.59 |
| 3PA/100 | 4 | 6 | 10 |
| corner3 share | 0.169 | 0.162 | 0.224 |
| RA FGA share | 0.308 | 0.299 | 0.163 |
| %FGM unassisted | 0.496 | 0.482 | 0.388 |
| %FGM unast. outside rim | 0.453 | 0.417 | 0.322 |
| touches/100 | 96.6 | 91.9 | 90.4 |
| sec/touch | 4.73 | 4.51 | 4.17 |
| pot. AST/100 | 11.9 | 12.1 | 12 |
| drives/100 | 16.2 | 14.6 | 9.3 |
| C&S 3PA/100 | 2.99 | 3.9 | 6.97 |
| top play types | prbh 35%, spot 28%, trans 14% | prbh 32%, spot 29%, trans 18% | spot 29%, prbh 28%, trans 20% |
| rim contests/100 | 4.31 | 5.87 | 5.61 |
| opp FG% at rim | 0.693 | 0.665 | 0.574 |
| BLK/100 | 1.3 | 1.6 | 1.8 |
| STL/100 | 1.9 | 1.2 | 1.5 |
| opp FG% vs exp. (all) | -0.005 | 0.013 | -0.016 |
| deflections/100 | 3.72 | 2.68 | 3.1 |
| screen ast/100 | 0.282 | 0.692 | 0.831 |
| charges drawn/100 | 0.254 | 0.83 | 0.142 |
| contested reb share | 0.174 | 0.258 | 0.226 |
| guarding G/F/C | 68%/25%/6% | 63%/32%/5% | 64%/29%/7% |

### Kevin Durant

| index | 2015-16 | 2018-19 | 2023-24 |
|---|---|---|---|
| team(s) | OKC | GSW | PHX |
| MIN | 2.58e+03 | 2.7e+03 | 2.79e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 0/0/74/26/0 | 0/0/21/69/10 | 0/0/6/85/9 |
| group | perimeter | frontcourt | frontcourt |
| USG% | 0.298 | 0.283 | 0.283 |
| AST% | 0.23 | 0.251 | 0.213 |
| TS% | 0.634 | 0.631 | 0.626 |
| AST/USG | 0.772 | 0.887 | 0.753 |
| 3PA rate | 0.348 | 0.281 | 0.283 |
| 3PA/100 | 9 | 6.7 | 7 |
| corner3 share | 0.0437 | 0.0799 | 0.167 |
| RA FGA share | 0.225 | 0.205 | 0.151 |
| %FGM unassisted | 0.45 | 0.51 | 0.421 |
| %FGM unast. outside rim | 0.485 | 0.554 | 0.435 |
| touches/100 | 86.1 | 93.3 | 90.1 |
| sec/touch | 3.36 | 3.6 | 3.47 |
| pot. AST/100 | 13.6 | 14.3 | 11.4 |
| drives/100 | 11.1 | 10.1 | 12.3 |
| C&S 3PA/100 | 5.05 | 2.91 | 4.65 |
| top play types | prbh 19%, trans 15%, iso 15% | trans 21%, prbh 19%, iso 16% | spot 18%, iso 18%, prbh 16% |
| rim contests/100 | 4.08 | 3.82 | 4.72 |
| opp FG% at rim | 0.61 | 0.586 | 0.607 |
| BLK/100 | 1.6 | 1.4 | 1.6 |
| STL/100 | 1.3 | 1 | 1.2 |
| opp FG% vs exp. (all) | -0.061 | -0.034 | -0.037 |
| deflections/100 |  | 2.03 | 2.01 |
| screen ast/100 |  | 1.03 | 0.583 |
| charges drawn/100 | 0 | 0.0516 | 0.0686 |
| contested reb share | 0.197 | 0.213 | 0.223 |
| guarding G/F/C |  | 34%/57%/8% | 31%/60%/9% |

### Duncan Robinson

| index | 2019-20 | 2020-21 | 2023-24 |
|---|---|---|---|
| team(s) | MIA | MIA | MIA |
| MIN | 2.17e+03 | 2.26e+03 | 1.9e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 1/75/22/3/0 | 0/45/34/21/0 | 0/25/53/23/0 |
| group | perimeter | perimeter | perimeter |
| USG% | 0.157 | 0.162 | 0.184 |
| AST% | 0.068 | 0.082 | 0.151 |
| TS% | 0.684 | 0.628 | 0.612 |
| AST/USG | 0.433 | 0.506 | 0.821 |
| 3PA rate | 0.882 | 0.855 | 0.701 |
| 3PA/100 | 13.5 | 13.3 | 12.1 |
| corner3 share | 0.246 | 0.204 | 0.243 |
| RA FGA share | 0.0786 | 0.0865 | 0.153 |
| %FGM unassisted | 0.059 | 0.044 | 0.148 |
| %FGM unast. outside rim | 0.0466 | 0.0338 | 0.142 |
| touches/100 | 54.1 | 60.7 | 66.6 |
| sec/touch | 1.4 | 1.64 | 2.1 |
| pot. AST/100 | 3.99 | 4.93 | 8.2 |
| drives/100 | 1.54 | 2.93 | 9.13 |
| C&S 3PA/100 | 11.1 | 9.95 | 7.92 |
| top play types | spot 33%, hoff 24%, offscr 18% | spot 28%, hoff 24%, offscr 17% | spot 29%, prbh 17%, hoff 17% |
| rim contests/100 | 3.61 | 4.91 | 3.54 |
| opp FG% at rim | 0.722 | 0.695 | 0.746 |
| BLK/100 | 0.4 | 0.4 | 0.4 |
| STL/100 | 0.8 | 0.9 | 1.2 |
| opp FG% vs exp. (all) | 0.003 | 0.025 | 0.007 |
| deflections/100 | 1.81 | 1.83 | 2.41 |
| screen ast/100 | 1.29 | 1.69 | 0.897 |
| charges drawn/100 | 0.201 | 0.282 | 0.0769 |
| contested reb share | 0.155 | 0.16 | 0.192 |
| guarding G/F/C | 55%/41%/4% | 53%/43%/5% | 54%/42%/5% |

### Brook Lopez

| index | 2015-16 | 2018-19 | 2023-24 |
|---|---|---|---|
| team(s) | BKN | MIL | MIL |
| MIN | 2.46e+03 | 2.32e+03 | 2.41e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 0/0/0/0/100 | 0/0/0/0/100 | 0/0/0/0/100 |
| group | frontcourt | frontcourt | frontcourt |
| USG% | 0.272 | 0.165 | 0.156 |
| AST% | 0.106 | 0.055 | 0.071 |
| TS% | 0.562 | 0.597 | 0.608 |
| AST/USG | 0.39 | 0.333 | 0.455 |
| 3PA rate | 0.0121 | 0.651 | 0.535 |
| 3PA/100 | 0.3 | 10.1 | 7.9 |
| corner3 share | 0.214 | 0.146 | 0.146 |
| RA FGA share | 0.362 | 0.183 | 0.293 |
| %FGM unassisted | 0.408 | 0.192 | 0.156 |
| %FGM unast. outside rim | 0.396 | 0.154 | 0.0591 |
| touches/100 | 77.3 | 58.4 | 48.1 |
| sec/touch | 2 | 1.49 | 1.5 |
| pot. AST/100 | 6.72 | 3.02 | 3.5 |
| drives/100 | 3.15 | 3.37 | 2.49 |
| C&S 3PA/100 | 0.284 | 8.8 | 7.14 |
| top play types | post 30%, prrm 21%, cut 14% | spot 39%, trans 14%, prrm 14% | prrm 22%, trans 9%, post 7% |
| rim contests/100 | 10.2 | 8.38 | 14.1 |
| opp FG% at rim | 0.52 | 0.525 | 0.532 |
| BLK/100 | 2.5 | 3.5 | 3.7 |
| STL/100 | 1.2 | 1 | 0.8 |
| opp FG% vs exp. (all) | -0.023 | -0.042 | -0.021 |
| deflections/100 |  | 1.62 | 2.08 |
| screen ast/100 |  | 2.35 | 4.73 |
| charges drawn/100 | 0 | 0 | 0 |
| contested reb share | 0.515 | 0.402 | 0.455 |
| guarding G/F/C |  | 16%/31%/52% | 19%/38%/43% |

### Nikola Jokić

| index | 2015-16 | 2018-19 | 2023-24 |
|---|---|---|---|
| team(s) | DEN | DEN | DEN |
| MIN | 1.73e+03 | 2.5e+03 | 2.74e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 0/0/0/5/95 | 0/0/0/0/100 | 0/0/0/0/100 |
| group | frontcourt | frontcourt | frontcourt |
| USG% | 0.194 | 0.271 | 0.288 |
| AST% | 0.176 | 0.361 | 0.391 |
| TS% | 0.582 | 0.589 | 0.65 |
| AST/USG | 0.907 | 1.33 | 1.36 |
| 3PA rate | 0.14 | 0.224 | 0.164 |
| 3PA/100 | 2.4 | 5.3 | 4.1 |
| corner3 share | 0.155 | 0.0222 | 0.0346 |
| RA FGA share | 0.497 | 0.386 | 0.338 |
| %FGM unassisted | 0.371 | 0.461 | 0.404 |
| %FGM unast. outside rim | 0.29 | 0.314 | 0.363 |
| touches/100 | 98.8 | 145 | 139 |
| sec/touch | 1.9 | 2.33 | 2.83 |
| pot. AST/100 | 9.95 | 17.4 | 20.4 |
| drives/100 | 1.32 | 5.82 | 7.45 |
| C&S 3PA/100 | 1.95 | 4.44 | 2.95 |
| top play types | post 20%, prrm 20%, cut 15% | post 25%, prrm 14%, spot 12% | post 26%, prrm 13%, cut 11% |
| rim contests/100 | 9.35 | 9.42 | 10.5 |
| opp FG% at rim | 0.543 | 0.622 | 0.647 |
| BLK/100 | 1.4 | 1.1 | 1.2 |
| STL/100 | 2.3 | 2.1 | 1.9 |
| opp FG% vs exp. (all) | -0.008 | -0.024 | 0.005 |
| deflections/100 |  | 3.79 | 4.25 |
| screen ast/100 |  | 5.74 | 6.16 |
| charges drawn/100 | 0.086 | 0.117 | 0.0714 |
| contested reb share | 0.482 | 0.449 | 0.455 |
| guarding G/F/C |  | 14%/29%/57% | 16%/42%/42% |

### Rudy Gobert

| index | 2015-16 | 2018-19 | 2023-24 |
|---|---|---|---|
| team(s) | UTA | UTA | MIN |
| MIN | 1.93e+03 | 2.58e+03 | 2.59e+03 |
| qualified | True | True | True |
| PG/SG/SF/PF/C % | 0/0/0/0/100 | 0/0/0/0/100 | 0/0/0/0/100 |
| group | frontcourt | frontcourt | frontcourt |
| USG% | 0.143 | 0.175 | 0.152 |
| AST% | 0.073 | 0.095 | 0.057 |
| TS% | 0.582 | 0.682 | 0.675 |
| AST/USG | 0.51 | 0.543 | 0.375 |
| 3PA rate | 0 | 0 | 0.00489 |
| 3PA/100 | 0 | 0 | 0.1 |
| corner3 share |  |  | 0 |
| RA FGA share | 0.876 | 0.879 | 0.834 |
| %FGM unassisted | 0.374 | 0.265 | 0.315 |
| %FGM unast. outside rim | 0.333 | 0.148 | 0.172 |
| touches/100 | 96.8 | 87.7 | 66.5 |
| sec/touch | 1.6 | 1.47 | 1.47 |
| pot. AST/100 | 6.19 | 4.73 | 2.95 |
| drives/100 | 0.978 | 0.993 | 1.14 |
| C&S 3PA/100 |  |  | 0.0572 |
| top play types | cut 29%, prrm 18%, trans 7% | cut 26%, prrm 25%, trans 8% | prrm 21%, post 10%, trans 7% |
| rim contests/100 | 8.58 | 11.4 | 10.6 |
| opp FG% at rim | 0.509 | 0.531 | 0.52 |
| BLK/100 | 3.7 | 3.4 | 3.1 |
| STL/100 | 1.2 | 1.2 | 1 |
| opp FG% vs exp. (all) | -0.035 | -0.037 | -0.06 |
| deflections/100 |  | 2.33 | 2.36 |
| screen ast/100 |  | 8.79 | 6.9 |
| charges drawn/100 | 0 | 0.129 | 0.0191 |
| contested reb share | 0.418 | 0.37 | 0.365 |
| guarding G/F/C |  | 14%/35%/51% | 17%/45%/39% |

## 6. Playoff results (from NBA.com playoff game logs; play-in excluded)

| season | champion | champ W-L | finalist | playoff teams | teams win% >= .610 | won 1+ series | champion top 7 by playoff minutes |
|---|---|---|---|---|---|---|---|
| 2013-14 | San Antonio Spurs | 62-20 | Miami Heat | 16 | 8 | 8 | Tim Duncan, Kawhi Leonard, Tony Parker, Boris Diaw, Manu Ginobili, Danny Green, Tiago Splitter |
| 2014-15 | Golden State Warriors | 67-15 | Cleveland Cavaliers | 16 | 8 | 8 | Stephen Curry, Draymond Green, Klay Thompson, Harrison Barnes, Andre Iguodala, Andrew Bogut, Shaun Livingston |
| 2015-16 | Cleveland Cavaliers | 57-25 | Golden State Warriors | 16 | 6 | 8 | LeBron James, Kyrie Irving, JR Smith, Tristan Thompson, Kevin Love, Richard Jefferson, Iman Shumpert |
| 2016-17 | Golden State Warriors | 67-15 | Cleveland Cavaliers | 16 | 8 | 8 | Stephen Curry, Klay Thompson, Draymond Green, Kevin Durant, Andre Iguodala, David West, Ian Clark |
| 2017-18 | Golden State Warriors | 58-24 | Cleveland Cavaliers | 16 | 5 | 8 | Draymond Green, Kevin Durant, Klay Thompson, Stephen Curry, Andre Iguodala, Kevon Looney, Shaun Livingston |
| 2018-19 | Toronto Raptors | 58-24 | Golden State Warriors | 16 | 7 | 8 | Kawhi Leonard, Kyle Lowry, Pascal Siakam, Marc Gasol, Danny Green, Fred VanVleet, Serge Ibaka |
| 2019-20 | Los Angeles Lakers | 52-19 | Miami Heat | 16 | 10 | 8 | Anthony Davis, LeBron James, Kentavious Caldwell-Pope, Danny Green, Alex Caruso, Kyle Kuzma, Rajon Rondo |
| 2020-21 | Milwaukee Bucks | 46-26 | Phoenix Suns | 16 | 7 | 8 | Khris Middleton, Jrue Holiday, Giannis Antetokounmpo, P.J. Tucker, Brook Lopez, Pat Connaughton, Bobby Portis Jr. |
| 2021-22 | Golden State Warriors | 53-29 | Boston Celtics | 16 | 8 | 8 | Klay Thompson, Andrew Wiggins, Stephen Curry, Draymond Green, Jordan Poole, Kevon Looney, Otto Porter Jr. |
| 2022-23 | Denver Nuggets | 53-29 | Miami Heat | 16 | 6 | 8 | Jamal Murray, Nikola Jokić, Aaron Gordon, Kentavious Caldwell-Pope, Michael Porter Jr., Bruce Brown, Jeff Green |
| 2023-24 | Boston Celtics | 64-18 | Dallas Mavericks | 16 | 5 | 8 | Jayson Tatum, Jrue Holiday, Jaylen Brown, Derrick White, Al Horford, Payton Pritchard, Sam Hauser |
| 2024-25 | Oklahoma City Thunder | 68-14 | Indiana Pacers | 16 | 5 | 8 | Shai Gilgeous-Alexander, Jalen Williams, Chet Holmgren, Luguentz Dort, Alex Caruso, Cason Wallace, Isaiah Hartenstein |
| 2025-26 | New York Knicks | 53-29 | San Antonio Spurs | 16 | 9 | 8 | Jalen Brunson, Josh Hart, Mikal Bridges, OG Anunoby, Karl-Anthony Towns, Miles McBride, Landry Shamet |

## 7. Automatic warnings

- Known/expected: `adv_TM_TOV_PCT` and `adv_E_TOV_PCT` are on a 0-100 scale (NBA.com convention); every other *_PCT column is a 0-1 fraction.
- Known/expected: eFG% / TS% above 1 occur only in tiny samples (e.g. 2-for-2 on 3s), so range checks below use qualified players only.
- Known/expected (not range-checked): `*_PCT_PLUSMINUS` are signed differences; `pt_reb_*_CHANCE_PCT_ADJ` (NBA.com adjusted rebound chance %) can slightly exceed 1; `pt_drv_DRIVE_PTS_PCT` is not a 0-1 share.

- `pt_cs_CATCH_SHOOT_EFG_PCT`: 3 values outside [0, 1] (e.g. 1.100, Dwight Howard 2019-20)
- `pt_pu_PULL_UP_EFG_PCT`: 4 values outside [0, 1] (e.g. 1.500, Dwight Powell 2020-21)
- `syn_prrm_EFG_PCT`: 2 values outside [0, 1] (e.g. 1.071, Stephen Curry 2017-18)
- `syn_offscr_EFG_PCT`: 2 values outside [0, 1] (e.g. 1.091, D.J. Augustin 2021-22)
- Synergy Spotup: 19% of qualified players unlisted in 2023-24 (neighbours 4% / 5%) - NBA.com player-level data looks incomplete that season [handled: unlisted left missing]
- Synergy Cut: 27% of qualified players unlisted in 2023-24 (neighbours 16% / 17%) - NBA.com player-level data looks incomplete that season [handled: unlisted left missing]
- Synergy Transition: 18% of qualified players unlisted in 2023-24 (neighbours 1% / 3%) - NBA.com player-level data looks incomplete that season [handled: unlisted left missing]
