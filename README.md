# Did Fenerbahçe match labels appear differently across Turkey and city trend lists around kickoff?

Selim Ergincan · DSA 210 · Sabancı University

On 3 January 2023, #ANTvFB appeared second in the Turkey snapshot at 20:42:53 and twelfth in the Istanbul snapshot at 20:39:47 (local time). Each archive returned 50 entries. Counting the first 10 gives a mismatch. Counting all 50 gives agreement. A pair also counts as agreement when the label appears in neither list. We apply the same rule to paired snapshots before and after kickoff.

Across 21 competitive fixtures, the share of pairs with the label in exactly one **first-10 list** rose after kickoff. Looking at **every archived entry** reversed the direction. Both comparisons use the same observations.

| List examined | Three hours before kickoff | Kickoff to three hours later | Change, percentage points |
|---|---:|---:|---:|
| First 10 entries (primary) | 3.37% | 6.77% | +3.39 |
| Full returned lists (sensitivity) | 6.87% | 3.60% | −3.27 |

The first-10 estimate is uncertain. Its 95% interval spans **−0.77 to +8.06 percentage points**, so the data are compatible with a small decrease as well as an increase. Each percentage averages the half-hour comparisons within each city, then gives cities equal weight within a match and gives all 21 matches equal weight. Changes use unrounded values.

![Two panels connect the before- and after-kickoff disagreement rates for each match on a 0–40 percent vertical scale. The mean rises for the first ten entries and falls for the full lists.](outputs/phase_disagreement.svg)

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

## Why this question?

Selim plays football and chose Fenerbahçe for this study. In the May pilot he could identify a match from *Fenerbahçe - Sivasspor*. Given just *Sivas*, he marked it ambiguous. With the city, time and list position hidden, he identified a specific match in three of 11 labels, another sporting branch in one, and marked seven ambiguous. A spelling variant of a previously discussed example was excluded. This was one reader's judgment. It illustrates why the main analysis tracks one documented label per fixture. [Pilot responses](outputs/selim_pilot_responses.csv)

The team behind **#Secim2023** already measured how closely each city's overall trends resembled Turkey's. We follow one match label through the three hours on either side of kickoff. Comparing the same snapshots at two depths shows when the city and national lists carry the same label at different positions. [Original dataset paper, Fig. 6](https://pmc.ncbi.nlm.nih.gov/articles/PMC11021468/) · [Targeted review of 17 studies](PROJE_PROTOKOLU.md)

<details>
<summary>How this question compares with earlier studies</summary>

| Study | What it examines | How this project differs |
|---|---|---|
| [Najafi et al. (2024), #Secim2023](https://doi.org/10.1038/s41598-024-58006-w) | The same archive: temporal trends, top-10 topics, and similarity between city and Turkey lists. | We isolate one source-backed label per scheduled match and compare paired city–Turkey windows before and after kickoff. |
| [Ferrara et al. (2013), *Traveling Trends*](https://doi.org/10.1145/2512938.2512956) and [Van Horn et al. (2016), *Attention Ecology*](https://dhq-static.digitalhumanities.org/pdf/000271.pdf) | Top-10 trends in 63 US locations and nationally, plus five-minute top-10 lists from nine US cities and the national list. | We examine fixture-linked labels in paired pre/post-match windows and compare first-10 with full returned lists. |
| [Annamoradnejad & Habibi (2019), *A Comprehensive Analysis of Twitter Trending Topics*](https://doi.org/10.1109/ICWR.2019.8765252) | Worldwide Trends API data analyzed at first-rank, top-10, and top-50 depth, including rank dynamics over time. | It studies general trend dynamics, not a scheduled match label across paired city and Turkey lists before and after kickoff. |
| [Hu & Kejriwal (2022), *Measuring Spatio-Textual Affinities in Twitter between Two Urban Metropolises*](https://doi.org/10.1007/s42001-021-00129-5) | Geographic and textual similarity among geotagged tweets from New York and Los Angeles. | It compares tweet content across cities rather than platform-ranked trend lists tied to match windows. |
| [Naaman et al. (2011), *Hip and Trendy*](https://doi.org/10.1002/asi.21489) | New York local trends and associated tweets, including event and non-event topics. | It does not compare the same match label across paired city and national trend lists. |
| [Wijnants et al. (2014), *TweetPos*](https://doi.org/10.5220/0004943502570266) | The hourly geographic distribution of hashtagged tweets around two Belgian national-team matches. | It measures geolocated tweets, not ranked platform trend lists or list-depth sensitivity. |
| [Bruns & Moon (2019), *One Day in the Life of a National Twittersphere*](https://doi.org/10.2478/nor-2019-0011) | A 24-hour Australian Twitter interaction network; it discusses match hashtags as a way temporary sports publics form. | It studies account interactions and event hashtags, not ranked city–national trend lists or the same label across paired match windows. |
| [Abdelhaq et al. (2013), *EvenTweet*](https://doi.org/10.14778/2536274.2536307) | Real-time detection of Euro 2012 match locations and start times from geotagged tweets. | It detects events in tweet streams; it does not compare match-label visibility across ranked city and national lists. |
| [Ozturkcan et al. (2019)](https://doi.org/10.1080/0144929X.2019.1583284) and [Wunderlich & Memmert (2022)](https://doi.org/10.1007/s13278-021-00842-z) | Turkish league tweet volume before, during, and after matches; Premier League tweet sentiment and activity around matches and goals. | They analyze tweet streams and content, not a match label’s presence or mismatch in paired city–Turkey trend lists. |
| [Lemoine-Rodríguez et al. (2026)](https://doi.org/10.1016/j.cities.2026.107696) | Topic diversity, geographic diffusion, language diversity, and user behavior in a six-day New Year sample from 29 cities. | It models topics in city tweet samples rather than platform-ranked lists linked to scheduled match windows. |

</details>

## Fixtures, pilot and analysis

The source is the lab-provided **#Secim2023** archive, Harvard Dataverse v8. Its 78 monthly files cover Turkey and 12 cities from January through June 2023. We joined it to official fixture records and dated match-label sources. Of the 28 fixtures listed, 26 were played. Five May matches were used to develop the method, leaving 21 for the main analysis. The dictionary uses a sourced match hashtag for 19 fixtures and a canonical home–away pairing for two. The hashtag-only estimate was +3.60 points across 19 fixtures. A label can miss other ways fans discussed a match. [Pinned archive](https://doi.org/10.7910/DVN/QJA1ZW) · [Fixtures](data/fixtures_2023_h1.csv) · [Label sources](data/match_labels.csv) · [Label sensitivity](outputs/label_type_sensitivity.csv)

For three fixtures, the chosen label appeared on neither list in any valid pair, even at full depth. These were Sevilla away, Fatih Karagümrük away and İstanbulspor at home. Fans could have discussed any of these matches using different words. The archive measures the visibility of the selected phrase. [Paired observations](outputs/paired_windows.csv)

For each of the 12 half-hour intervals per match, we chose the national snapshot nearest the midpoint, then the city snapshot nearest that national observation within the same interval. A pair needed a gap of at most ten minutes and at least ten entries on each list. An eligible city needed four of six intervals in each phase. All 12 cities qualified for all 21 matches. Because cities can share a national snapshot, we resampled whole matches to estimate uncertainty. [Fixture-level results](outputs/fixture_phase_summary.csv) · [Timing sensitivity](outputs/tolerance_sensitivity.csv)

### Label-source timing audit

The frozen label rule required a dated source but did not require that the source itself predate kickoff. A post hoc audit found that the cited sources for `#FBvKON` and `#KYSvFB` document an official result post and an in-play goal post, respectively. A pre-match beIN post used the alternate `#FBvKNY` for Fenerbahçe–Konyaspor; for Kayserispor–Fenerbahçe, no exact pre-kickoff hashtag was verified in the targeted search, so the strict sensitivity uses the canonical fixture pair. The same exact `#GSvFB` and `#FBvİBFK` labels were independently verified in pre-match sources, so those labels stay the same. The original dictionary and primary estimate remain frozen.

Rechecking the selected raw snapshots with those stricter source choices gives a descriptive point estimate of **+3.33 percentage points** across 21 fixtures. Excluding the two fixtures under their original labels gives **+2.86 points** across 19 fixtures. These are post hoc sensitivity estimates; the pre-specified primary 95% match-clustered interval remains −0.77 to +8.06 points and includes zero. The result is not evidence of a reliable increase and is not causal. The source-level record and reproducible calculation are in [the timing audit](outputs/label_source_timing_audit.csv) and [the sensitivity table](outputs/source_timing_sensitivity.csv). Evidence: [post-match Fenerbahçe–Konyaspor result source](https://www.republika.rs/sport/fudbal/416729/nastavlja-se-raspadanje-konje-stanojevic-i-dalje-bez-gola-i-pobede-na-kormilu-orlova), [pre-match #FBvKNY beIN source](https://www.sporekrani.com/haberler/82311/bedava-canli-mac-izle-fenerbahce-konyaspor-25-subat-bein-link), [KYSvFB goal source](https://www.fcupdate.nl/voetbalnieuws/2023/03/absolute-wereldgoal-kadioglu-helpt-fenerbahce-aan-overwinning), [pre-match #GSvFB source](https://www.sporekrani.com/haberler/82509/bein-link-galatasaray-fenerbahce-4-haziran-canli-mac-izle), and [pre-match #FBvİBFK source](https://www.yenisafak.com/spor/kupada-final-gunu-4537569).

## How much does one match matter?

At depth 10, disagreement rose in 13 fixtures, fell in four and stayed the same in four. A two-sided sign test on the 17 non-ties gave p = 0.049. It tests whether increases and decreases are equally likely. The interval above describes uncertainty in the mean change. [Statistical summary](outputs/overall_summary.csv) · [Omit one fixture at a time](outputs/leave_one_fixture_out.csv)

Omitting each match in turn gave a first-10 change between +1.83 and +4.53 percentage points. The largest individual rise occurred on 19 January. Fenerbahçe Beko also began a EuroLeague game against Monaco 15 minutes after the football kickoff that evening. A screen of the official men's EuroLeague schedule found two other tipoffs inside our football windows, on 16 March and 6 April. All three fixtures remain in the estimate. The screen covers EuroLeague start times only. Concurrent events and other match-related topics can compete for space on each list. [Fixture-by-fixture screen](outputs/euroleague_calendar_screen.csv) · [EuroLeague schedule](https://api-live.euroleague.net/v2/competitions/E/seasons/E2022/games)

## Reproduce the results

From the repository root, use Python 3.13 (the audit ran with 3.13.16). The scripts below use the standard library. Downloaded archives stay in the ignored data/raw directory. The downloader checks each file against its catalogue size and MD5.

```bash
python analysis/download_data.py
python analysis/verify_data.py
python -m unittest discover -s analysis
python analysis/run_analysis.py
python analysis/summarize_visibility.py
python analysis/audit_primary.py
```

To refresh the contextual basketball calendar, run `python analysis/check_euroleague_calendar.py` with an internet connection. A fresh repository copy verified all 78 archive checksums, passed 27 tests, reran the Python and Node.js analysis audits, and reproduced 18 generated outputs byte for byte, including the figure. The four pre-analysis file fingerprints also matched. The supplementary, post hoc label-source timing audit uses Node.js's standard library and can be reproduced after the Python analysis with `node analysis/audit_label_source_timing.cjs`.

The independent audit reconstructs the primary estimate directly from the raw snapshots. For the earliest fixture, Antalyaspor–Fenerbahçe on 3 January, disagreement occurred in 2 of 72 valid city–time pairs before kickoff and 11 of 72 afterwards. Each city contributed six pairs in each phase for this match. [Raw-record audit](outputs/primary_audit.json) · [Pre-analysis file fingerprints](outputs/pre_analysis_versions.json) · [Separate May pilot](pilot/README.md)

## Research record

The [frozen pre-analysis protocol](outputs/protocol_pre_analysis.md) preserves decisions recorded before the main results were calculated. The [current Turkish protocol](PROJE_PROTOKOLU.md) records what changed after that point, including this post hoc source-timing audit. AI assisted with literature searches, code, analysis checks and writing. Selim selected the football case and supplied the pilot judgments. [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)
