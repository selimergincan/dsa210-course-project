# Fenerbahçe on Twitter: what changes when you look beyond the top ten?

Selim Ergincan · DSA 210 · Sabancı University

**Fourth in Türkiye, eleventh in İstanbul.** About 40 minutes into Fenerbahçe–Ankaragücü on 15 April 2023, `#FBvANK` appeared on both Twitter trend lists. A reader scanning just the top ten would see the match only on the national list.

![Fenerbahçe–Ankaragücü on 15 April. Blue circles show national rank and gold squares show İstanbul rank. In the highlighted half hour the label ranked 4th nationally and 11th locally.](outputs/matchday.png)

The shaded band covers the top ten. Each point represents a half-hour interval. In this match alone, İstanbul and the national list disagreed in two of six intervals before kickoff and four of six afterwards. They agreed in all twelve when we included the full lists.

### Does the pattern hold across all 21 matches?

We compared Turkey’s national list with 12 city lists around 21 Fenerbahçe matches. A **mismatch** means that only one list contains the selected match label. After kickoff, mismatches became more common in the top ten and less common in the full lists. **Most of the apparent drop disappears when we compare the same number of entries on both sides.**

| List examined | Three hours before kickoff | Kickoff to three hours later | Change, percentage points |
|---|---:|---:|---:|
| First 10 entries (primary) | 3.37% | 6.77% | +3.39 |
| Full returned lists (sensitivity) | 6.87% | 3.60% | −3.27 |
| Stop at the shorter list in each pair (post hoc) | 4.01% | 3.66% | −0.34 |

Why does length matter? Before the Gaziantep match on 15 January, `#GFKvFB` ranked 50th in Turkey. Adana’s list ended at 49. That pair counted as a mismatch on the full lists. At 49 entries each, neither list contained the label. In **1,962 of 2,903** pairs the lists differed in length. [Depth and spelling checks](outputs/equal_depth_audit.csv)

The top-ten estimate is uncertain. Its 95% interval spans **−0.77 to +8.06 percentage points**, so the data are compatible with a small decrease as well as an increase. All three rows use the same half-hour comparisons, giving equal weight to cities within each match and to all 21 matches. Changes use unrounded values. The chart shows the two comparisons planned before analysis.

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

**What changes below rank ten?** Before kickoff, scanning the full lists added 85 mismatches and resolved 34 others, taking the count from 50 to 101. After kickoff, all 100 top-ten mismatches had the label in Turkey's first ten only. **In 56 of those pairs the city list also carried the label further down.** Scanning the full lists resolved those 56 and added just 9, taking the count from 100 to 53. [Paired observations](outputs/paired_windows.csv) · [Counts by depth](outputs/visibility_by_depth_phase.csv)

<details>
<summary>What if both lists stop at the same rank?</summary>

We checked two ways of matching the lengths after seeing the original results. With a single cutoff across all observations, the top 20 gave a change of +2.83 points. At 33, the deepest rank available on every list, the change was +3.23 points.

We then let the cutoff vary by pair, stopping at the last rank available on both sides. Before kickoff this removed 55 mismatches where the label appeared only in the longer national list and introduced 13 others (101 − 55 + 13 = 59). After kickoff it introduced just one (53 + 1 = 54). The weighted change was −0.34 points. A label beyond the end of a shorter list cannot be observed there. [Audit code](analysis/audit_equal_depth.py) · [Counts and weighted rates](outputs/equal_depth_audit.csv)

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

The source is the lab-provided **#Secim2023** archive, Harvard Dataverse v8. Its 78 monthly files cover Turkey and 12 cities from January through June 2023. We joined it to official fixture records and dated match-label sources. Of the 28 fixtures listed, 26 were played. Five May matches were used to develop the method, leaving 21 for the main analysis. The dictionary uses a sourced match hashtag for 19 fixtures and a canonical home–away pairing for two. The hashtag-only estimate was +3.60 points across 19 fixtures. A label can miss other ways fans discussed a match. [Pinned archive](https://doi.org/10.7910/DVN/QJA1ZW) · [Fixtures](data/fixtures_2023_h1.csv) · [Label sources](data/match_labels.csv) · [Label sensitivity](outputs/label_type_sensitivity.csv)

Under the original spelling rule, three fixtures had no matches for the chosen label at any rank. These were Sevilla away, Fatih Karagümrük away and İstanbulspor at home. A spelling difference explains the İstanbulspor case. The [broadcast source](https://www.sporekrani.com/haberler/82436/bedava-canli-mac-izle-fenerbahce-istanbulspor-24-nisan-bein-link) used `#FBvİST`, while the archive contained `#FBvIST`.

As a post hoc check we treated dotted and dotless i as equivalent across **all 21 fixtures**. Only İstanbulspor changed. The top-ten estimate became +4.03 points, the full-list estimate −2.63, and the shorter-list estimate +0.30. The last estimate is close to zero under either spelling rule, and even its direction depends on that choice. We retained the original dictionary for the main analysis. [Spelling check, rows marked `fold_i`](outputs/equal_depth_audit.csv)

For each of the 12 half-hour intervals per match, we chose the national snapshot nearest the midpoint, then the city snapshot nearest that national observation within the same interval. A pair needed a gap of at most ten minutes and at least ten entries on each list. An eligible city needed four of six intervals in each phase. All 12 cities qualified for all 21 matches. Because cities can share a national snapshot, we resampled whole matches to estimate uncertainty. [Fixture-level results](outputs/fixture_phase_summary.csv) · [Timing sensitivity](outputs/tolerance_sensitivity.csv)

<details>
<summary>What changes if a match label must have a pre-kickoff source?</summary>


The frozen label rule required a dated source but did not require that the source itself predate kickoff. A post hoc audit found that the cited sources for `#FBvKON` and `#KYSvFB` document an official result post and an in-play goal post, respectively. A pre-match beIN post used the alternate `#FBvKNY` for Fenerbahçe–Konyaspor; for Kayserispor–Fenerbahçe, no exact pre-kickoff hashtag was verified in the targeted search, so the strict sensitivity uses the canonical fixture pair. The same exact `#GSvFB` and `#FBvİBFK` labels were independently verified in pre-match sources, so those labels stay the same. The original dictionary and primary estimate remain frozen.

Rechecking the selected raw snapshots with those stricter source choices gives a descriptive point estimate of **+3.33 percentage points** across 21 fixtures. Excluding the two fixtures under their original labels gives **+2.86 points** across 19 fixtures. These are post hoc sensitivity estimates; the pre-specified primary 95% match-clustered interval remains −0.77 to +8.06 points and includes zero. The result is not evidence of a reliable increase and is not causal. The source-level record and reproducible calculation are in [the timing audit](outputs/label_source_timing_audit.csv) and [the sensitivity table](outputs/source_timing_sensitivity.csv). Evidence: [post-match Fenerbahçe–Konyaspor result source](https://www.republika.rs/sport/fudbal/416729/nastavlja-se-raspadanje-konje-stanojevic-i-dalje-bez-gola-i-pobede-na-kormilu-orlova), [pre-match #FBvKNY beIN source](https://www.sporekrani.com/haberler/82311/bedava-canli-mac-izle-fenerbahce-konyaspor-25-subat-bein-link), [KYSvFB goal source](https://www.fcupdate.nl/voetbalnieuws/2023/03/absolute-wereldgoal-kadioglu-helpt-fenerbahce-aan-overwinning), [pre-match #GSvFB source](https://www.sporekrani.com/haberler/82509/bein-link-galatasaray-fenerbahce-4-haziran-canli-mac-izle), and [pre-match #FBvİBFK source](https://www.yenisafak.com/spor/kupada-final-gunu-4537569).

</details>

## How much does one match matter?

At depth 10, disagreement rose in 13 fixtures, fell in four and stayed the same in four. Only [six of the 21 matches](outputs/fixture_phase_summary.csv) showed both a top-ten rise and a full-list decline. A two-sided sign test on the 17 non-ties gave p = 0.049. It tests whether increases and decreases are equally likely. The interval above describes uncertainty in the mean change. [Statistical summary](outputs/overall_summary.csv) · [Omit one fixture at a time](outputs/leave_one_fixture_out.csv)

Omitting each match in turn gave a first-10 change between +1.83 and +4.53 percentage points. The largest individual rise occurred on 19 January. Fenerbahçe Beko also began a EuroLeague game against Monaco 15 minutes after the football kickoff that evening. A screen of the official men's EuroLeague schedule found two other tipoffs inside our football windows, on 16 March and 6 April. All three fixtures remain in the estimate. The screen covers EuroLeague start times only. Concurrent events and other match-related topics can compete for space on each list. [Fixture-by-fixture screen](outputs/euroleague_calendar_screen.csv) · [EuroLeague schedule](https://api-live.euroleague.net/v2/competitions/E/seasons/E2022/games)

## Explore the matches in English or Turkish

The opening figure comes from **Matchday**, our bilingual explorer. The study and figures are readable here on GitHub. To run the interactive version offline, open `docs/index.html` in a browser from a local copy of the repository. The [site files](docs/) include the ranks, artwork, fonts and scripts. No build or sign-in is required to use the local copy.

1. On **15 April**, switch from **Top 10** to **Top 20** to bring İstanbul’s 11th-place label into view. Select a point to see both timestamps.
2. Try **#GFKvFB**. Switching from **Full lists** to **Equal length** removes a mismatch because the national label was 50th and Adana returned only 49 entries.
3. Open **Compare all 12 cities** to select a city and half hour. Hatched intervals were excluded. Open points beneath rank 50 indicate an observed list without the label.
4. In **Findings**, switch the spelling rule to see how the İstanbulspor case affects the three estimates. This check applies only to the aggregate bars. The explorer always uses the original dictionary.

## Reproduce the results

From the repository root, use Python 3.13 (the audit ran with 3.13.16). The scripts below use the standard library. Downloaded archives stay in the ignored data/raw directory. The downloader checks each file against its catalogue size and MD5.

```bash
python analysis/download_data.py
python analysis/verify_data.py
python -m unittest discover -s analysis
python analysis/preflight_coverage.py
python analysis/run_analysis.py
python analysis/summarize_visibility.py
python analysis/audit_equal_depth.py
python analysis/build_explorer_data.py
python analysis/audit_primary.py
python analysis/prepare_pilot_blind_audit.py
```

To refresh the contextual basketball calendar, run `python analysis/check_euroleague_calendar.py` with an internet connection. The supplementary, post hoc label-source timing audit uses Node.js's standard library and can be reproduced after the Python analysis with `node analysis/audit_label_source_timing.cjs`.

The [explorer export](analysis/build_explorer_data.py) reads ranks from the paired archive timestamps and checks the outcomes and weighted rates against the analysis CSVs. The optional [browser checks](analysis/check_explorer.cjs) use Node.js, Playwright and Chrome. Run `node analysis/check_explorer.cjs` to exercise the offline interface or append `--preview` to regenerate the GitHub figure. Set `BROWSER_CHANNEL=msedge` to use Edge instead. [Artwork and font credits](docs/assets/credits.md)

The independent audit reconstructs the primary estimate directly from the raw snapshots. For the earliest fixture, Antalyaspor–Fenerbahçe on 3 January, disagreement occurred in 2 of 72 valid city–time pairs before kickoff and 11 of 72 afterwards. Each city contributed six pairs in each phase for this match. [Raw-record audit](outputs/primary_audit.json) · [Pre-analysis file fingerprints](outputs/pre_analysis_versions.json) · [Separate May pilot](pilot/README.md)

## Research record

On 23–24 December 2026 we verified 78 local archives against the catalogue and checked all four saved pre-analysis fingerprints. In a clean copy, all 29 tests passed and we reproduced 21 outputs, including the depth and spelling checks, after normalizing line endings. The raw-record audit recovered a primary change of 19/560 (3.39 percentage points). We separately verified the EuroLeague table against the live schedule.

On 24 December we added the bilingual explorer. The expanded Python suite passed 31 tests. In both Chrome and Edge we checked 12,096 displayed city–interval classifications (21 matches × 12 cities × 12 intervals × 4 depth settings), including excluded intervals. The browser checks also cover keyboard controls, both languages and nine screen widths.

The [frozen pre-analysis protocol](outputs/protocol_pre_analysis.md) preserves decisions recorded before the main results were calculated. The [current Turkish protocol](PROJE_PROTOKOLU.md) records subsequent checks. AI assisted with literature searches, code, analysis checks, writing, the web interface and cover illustration. Selim selected the football case and supplied the pilot judgments. [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)
