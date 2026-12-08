# Fenerbahçe on Twitter: what changes when you look beyond the top ten?

Selim Ergincan · DSA 210 · Sabancı University

About 40 minutes into Antalyaspor–Fenerbahçe on 3 January 2023, `#ANTvFB` ranked second on Turkey’s Twitter trend list and twelfth on Istanbul’s. The two snapshots were taken three minutes apart. A reader scanning the first ten entries would see the match only on the national list. A reader scanning all 50 would see it on both.

We compared the national list with 12 city lists around 21 Fenerbahçe matches. **After kickoff, the match label appeared on just one of the two lists more often in the first ten entries and less often in the full lists.** A mismatch means that exactly one list contains the selected label. The two comparisons use the same archived observations.

| List examined | Three hours before kickoff | Kickoff to three hours later | Change, percentage points |
|---|---:|---:|---:|
| First 10 entries (primary) | 3.37% | 6.77% | +3.39 |
| Full returned lists (sensitivity) | 6.87% | 3.60% | −3.27 |

The first-10 estimate is uncertain. Its 95% interval spans **−0.77 to +8.06 percentage points**, so the data are compatible with a small decrease as well as an increase. Each percentage averages the half-hour comparisons within each city, then gives cities equal weight within a match and gives all 21 matches equal weight. Changes use unrounded values.

![Two panels connect the before- and after-kickoff disagreement rates for each match on a 0–40 percent vertical scale. The mean rises for the first ten entries and falls for the full lists.](outputs/phase_disagreement.svg)

## Why track one label per match?

Selim plays football and chose Fenerbahçe for this study. Given only *Sivas*, he could not tell which match it referred to. He marked *Fenerbahçe - Sivasspor* as match-specific. With city, time and list position hidden, the 11 distinct pilot labels yielded three match-specific judgments, one reference to another sporting branch and seven ambiguous cases. The dates in the response table come from matching the team names to the fixture calendar. The pilot illustrates why the main analysis tracks one documented phrase per match. [Pilot responses](outputs/selim_pilot_responses.csv)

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

**Why does the direction reverse?** Before kickoff, 85 pairs had the label below tenth place on one list and absent from the other. Scanning the full lists therefore added 85 mismatches and resolved 34 others, taking the raw count from 50 to 101. After kickoff, all 100 first-10 mismatches had the label in Turkey's first ten only. In 56 of those pairs the city list also carried the label further down. Scanning the full lists resolved those 56 and added just 9, taking the count from 100 to 53. [Paired observations](outputs/paired_windows.csv) · [Counts by depth](outputs/visibility_by_depth_phase.csv)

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

The source is the lab-provided **#Secim2023** archive, Harvard Dataverse v8. Its 78 monthly files cover Turkey and 12 cities from January through June 2023. We joined it to official fixture records and dated match-label sources. Of the 28 fixtures listed, 26 were played. Five May matches were used to develop the method, leaving 21 for the main analysis. The dictionary uses a sourced match hashtag for 19 fixtures and a canonical home–away pairing for two. The hashtag-only estimate was +3.60 points across 19 fixtures. A label can miss other ways fans discussed a match. [Pinned archive](https://doi.org/10.7910/DVN/QJA1ZW) · [Fixtures](data/fixtures_2023_h1.csv) · [Label sources](data/match_labels.csv) · [Label sensitivity](outputs/label_type_sensitivity.csv)

For three fixtures, the chosen label appeared on neither list in any valid pair, even at full depth. These were Sevilla away, Fatih Karagümrük away and İstanbulspor at home. Fans could have discussed any of these matches using different words. The archive measures the visibility of the selected phrase. [Paired observations](outputs/paired_windows.csv)

For each of the 12 half-hour intervals per match, we chose the national snapshot nearest the midpoint, then the city snapshot nearest that national observation within the same interval. A pair needed a gap of at most ten minutes and at least ten entries on each list. An eligible city needed four of six intervals in each phase. All 12 cities qualified for all 21 matches. Because cities can share a national snapshot, we resampled whole matches to estimate uncertainty. [Fixture-level results](outputs/fixture_phase_summary.csv) · [Timing sensitivity](outputs/tolerance_sensitivity.csv)

<details>
<summary>What changes if a match label must have a pre-kickoff source?</summary>


The frozen label rule required a dated source but did not require that the source itself predate kickoff. A post hoc audit found that the cited sources for `#FBvKON` and `#KYSvFB` document an official result post and an in-play goal post, respectively. A pre-match beIN post used the alternate `#FBvKNY` for Fenerbahçe–Konyaspor; for Kayserispor–Fenerbahçe, no exact pre-kickoff hashtag was verified in the targeted search, so the strict sensitivity uses the canonical fixture pair. The same exact `#GSvFB` and `#FBvİBFK` labels were independently verified in pre-match sources, so those labels stay the same. The original dictionary and primary estimate remain frozen.

Rechecking the selected raw snapshots with those stricter source choices gives a descriptive point estimate of **+3.33 percentage points** across 21 fixtures. Excluding the two fixtures under their original labels gives **+2.86 points** across 19 fixtures. These are post hoc sensitivity estimates; the pre-specified primary 95% match-clustered interval remains −0.77 to +8.06 points and includes zero. The result is not evidence of a reliable increase and is not causal. The source-level record and reproducible calculation are in [the timing audit](outputs/label_source_timing_audit.csv) and [the sensitivity table](outputs/source_timing_sensitivity.csv). Evidence: [post-match Fenerbahçe–Konyaspor result source](https://www.republika.rs/sport/fudbal/416729/nastavlja-se-raspadanje-konje-stanojevic-i-dalje-bez-gola-i-pobede-na-kormilu-orlova), [pre-match #FBvKNY beIN source](https://www.sporekrani.com/haberler/82311/bedava-canli-mac-izle-fenerbahce-konyaspor-25-subat-bein-link), [KYSvFB goal source](https://www.fcupdate.nl/voetbalnieuws/2023/03/absolute-wereldgoal-kadioglu-helpt-fenerbahce-aan-overwinning), [pre-match #GSvFB source](https://www.sporekrani.com/haberler/82509/bein-link-galatasaray-fenerbahce-4-haziran-canli-mac-izle), and [pre-match #FBvİBFK source](https://www.yenisafak.com/spor/kupada-final-gunu-4537569).

</details>

## How much does one match matter?

At depth 10, disagreement rose in 13 fixtures, fell in four and stayed the same in four. A two-sided sign test on the 17 non-ties gave p = 0.049. It tests whether increases and decreases are equally likely. The interval above describes uncertainty in the mean change. [Statistical summary](outputs/overall_summary.csv) · [Omit one fixture at a time](outputs/leave_one_fixture_out.csv)

Omitting each match in turn gave a first-10 change between +1.83 and +4.53 percentage points. The largest individual rise occurred on 19 January. Fenerbahçe Beko also began a EuroLeague game against Monaco 15 minutes after the football kickoff that evening. A screen of the official men's EuroLeague schedule found two other tipoffs inside our football windows, on 16 March and 6 April. All three fixtures remain in the estimate. The screen covers EuroLeague start times only. Concurrent events and other match-related topics can compete for space on each list. [Fixture-by-fixture screen](outputs/euroleague_calendar_screen.csv) · [EuroLeague schedule](https://api-live.euroleague.net/v2/competitions/E/seasons/E2022/games)

## Reproduce the results

From the repository root, use Python 3.13 (the audit ran with 3.13.16). The scripts below use the standard library. Downloaded archives stay in the ignored data/raw directory. The downloader checks each file against its catalogue size and MD5.

```bash
python analysis/download_data.py
python analysis/verify_data.py
python -m unittest discover -s analysis
python analysis/preflight_coverage.py
python analysis/run_analysis.py
python analysis/summarize_visibility.py
python analysis/audit_primary.py
python analysis/prepare_pilot_blind_audit.py
```

To refresh the contextual basketball calendar, run `python analysis/check_euroleague_calendar.py` with an internet connection. The supplementary, post hoc label-source timing audit uses Node.js's standard library and can be reproduced after the Python analysis with `node analysis/audit_label_source_timing.cjs`.

The independent audit reconstructs the primary estimate directly from the raw snapshots. For the earliest fixture, Antalyaspor–Fenerbahçe on 3 January, disagreement occurred in 2 of 72 valid city–time pairs before kickoff and 11 of 72 afterwards. Each city contributed six pairs in each phase for this match. [Raw-record audit](outputs/primary_audit.json) · [Pre-analysis file fingerprints](outputs/pre_analysis_versions.json) · [Separate May pilot](pilot/README.md)

## Research record

On 8 December 2026 we checked all 78 local source archives against their catalogue checksums and ran 28 tests. The raw-record audit recovered the primary change of 19/560 (3.39 percentage points). Using a copy exported from Git, we reproduced the contents of 18 earlier analysis outputs after normalizing line endings and verified the four saved SHA-256 fingerprints. We also checked both new missing-pair bounds directly against the paired observations.

The [frozen pre-analysis protocol](outputs/protocol_pre_analysis.md) preserves decisions recorded before the main results were calculated. The [current Turkish protocol](PROJE_PROTOKOLU.md) records what changed after that point, including this post hoc source-timing audit. AI assisted with literature searches, code, analysis checks and writing. Selim selected the football case and supplied the pilot judgments. [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)
