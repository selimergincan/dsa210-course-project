# How to check the Matchday results

[Back to the project](README.md) · [Study design in Turkish](PROJE_PROTOKOLU.md) · [Rebuild](#rebuild)

The primary question allowed a change in either direction. Did average disagreement in the top ten change between the three hours before kickoff and the three hours starting at kickoff? Each time window is closed on the left and open on the right. The second window includes play and may extend beyond the final whistle. The [saved plan](outputs/protocol_pre_analysis.md) and [analysis code](outputs/run_analysis_pre_analysis.py) document the original choices. A small sample of games involving one team limits generalization.

## Why track one label per match?

Selim plays football and chose Fenerbahçe for this study. Given only *Sivas*, he could not tell which match it referred to. He marked *Fenerbahçe - Sivasspor* as match-specific. With city, time and list position hidden, the 11 distinct pilot labels yielded three match-specific judgments, one reference to another sporting branch and seven ambiguous cases. The dates in the response table come from matching the team names to the fixture calendar. We sampled 12 of 26 eligible names from a targeted pool and set aside one spelling variant seen in calibration. The three specific judgments map to two fixtures. Five judgments lack an explicit reason. This one-reader exercise illustrates ambiguity and cannot establish accuracy. The main dictionary stayed fixed. [Selection record](outputs/selim_pilot_blind_audit.metadata.json) · [Pilot responses](outputs/selim_pilot_responses.csv)

During the Gezi Park protests, Varol and colleagues recorded the national top ten and those of 12 Turkish cities every ten minutes. They compared cities by the frequency of their trending topics. The #Secim2023 team later compared national and city trends in the archive we use here. We follow a single match label across the two lists around kickoff. Checking the **same pair of lists** at two depths distinguishes a label below tenth place from one absent from the archived list. [Gezi study, Table 3 and Fig. 3](https://varollab.com/data/publications/files/2014-websci-gezi.pdf) · [#Secim2023 study, Fig. 6](https://doi.org/10.1038/s41598-024-58006-w) · [Comparison with 18 studies](PROJE_PROTOKOLU.md)

## How the counts are built

Each valid city–time pair falls into one of four cells depending on whether the label appears in both lists, only the city list, only the Turkey list, or neither. A pair with a missing snapshot is excluded. The first-10 and full-list results use the same paired observations. A Turkey snapshot can be paired with multiple cities, so pooled cell counts are descriptive and do not reproduce the equally weighted fixture average.

| First 10 entries, raw counts of city–time pairs | Before | After |
|---|---:|---:|
| Both lists contained the match label | 221 | 1,022 |
| City list only | 2 | 0 |
| Turkey list only | 48 | 100 |
| Neither list contained it | 1,176 | 334 |
| Valid pairs out of 1,512 possible in each phase | 1,447 | 1,456 |

The pre-analysis protocol also specified a descriptive rate among pairs where either first-10 list contained the label. Of 271 label-visible pairs before kickoff, 50 were mismatches (18.5%). After kickoff, 100 of 1,122 label-visible pairs were mismatches (8.9%). This pooled calculation counts raw city–time pairs, so some Turkey snapshots recur across cities. It complements the equal-weight main result but does not replace it.

**What changes below rank ten?** Before kickoff, scanning the full lists added 85 mismatches and resolved 34 others, taking the count from 50 to 101. After kickoff, all 100 top-ten mismatches had the label in Turkey's first ten only. **In 56 of those pairs the city list also carried the label further down.** Scanning the full lists resolved those 56 and added just 9, taking the count from 100 to 53. [Paired observations](outputs/paired_windows.csv) · [Counts by depth](outputs/visibility_by_depth_phase.csv)

<details>
<summary>What if both lists stop at the same rank?</summary>

The planned fixed cutoffs of 5, 10 and 20 all use the same 2,903 pairs here. The [top five](outputs/visibility_by_depth_phase.csv) gave +4.03 points. The top 20 gave a change of +2.83 points. We extended the check to 33, the deepest rank available on every list, after seeing the results. The change was +3.23 points.

In another post hoc check we let the cutoff vary by pair, stopping at the last rank available on both sides. Before kickoff this removed 55 mismatches where the label appeared only in the longer national list and introduced 13 others (101 − 55 + 13 = 59). After kickoff it introduced just one (53 + 1 = 54). The weighted change was −0.34 points. A label beyond the end of a shorter list cannot be observed there. [Audit code](analysis/audit_equal_depth.py) · [Counts and weighted rates](outputs/equal_depth_audit.csv)

</details>

<details>
<summary>Could the excluded observations change the direction?</summary>

Each phase had 1,512 planned city–time comparisons. Before kickoff, 19 had a missing snapshot and 46 exceeded the ten-minute pairing limit. After kickoff those counts were 18 and 38. We kept the observed outcomes and assigned each unavailable comparison both possible outcomes in turn. The most negative change puts all unavailable pre-kickoff pairs in the mismatch group and all unavailable post-kickoff pairs in the agreement group. Reversing these assignments gives the upper bound.

| List | Lowest possible change across all planned pairs | Highest possible change |
|---|---:|---:|
| First 10 | −0.99 percentage points | +7.01 percentage points |
| Full lists | −7.47 percentage points | +0.53 percentage points |

Either direction is possible for the complete schedule under these extreme assumptions. This post hoc calculation measures uncertainty about missing pairs. The 95% interval above measures variation across matches. [Reproducible bounds](outputs/missing_pair_bounds.csv)

</details>

## Fixtures, pilot and analysis

The project uses the course’s research-data option. The source is the lab-provided **#Secim2023** archive, Harvard Dataverse v8. Its 78 monthly files cover Turkey and 12 cities from January through June 2023. We joined it to official fixture records and dated match-label sources. Of the 28 fixtures listed, 26 were played. Five May matches were used to develop the method, leaving 21 for the main analysis. The dictionary uses a sourced match hashtag for 19 fixtures and a canonical home–away pairing for two. The hashtag-only estimate was +3.60 points across 19 fixtures. A label can miss other ways fans discussed a match. [Pinned archive](https://doi.org/10.7910/DVN/QJA1ZW) · [Fixtures](data/fixtures_2023_h1.csv) · [Label sources](data/match_labels.csv) · [Label sensitivity](outputs/label_type_sensitivity.csv)

Under the original spelling rule, three fixtures had no matches for the chosen label at any rank. These were Sevilla away, Fatih Karagümrük away and İstanbulspor at home. A spelling difference explains the İstanbulspor case. The [broadcast source](https://www.sporekrani.com/haberler/82436/bedava-canli-mac-izle-fenerbahce-istanbulspor-24-nisan-bein-link) used `#FBvİST`, while the archive contained `#FBvIST`.

As a post hoc check we treated dotted and dotless i as equivalent across **all 21 fixtures**. Only İstanbulspor changed. The top-ten estimate became +4.03 points, the full-list estimate −2.63, and the shorter-list estimate +0.30. The last estimate is close to zero under either spelling rule, and even its direction depends on that choice. We retained the original dictionary for the main analysis. [Spelling check, rows marked `fold_i`](outputs/equal_depth_audit.csv)

For each of the 12 half-hour intervals per match, we chose the national snapshot nearest the midpoint, then the city snapshot nearest that national observation within the same interval. If two records were equally close we used the earlier one. A pair needed a gap of at most ten minutes and at least ten entries on each list. A match needed at least eight cities with four of six intervals in both phases. All 12 cities qualified for all 21 matches. Reducing the maximum gap to five minutes changed the estimate to +3.58 points across 20 matches. At 15 minutes it was +3.23 points across 21. [Fixture-level results](outputs/fixture_phase_summary.csv) · [Timing sensitivity](outputs/tolerance_sensitivity.csv)

<details>
<summary>What changes if a match label must have a pre-kickoff source?</summary>


The frozen label rule required a dated source but did not require that the source itself predate kickoff. A post hoc audit found that the cited sources for `#FBvKON` and `#KYSvFB` document an official result post and an in-play goal post, respectively. A pre-match beIN post used the alternate `#FBvKNY` for Fenerbahçe–Konyaspor. For Kayserispor–Fenerbahçe, no exact pre-kickoff hashtag was verified in the targeted search, so the strict sensitivity uses the canonical fixture pair. The same exact `#GSvFB` and `#FBvİBFK` labels were independently verified in pre-match sources, so those labels stay the same. The original dictionary and primary estimate remain frozen.

Rechecking the selected raw snapshots with those stricter source choices gives a descriptive point estimate of **+3.33 percentage points** across 21 fixtures. Excluding the two fixtures under their original labels gives **+2.86 points** across 19 fixtures. These are post hoc sensitivity estimates. The pre-specified primary 95% match-clustered interval remains −0.77 to +8.06 points and includes zero. The result is not evidence of a reliable increase and is not causal. The source-level record and reproducible calculation are in [the timing audit](outputs/label_source_timing_audit.csv) and [the sensitivity table](outputs/source_timing_sensitivity.csv). Sources include the [post-match Fenerbahçe–Konyaspor result source](https://www.republika.rs/sport/fudbal/416729/nastavlja-se-raspadanje-konje-stanojevic-i-dalje-bez-gola-i-pobede-na-kormilu-orlova), [pre-match #FBvKNY beIN source](https://www.sporekrani.com/haberler/82311/bedava-canli-mac-izle-fenerbahce-konyaspor-25-subat-bein-link), [KYSvFB goal source](https://www.fcupdate.nl/voetbalnieuws/2023/03/absolute-wereldgoal-kadioglu-helpt-fenerbahce-aan-overwinning), [pre-match #GSvFB source](https://www.sporekrani.com/haberler/82509/bein-link-galatasaray-fenerbahce-4-haziran-canli-mac-izle), and [pre-match #FBvİBFK source](https://www.yenisafak.com/spor/kupada-final-gunu-4537569).

</details>

## How much does one match matter?

At depth 10, disagreement rose in 13 fixtures, fell in four and stayed the same in four. Only [six of the 21 matches](outputs/fixture_phase_summary.csv) showed both a top-ten rise and a full-list decline. A two-sided sign test on the 17 non-ties gave p = 0.049. It tests whether increases and decreases are equally likely. The interval above describes uncertainty in the mean change. [Statistical summary](outputs/overall_summary.csv) · [Omit one fixture at a time](outputs/leave_one_fixture_out.csv)

Omitting each match in turn gave a first-10 change between +1.83 and +4.53 percentage points. The largest individual rise occurred on 19 January. Fenerbahçe Beko also began a EuroLeague game against Monaco 15 minutes after the football kickoff that evening. A screen of the official men's EuroLeague schedule found two other tipoffs inside our football windows, on 16 March and 6 April. All three fixtures remain in the estimate. The screen covers EuroLeague start times only. Concurrent events and other match-related topics can compete for space on each list. [Fixture-by-fixture screen](outputs/euroleague_calendar_screen.csv) · [EuroLeague schedule](https://api-live.euroleague.net/v2/competitions/E/seasons/E2022/games)

## What changes when list depth changes?

The median of the 21 within-match changes was +2.08 points for the top ten and 0.00 for full lists. At full depth, nine matches declined, eight tied and four increased. Subtracting the full-list change from the top-ten change within each game gave 12 positive, five zero and four negative contrasts. A positive contrast can occur even if both rates rise. Only six fixtures had a strictly positive top-ten change and a strictly negative full-list change. These descriptive checks supplement the original mean.

Within each match we subtracted the full-list change from the top-ten change. The mean paired difference was **+6.66 percentage points** (95% interval +0.58 to +13.66). Omitting any one match gave +4.49 to +7.83. For the full-list change minus the shorter-list change the difference was **−2.92** (−6.10 to −0.34). Each difference uses the same cities and half hours on both sides. Comparing the two separate intervals would ignore that pairing.

The design specified the comparison of the top ten and full lists. We added these paired intervals, the variable cutoff and the city exclusions after seeing the results. We resampled 21 whole matches with replacement 10,000 times using seed 20261130 and the same match order for each measure. Intervals are pointwise bootstrap percentiles, with no adjustment for multiple comparisons. These exploratory contrasts describe sensitivity to measurement. They cannot establish a general increase in disagreement. [Every match](outputs/depth_by_fixture.csv) · [All intervals](outputs/depth_contrasts.csv) · [Calculation](analysis/audit_depth_contrasts.py)

## How much does one city matter?

For each of the 12 omissions we retained the same 21 fixtures and averaged the other 11 cities within each fixture. The result without İstanbul was +0.32 points. All other exclusions gave +3.41 to +4.08. The main analysis retains every city. In İstanbul alone, the equally weighted mean moved from 6.35% to 43.57%. Its pooled counts were 8/121 and 53/121. Different numbers of valid half hours per match account for the small difference between the pooled and weighted rates.

There were 125 distinct national snapshots in each phase. The 50 pre-kickoff mismatches shared 13 of them. The 100 after kickoff shared 54. The median absolute time gap was 140 seconds in both phases, across all valid comparisons. After kickoff, the city record preceded the national one in 739 of 1,456 pairs and 73 of 100 mismatches.

Collection order also varied by city. İstanbul came first in 108/121 post-kickoff pairs, including 45/53 mismatches. İzmir came first in 103/122 pairs and recorded four mismatches in total. This timing limits any attempt to infer geographic diffusion or fan behavior. [City and timing checks](outputs/city_influence.csv) · [Code](analysis/audit_cities.py)

## Timing check

The original comparison pairs the city with one national snapshot. As an exploratory diagnostic, we went back to the national archives. For **every valid city record** we took the nearest national observations strictly before and after it. Each had to be in the original half hour, within ten minutes of the city observation and at least ten entries long. One of these can be the original national observation. The two records therefore provide context rather than independent replication.

| Top-ten mismatches | Both national observations agree with the original national status | At least one differs | No usable pair | Total |
|---|---:|---:|---:|---:|
| Before kickoff | 33 | 0 | 17 | 50 |
| From kickoff | 66 | 16 | 18 | 100 |
| From kickoff, İstanbul subset | 38 | 4 | 11 | 53 |

The national label was in the top ten in every original post-kickoff mismatch. Seeing it on both sides of the local timestamp is consistent with a persistent difference at the sampled times. The label could have briefly left the top ten in between. Different observations cannot identify the cause of a mismatch. The check keeps the local record fixed and does not measure local transitions. We retained every original pair for the main estimate, including those without two neighbors.

The [per-pair export](outputs/timing_brackets.csv) joins to [paired windows](outputs/paired_windows.csv) by fixture, city, phase and bin. Empty offsets indicate unavailable comparisons. The [script](analysis/audit_timing.py) also builds the explorer's timing display. Its status always refers to the original top ten.

## Moving the rank cutoff

We added a [cutoff profile](outputs/cutoff_profile.csv) after examining the full-list and city results. At each rank from 1 through 33, both lists stop at that rank. All 2,903 pairs remain eligible. For each city we average the 21 within-match changes, then average the included cities. This gives the same weights as averaging cities first because all cities qualified in every match. The browser computes these curves from ranks and checks them against the Python export in the test suite.

Across all cities, changes ranged from +1.83 points at rank 15 to +7.08 at rank 1. Excluding İstanbul, rank 9 gave −0.60 and rank 10 gave +0.32. No other single omission yielded a negative estimate at any shared fixed cutoff. These nested comparisons share observations and have no simultaneous confidence band. The estimates say nothing about a common cutoff above 33, where keeping every pair becomes impossible.

## Rebuild

**Offline verification.** The [short commands](README.md#reproduce) use only Python’s standard library and the committed [paired records](outputs/paired_windows.csv), [city summaries](outputs/visibility_by_city_fixture_phase.csv), [rank export](docs/data.js) and reference tables. They reconstruct all city exclusions, the 33-cutoff profile, five depth estimates and two matched contrasts. They cannot verify the selection of observations from raw archives.

**Full verification.** From the repository root, use Python 3.13 (the audit ran with 3.13.16). The scripts below use the standard library. Downloaded archives stay in the ignored data/raw directory. The downloader checks each file against its [catalogue](data/dataverse_manifest.csv) size and MD5. If Harvard returns a maintenance page, check [Dataverse status](https://support.dataverse.harvard.edu/status) before retrying. Verified files are reused.

```bash
python analysis/download_data.py
python analysis/verify_data.py
python -m unittest discover -s analysis
python analysis/preflight_coverage.py
python analysis/run_analysis.py
python analysis/summarize_visibility.py
python analysis/audit_equal_depth.py
python analysis/build_explorer_data.py
python analysis/audit_depth_contrasts.py
python analysis/audit_cities.py
python analysis/audit_timing.py
python analysis/audit_primary.py
python analysis/prepare_pilot_blind_audit.py
```

To refresh the contextual basketball calendar, run `python analysis/check_euroleague_calendar.py` with an internet connection. The supplementary, post hoc label-source timing audit uses Node.js's standard library and can be reproduced after the Python analysis with `node analysis/audit_label_source_timing.cjs`.

The [explorer export](analysis/build_explorer_data.py) reads ranks from the paired archive timestamps and checks the outcomes and weighted rates against the analysis CSVs. The optional [browser checks](analysis/check_explorer.cjs) use Node.js, Playwright and Chrome. Run `node analysis/check_explorer.cjs` to exercise the offline interface or append `--preview` to regenerate the three GitHub figures. Set `BROWSER_CHANNEL=msedge` to use Edge instead. [Artwork and font credits](docs/assets/credits.md)

The independent audit reconstructs the primary estimate directly from the raw snapshots. For the earliest fixture, Antalyaspor–Fenerbahçe on 3 January, disagreement occurred in 2 of 72 valid city–time pairs before kickoff and 11 of 72 afterwards. Each city contributed six pairs in each phase for this match. [Raw-record audit](outputs/primary_audit.json) · [Pre-analysis file fingerprints](outputs/pre_analysis_versions.json) · [Separate May pilot](pilot/README.md)

The browser suite checks all 12,096 city–interval classifications (21 matches × 12 cities × 12 slots × 4 display settings). It compares the 12-city rates at each setting and all city exclusions with the Python tables. It also exercises keyboard navigation, both languages, 20 viewport widths and offline assets. The [uncertainty plot](docs/intervals.js) uses the original spelling throughout. Its three estimates and six endpoints come from the same analysis as the [interval table](outputs/depth_contrasts.csv). The site reads only the exported observations and local assets. The images in the README capture its original spelling setting.

**Reproduction record, 24 December 2026.** In a clean copy we verified the four saved file fingerprints, validated the 78 local archives and ran 39 Python tests. We removed the derived tables, plot and site data from the copy and regenerated 26 files, including the source-timing audit. All matched after normalizing line endings. The count excludes the separate online EuroLeague screen, manual responses, frozen records and screenshot previews. Retrieving a fresh archive from Harvard was unavailable during this run.
