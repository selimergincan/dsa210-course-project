# How to check the Matchday results

[Project](README.md) · [Türkçe](PROJE_PROTOKOLU.md) · [Counts](#how-the-counts-are-built) · [56 lower ranks](#where-were-the-56) · [Next half hour](#what-happened-in-the-next-half-hour) · [Labels](#does-the-headline-depend-on-the-label) · [Cities](#how-much-does-one-city-matter) · [Other evenings](#did-overlap-also-fall-on-other-evenings) · [Joint misses](#what-else-was-below-tenth) · [Rebuild](#rebuild)

**Question.** Did top-ten disagreement change in either direction between the three hours before kickoff and the three hours from kickoff? Both windows include their start and exclude their end. The second may extend past the final whistle. All 21 games started between 19:00 and 23:00 Türkiye time, so we cannot separate match-related changes from ordinary evening variation.

**Primary estimate.** Compute each city’s share of valid half hours with a mismatch in each period. Subtract before from after. Average cities equally within each game, then average the 21 games. The rate moved from 3.37% to 6.77%, a change of **+3.39 percentage points** (95% match bootstrap interval −0.77 to +8.06). The [independent reconstruction](outputs/primary_audit.json) gives 19/560 before converting to points.

**Decision history.** The [30 November design commit](https://github.com/selimergincan/dsa210-course-project/tree/99c5e1bfc559110a94b75fe92b390a16fe410fed) and [2 December results commit](https://github.com/selimergincan/dsa210-course-project/commit/67ea7d86285b405a468e7fbb598afcb8f2574a96) contain identical fixture and label CSVs and the same primary analysis script. The [30 November protocol](https://github.com/selimergincan/dsa210-course-project/blob/99c5e1bfc559110a94b75fe92b390a16fe410fed/PROJE_PROTOKOLU.md) gives the two-sided question and pairing rules before the first results. The [copy saved on 2 December](outputs/protocol_pre_analysis.md) retains the earlier date in its header and adds literature and pilot notes. Its fingerprint identifies that later copy. The [saved script](outputs/run_analysis_pre_analysis.py) matches the earlier code. The current script changes its figure rendering. No external preregistration was made.

## Why track one label per match?

Selim plays football. In the pilot, he found *Sivas* ambiguous but marked *Fenerbahçe - Sivasspor* as match-specific. We hid city, time and rank. Of 26 eligible names we sampled 12 and set aside one spelling variant seen during calibration. Of the remaining 11, three identified matches, one referred to another sporting branch and seven were ambiguous. The three specific judgments map to two fixtures. We added dates from the calendar. Five responses lack an explicit reason. One reader illustrates ambiguity but cannot establish accuracy. The dictionary stayed fixed. [Selection](outputs/selim_pilot_blind_audit.metadata.json) · [Responses](outputs/selim_pilot_responses.csv)

During the Gezi Park protests, [Varol and colleagues, Table 3 and Fig. 3](https://varollab.com/data/publications/files/2014-websci-gezi.pdf) monitored the national and 12 city top tens. In the archive used here, [Najafi and colleagues, Fig. 6](https://www.nature.com/articles/s41598-024-58006-w#Fig6) identified İstanbul, Eskişehir and Diyarbakır as distinctive in their trending topics. [Van Horn and colleagues, pp. 9–10](https://dhq-static.digitalhumanities.org/pdf/000271.pdf#page=9) explain why a national appearance can precede a local one when observations stop at ten. Here the football calendar fixes the dates and the longer lists let us check the **same pair of snapshots** at different depths. That separates a specific match label ranked below tenth from one absent from that city snapshot. [Comparison with 18 studies](PROJE_PROTOKOLU.md)

### Can a label appear during another match?

I checked each of the 21 match windows for the other 20 fixed labels, using the same normalization as the primary analysis. Counting each selected snapshot once gives **3,153 lists** (250 national and 2,903 city). The assigned label appeared in 1,864 lists and reached the top ten in 1,364.

Only one of the 420 combinations of a match and another fixture’s label produced a hit. On 4 June, during a single half hour, 11 lists carried both `#GSvFB` and `#FBvGS`, the label assigned to the 8 January derby. The June label ranked first on all 11 lists. The January label ranked 23rd to 48th. At 21:11:44 Türkiye time the national ranks were 1 and 27. Counting either label there would leave the June top-ten classification unchanged.

This exploratory check covers only the selected times and names. The 420 combinations share lists. They cannot yield an independent error rate or tell us which fixture people meant. [All 21 windows](outputs/calendar_label_audit.csv) · [Calendar check](analysis/audit_calendar.py)

<details>
<summary>Did any of the five May tags also appear?</summary>

I searched the same 3,153 lists for the five tags in the [pilot dictionary](pilot/fixtures.json). No May observations entered this calculation. Of 105 tag–window combinations, one reused the assigned expression. Both the 29 April league game and the 3 May cup game used `#SVSvFB` in their dictionaries. That tag appeared in 105 of 151 selected lists on 29 April. The string alone cannot distinguish the fixtures.

Of the 104 combinations with a different expression, only one produced a hit. On 3 January, nine lists carried `#FBvANT` at ranks 48–50 alongside the assigned `#ANTvFB`. At 22:41:57 local time Türkiye ranked them 49th and second, respectively. None of the distinct pilot tags reached a study top ten. This is a check for shared wording. It cannot identify which match a user meant or establish that a pilot tag trended in May. [All 105 checks](outputs/pilot_label_overlap.csv) · [Code](analysis/audit_pilot_labels.py)

</details>

## How the counts are built

**Reconstruct the sample.** The [paired records](outputs/paired_windows.csv) include all 3,024 planned slots. The field `selection_status = selected` marks 2,974 candidate pairs within 15 minutes, including observations for the wider timing check. For the primary result also require `time_gap_minutes <= 10` and `minimum_list_length >= 10`. The tighter time limit removes 71 pairs. All remaining lists pass the length check, leaving **1,447 before and 1,456 from kickoff**. All 12 cities meet the coverage rule for every game.

Each valid city–time pair falls into one of four cells depending on whether the label appears in both lists, only the city list, only the Turkey list, or neither. A pair with a missing snapshot is excluded. The first-10 and full-list results use the same paired observations. A Turkey snapshot can be paired with multiple cities, so pooled cell counts are descriptive and do not reproduce the equally weighted fixture average.

| First 10 entries, raw counts of city–time pairs | Before | After |
|---|---:|---:|
| Both lists contained the match label | 221 | 1,022 |
| City list only | 2 | 0 |
| Turkey list only | 48 | 100 |
| Neither list contained it | 1,176 | 334 |
| Valid pairs out of 1,512 possible in each phase | 1,447 | 1,456 |

The pre-analysis protocol also specified a descriptive rate among pairs where either first-10 list contained the label. Of 271 label-visible pairs before kickoff, 50 were mismatches (18.5%). After kickoff, 100 of 1,122 label-visible pairs were mismatches (8.9%). This pooled calculation counts raw city–time pairs, so some Turkey snapshots recur across cities. It complements the equal-weight main result but does not replace it.

### Same matches and cities, different denominators

Could the drop from 18.5% to 8.9% simply reflect which cities and matches enter the comparison? In this exploratory check, I kept the same 119 match–city combinations across 11 matches and used the same weights in both rows.

| Pairs counted within each combination | Before | From kickoff | Change in percentage points |
|---|---:|---:|---:|
| All valid pairs | 9.22% | 13.36% | +4.14 |
| Label in at least one top ten | 27.08% | 14.12% | −12.97 |

The numerator stays the same within each period. Removing pairs where both top tens lacked the label raises the earlier rate much more. Changing the denominator alone can reverse the direction even with the same groups and weights. Visibility itself can change around kickoff. Selecting on it limits this comparison to a subset and cannot establish a causal effect.

<details>
<summary>Recreate the two denominators</summary>

To reproduce from the [group counts](outputs/visibility_by_city_fixture_phase.csv), set both `minimum_list_length` and `depth` to 10. Of 252 combinations, 119 had positive `either_visible_bins` before kickoff and 216 from kickoff. Keep the 119 positive in both periods. Divide `mismatch_bins` first by `valid_bins`, then separately by `either_visible_bins`. Average cities equally within each match, then matches equally. Subtract before rounding. The primary estimate retains all 21 matches.

</details>

**What changes below rank ten?** Before kickoff, scanning the full lists added 85 mismatches and resolved 34 others, taking the count from 50 to 101. After kickoff, all 100 top-ten mismatches had the label in Turkey's first ten only. **In 56 of those pairs the city list also carried the label further down.** Scanning the full lists resolved those 56 and added just 9, taking the count from 100 to 53. [Paired observations](outputs/paired_windows.csv) · [Counts by depth](outputs/visibility_by_depth_phase.csv)

### How can both rates move in opposite directions?

Across **all 21 games**, the label was much more likely to appear in at least one top ten after kickoff. Among those appearances, a smaller share were mismatches. The first change outweighed the second in the sample.

| Original weights throughout | Before | From kickoff | Contribution to the change, points | 95% interval for contribution |
|---|---:|---:|---:|---:|
| In either top ten, V | 18.51% | 77.11% | +7.91 | +3.57 to +15.16 |
| Mismatch given visibility, Q | 18.22% | 8.77% | −4.52 | −12.04 to +1.35 |
| All pairs, D = V × Q | 3.37% | 6.77% | **+3.39** | −0.77 to +8.06 |

<details>
<summary>Recreate the two contributions</summary>

For each phase, compute V and D with the same weights as the primary result. Average the valid bins within each city, then the cities within each game, then the games. Set Q = D / V **after** that averaging. This retains cities with no visible label. Q differs from both the pooled proportions above and the averages over 119 groups. The mix of visible records can change.

One way to get from the earlier product to the later one is to change V first and Q second. Reversing the order allocates their interaction differently. I averaged the two orders, using unrounded rates.

- Visibility's contribution is the change in V times the average of the two Q values.
- The conditional contribution is the change in Q times the average of the two V values.

This exploratory identity gives two parts of one estimate. It does not identify causes. I recalculated both parts in the same 10,000 paired game resamples used for the original interval. Together the parts recover the original change in every draw. The endpoints of their separate intervals do not add.

[Inputs](outputs/visibility_by_city_fixture_phase.csv) · [Parts](outputs/visibility_parts.csv) · [Code](analysis/audit_visibility_parts.py) · [Tests](analysis/test_visibility_parts.py)

</details>

### Where were the 56?

<details>
<summary>What changes if the lists are five, ten or fifteen minutes apart?</summary>

I kept the original labels and snapshot selection, varying only the maximum time gap. In the [paired records](outputs/paired_windows.csv), filter selected post-kickoff pairs to both lists of length ≥10. A lower city rank has `country_only` at ten and `both` at full depth.

| Maximum gap | Eligible pairs | Türkiye only at depth 10 | Listed lower in the city |
|---|---:|---:|---:|
| 5 minutes | 1,274 | 89 | 51/89 (57.3%) |
| 10 minutes | 1,456 | 100 | 56/100 (56.0%) |
| 15 minutes | 1,490 | 101 | 56/101 (55.4%) |

The smaller samples are subsets of the larger ones. The similar shares describe sensitivity to the gap in these records. The lists were collected at different times, so the label could still move between observations.

</details>

Keep the original 100 national-only top-ten pairs fixed. In the [100-row table](outputs/headline_pairs.csv), `date` is the match date and both clocks use Türkiye time (UTC+3). A blank city rank means the label was absent from the returned list. Each row joins to `paired_windows.csv` by fixture, city, phase (`post`) and half hour (`bin` 1–6).

| City rank | Pairs | What another reader would see |
|---|---:|---|
| 11–20 | 18 | Five were exactly 11th, including the opening example. |
| 21–33 | 8 | Reading the first 33 entries finds these eight too. |
| 34 or deeper | 30 | Rizespor contributed 17 and Konyaspor 10. |
| Absent | 44 | The archived city list ended without this label. |

Of the 56 lower ranks, five were at 11, 13 were at 12–20 and 38 were at 21 or deeper. The snapshots need not be simultaneous, so we cannot infer which place picked up a topic first.

<details>
<summary>Why rank 49 can disappear at equal length</summary>

On 15 April at 21:08:06 in İstanbul, `#FBvANK` was 11th. Later, at 23:16:00, it was 49th of 50. The paired national list at 23:17:34 ranked it second but ended at 48. The full lists agree. Truncating both at 48 drops the city entry. This is the only one of the 56 cases lost at the shorter length.

</details>

### What happened in the next half hour?

**Exploratory.** Start with the original 100 national-only top tens. Keep the city, fixture and label fixed. Look exactly one bin ahead within the three hours from kickoff. Require a valid pair there, even if the label has left the national top ten. Count whether its city rank is 1–10. Never skip a missing bin. The city observations are 16 minutes 16 seconds to 43 minutes 28 seconds apart. These are successive half-hour bins, not measurements of response time.

| Starting group | Misses | Last bin | Next pair invalid | Next local top ten | Games contributing | Starting national snapshots |
|---|---:|---:|---:|---:|---:|---:|
| İstanbul | 53 | 12 | 1 | 6/40 (15.0%) | 14 | 40 |
| Other cities pooled | 47 | 2 | 0 | 36/45 (80.0%) | 7 | 12 |

**Same national record, two paths.** On 15 April, the 21:10:25 national record ranked `#FBvANK` fourth. İstanbul ranked it 11th at 21:08:06 and 11th at 21:38:19. İzmir ranked it 33rd at 21:08:52 and second at 21:39:05. Both cities paired with the same national record again at 21:32:07. [Open the four city observations](https://selimergincan.github.io/dsa210-course-project/#followup)

**What did an absence mean?** All 44 city lists without the label had it at some rank in another valid bin for that city and match, including all 37 without either checked expression. Among available bins we observed it only earlier in 18 cases, only later in 19, and on both sides in seven. Eight cases lack an earlier valid bin and eight lack a later one. The 44 cases span 24 game–city combinations in 11 games.

<details>
<summary>Compare the same national snapshots, change the weights and try all four label rules</summary>

The groups overlap at **11 starting national records in seven fixtures**. At each record, keep only cities that missed the label and had a valid next pair. Average the next-bin indicators among the other cities first, then give each national record equal weight. This gives 18.2% for İstanbul (2/11) and 73.4% for the other cities. Pooling those other cities instead gives 35/43. For example, on 19 January at 20:46:35, four of seven other cities made the next top ten. That national record contributes 4/7 once.

| [Label rule](#does-the-headline-depend-on-the-label) | Starts | İstanbul, next bin | Others, next bin | Shared starts | İstanbul / others, equal weight per shared start |
|---|---:|---:|---:|---:|---:|
| Original | 100 | 6/40 | 36/45 | 11 | 18.2% / 73.4% |
| Merge I and İ | 109 | 7/41 | 43/52 | 12 | 25.0% / 75.6% |
| Two pre-match substitutions | 99 | 5/39 | 28/39 | 10 | 10.0% / 70.7% |
| Both changes | 108 | 6/40 | 35/46 | 11 | 18.2% / 73.4% |

For each rule, reselect the starting pairs and look for that same expression in the next bin. The four rows reuse the same source lists. Using all eligible starts under the original rule, weighting fixtures equally within each group gives 29.8% versus 83.6%. Omitting one fixture at a time from the pooled rates gives 12.8–17.1% and 75.0–88.5%.

If we ask about **any later valid bin**, 10/41 İstanbul starts and 45/45 elsewhere had at least one later local top-ten appearance. This includes one İstanbul case with a gap in the immediately following bin. Early misses have more opportunities to qualify. The next-bin comparison gives each eligible start one chance. Neither comparison measures how long the label stayed in the top ten between observations. Consecutive misses may come from the same run.

[Pair ledger](outputs/followup_pairs.csv) · [Summary](outputs/followup_summary.csv) · [Calculation](analysis/audit_followup.py) · [Independent checks](analysis/test_followup.py). In this ledger 0 denotes an observed list without the label. A blank next rank means the window ended or no valid pair existed. Filter both `label_rule` and `spelling` to `original` to recover the 100 starting rows.

</details>

### Does the İstanbul pattern appear without Fenerbahçe?

The [separate league comparison](extension/README.md) covers all 151 other played Süper Lig games in the same six months, including May. The [plan](extension/PLAN.md) fixed the strings, thresholds and estimands before the new counts. The 21-game design stays intact.

At 149 national top-ten observations across 33 eligible games, the equal-game miss gap was +35.73 points. Of those, 17.60 came from lower ranks and 18.13 from absences. The next-bin gap was 28.73 points across all eligible pairs, and 3.29 points after requiring shared misses and weighting each game equally. [Why those estimates differ](extension/README.md#why-the-next-half-hour-depends-on-the-denominator). See the [shared starts](extension/starts.csv) and [equal-game comparison](extension/comparison.csv) for both denominators. The published source examples cover only part of the calendar. A predicted string can miss the wording in use.

Two [post hoc checks](extension/README.md#was-the-gap-specific-to-match-hashtags) put the +35.73 points in context. On the same 1,745 pairs, neighbouring topics showed a +30.30-point gap. Subtracting the two scores within each pair gave +5.43 points (95% group bootstrap interval −4.54 to +16.24). Averaging all other distinct top-ten names instead gave a paired difference of −3.08 points (−13.04 to +8.17). In the 142 snapshots with cities observed both before and after İstanbul, the hashtag gaps were +35.72 points against earlier cities and +36.14 against later ones. [Reproducible estimates](extension/context.csv)

### What if we also look for the fixture name?

At 19:11:04 on 19 March, İstanbul’s list lacked `#ALYvFB` but ranked `Alanyaspor - Fenerbahçe` 19th. The paired Türkiye snapshot at 19:13:23 ranked the hashtag sixth and the name 18th. This lets us test a specific limitation of tracking a single expression.

**Exploratory rule.** I added the [fixture table’s](data/fixtures_2023_h1.csv) short home and away names in that order, following the [pilot](pilot/README.md). Each list independently qualifies with either expression. For two fixtures these were already identical. Timestamps, ranks and weights stay fixed.

| Among the original 100 post-kickoff top-ten mismatches | City lists |
|---|---:|
| Original label present below tenth, regardless of any other wording | 56 |
| Original label absent, ordered fixture name present below tenth | 7 |
| Neither expression on the returned list | 37 |

All seven additional city entries came from **two fixtures and three national snapshots**. On 19 March, İstanbul showed the name at ranks 19 and 23. On 6 April, five cities shared the same 22:12:36 Türkiye snapshot. Their ranks ranged from 20 to 24. These are clustered examples of alternative wording. They cannot estimate how often another expression was missed across football generally.

The broader rule gave 63/100 below tenth with either expression. None of the 1,456 post-kickoff top-ten classifications changed. Before kickoff, two pairs went from neither list to city only, in Konya on 6 April and Mersin on 11 June. The mean top-ten change was **+3.26 points** (3.51% to 6.77%) against **+3.39** with the original label. At full depth, the number of games with at least one hit rose from 18 to 19. The additional game was Sevilla away. The original dictionary, full sample and primary interval stay fixed.

[Seven timestamped pairs](outputs/fixture_name_pairs.csv) · [Ranks in 3,153 lists](outputs/fixture_name_ranks.csv) · [Both rules and depths](outputs/fixture_names.csv) · [Calculation](analysis/audit_fixture_names.py)

<details>
<summary>When does a hashtag alone miss the ordered team names?</summary>

For the 19 matches with a hashtag, classify each valid city list at full depth. In two other games the original label already was the fixture name. This exploratory comparison uses only the two expressions already checked.

| City list | Before | From kickoff |
|---|---:|---:|
| Neither | 514 | 248 |
| Hashtag only | 320 | 809 |
| Both | 238 | 225 |
| Fixture name only | 251 | 35 |
| **All** | **1,323** | **1,317** |
| Name only among lists with either | 251/809 (31.0%) | 35/1,069 (3.3%) |

In 284 of the 286 name-only cases the name ranked below tenth. That explains why adding it barely changed the top-ten estimate. All 286 paired national lists carried the same name. The 251 pre-match hits came from seven games and the 35 later hits from two. Requiring either expression in both phases leaves 185 game–city groups across 17 matches. Averaging city proportions within games, then games equally, gives 25.06% and 3.21%. This describes wording in returned lists, not a change in how fans wrote. [Counts and weights](outputs/name_by_phase.csv) · [Reconstruction](analysis/test_fixture_names.py)

</details>

### How did 100 become 91?

Reading ten more entries on both sides changed 27 classifications in opposite directions. These are raw counts for the same 1,456 pairs in the three hours from kickoff. The primary estimate also uses the pre-kickoff period and weights cities and matches equally.

| Group | Valid pairs | Top 10 mismatches | Resolved | Still mismatched | New | Top 20 mismatches |
|---|---:|---:|---:|---:|---:|---:|
| İstanbul | 121 | 53 | 18 | 35 | 1 | 36 |
| Other 11 cities | 1,335 | 47 | 0 | 47 | 8 | 55 |
| **All cities** | **1,456** | **100** | **18** | **82** | **9** | **91** |

<details>
<summary>Trace the 27 switches and compare match weights</summary>

- **Türkiye only → both lists.** All 18 city ranks from 11 to 20 came from İstanbul, across 11 matches. In 13 cases, Türkiye also showed the label in its first ten on both sides of the city observation. The other five lacked a usable [timing check](#timing-check).
- **Neither list → Türkiye only.** All nine new mismatches used the same Türkiye list. On 6 April at 21:43:55, `#FBvKYS` ranked 11th nationally and missed the first 20 entries in nine paired cities. One national observation thus contributed nine comparisons. In these nine pairs the ordered name `Fenerbahçe - Kayserispor` ranked 22nd nationally and 18th–24th locally. Accepting either expression at rank 20 puts both lists in scope in Konya, Eskişehir and Kayseri. The national list and all nine city lists contain the name at full depth. These nine cases are separate from the seven among the original 44 absences.

At full depth the count is 100 − 56 + 9 = 53. These observations describe this sample. [Transition counts](outputs/top20_transitions.csv) · [Rebuild the table](analysis/audit_transitions.py) · [Other cutoffs](outputs/equal_depth_audit.csv)

**Two different counts happen to equal 53.** There were 53 full-list mismatches across all cities after kickoff. Separately, İstanbul supplied 53 of the 100 top-ten mismatches. Of those 53 İstanbul observations, 25 had a local entry below tenth and 28 had no local entry for that label.

The [headline ledger](outputs/headline_by_fixture.csv) traces the 100 post-kickoff top-ten mismatches to 16 fixtures and 54 distinct national snapshots. Pooling the pairs gives 56/100. Giving each of the 16 fixtures equal weight gives 53.05%, the arithmetic mean of their individual fractions (city_below_10 divided by mismatches). The five fixtures without a post-kickoff mismatch have no defined fraction. Omitting each game in turn gives 49.3% to 61.1% for the pooled share. Leaving out 19 January gives the low end, (56 − 19)/(100 − 25). These descriptive checks use the original label rule and address how the mix of fixtures affects the headline count.

</details>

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

**Why leave May out?** The same five games informed two decisions. For the label review I sampled candidate names from three hours before and three hours from kickoff in Türkiye and four cities. For pairing I used only the three hours from kickoff (5 matches × 4 cities × 6 half hours = 120 slots). Holding out those games in all cities kept method development separate from the study results.

<details>
<summary>How did the pilot change the pairing rule?</summary>

I first chose each list independently near the middle of each half hour. Of 119 available pairs, 16 were more than ten minutes apart. I then chose the city observation nearest the selected national one in that same half hour. With the ten-minute limit and the list length requirement, 111 of 120 slots qualified. The new rule can pick a different city snapshot, which explains why the count exceeds 119 − 16. [Pilot comparison by city](outputs/may_pairing_audit.csv) · [Pilot protocol](pilot/README.md)

</details>

The project uses the course’s research-data option. The source is the lab-provided **#Secim2023** archive, Harvard Dataverse v8. Its 78 monthly files cover Turkey and 12 cities from January through June 2023. We joined it to official fixture records and dated match-label sources. Of the 28 fixtures listed, 26 were played. Five May matches were used to develop the method, leaving 21 for the main analysis. The dictionary uses a sourced match hashtag for 19 fixtures and a canonical home–away pairing for two. The hashtag-only estimate was +3.60 points across 19 fixtures. A label can miss other ways fans discussed a match. [Pinned archive](https://doi.org/10.7910/DVN/QJA1ZW) · [Fixtures](data/fixtures_2023_h1.csv) · [Label sources](data/match_labels.csv) · [Label sensitivity](outputs/label_type_sensitivity.csv)

<details>
<summary>Check Turkish spelling and the two fixture names</summary>

**Exact matching.** The [normalizer](analysis/run_analysis.py) converts Unicode to NFC, lowercases with Turkish I → ı and İ → i, replaces punctuation (including # and the hyphen) with spaces and collapses whitespace. The whole normalized trend name must match. A single team name or a substring does not qualify. The two fallback labels use short team names in official home–away order. Sponsor and corporate suffixes in the official match cards are omitted.

**Why use team names twice?** The club used the same slogan, `#FenerinMaçıVar`, in previews quoted for [Karagümrük on 10 April](https://trsondakika.com/spor/karagumruk-fenerbahce-maci-ne-zaman-saat-kacta-hangi-kanalda) and [Başakşehir on 19 April](https://trsondakika.com/spor/basaksehir-fenerbahce-maci-ne-zaman-saat-kacta-hangi-kanalda). That phrase cannot distinguish opponents. These examples illustrate why we wanted a match-specific expression. Other posts may use other tags.

**Spelling.** For İstanbulspor the [broadcast source](https://www.sporekrani.com/haberler/82436/bedava-canli-mac-izle-fenerbahce-istanbulspor-24-nisan-bein-link) used `#FBvİST`, while the archive contained `#FBvIST`.

As a post hoc check we treated dotted and dotless i as equivalent across **all 21 fixtures**. Only İstanbulspor changed. The top-ten estimate became +4.03 points, the full-list estimate −2.63, and the shorter-list estimate +0.30. The last estimate is close to zero under either spelling rule, and even its direction depends on that choice. We retained the original dictionary for the main analysis. [Spelling check, rows marked `fold_i`](outputs/equal_depth_audit.csv)

</details>

For each of the 12 half-hour intervals per match, we chose the national snapshot nearest the midpoint, then the city snapshot nearest that national observation within the same interval. If two records were equally close we used the earlier one. A pair needed a gap of at most ten minutes and at least ten entries on each list. A match needed at least eight cities with four of six intervals in both phases. All 12 cities qualified for all 21 matches. Reducing the maximum gap to five minutes changed the estimate to +3.58 points across 20 matches. At 15 minutes it was +3.23 points across 21. [Fixture-level results](outputs/fixture_phase_summary.csv) · [Timing sensitivity](outputs/tolerance_sensitivity.csv)

### What was in the three windows with no label hit?

In three games the original expression never appeared at any rank. All three stayed in the primary estimate. After seeing those zeros, I looked for one alternative per game in the same lists. Each national snapshot counts once in the middle columns even when several cities share it.

| Match | Original expression | Alternative | Lists with alternative / selected lists | Of those, in top ten | Additional national-only pairs from kickoff |
|---|---|---|---:|---:|---:|
| 9 March | `#SVLvFB` | Sevilla - Fenerbahçe | 49/149 | 0 | 0 |
| 10 April | Fatih Karagümrük - Fenerbahçe | `#FKGvFB` | 73/137 | 72 | 8 |
| 24 April | `#FBvİST` | `#FBvIST` | 65/148 | 65 | 9 |

<details>
<summary>Where did the alternatives come from, and what changes if we use them?</summary>

The first and last alternatives come from the fixture-name and spelling checks. I found `#FKGvFB` while scanning the archive for short tags with `vFB` or `FBv`. It ranked eighth in Türkiye at 20:21:11, before the 20:30 kickoff. I could not verify it in an independent pre-match source. These choices depend on what appeared in the data and cannot validate a better dictionary.

**What if we substitute just those three expressions?** Keep the other 18 labels fixed. Of the 17 extra national-only pairs, one had the alternative below tenth in the city. The lower-rank share becomes **57/117 (48.7%)**. There are still no city-only pairs from kickoff. The equal-weight change becomes **+3.87 points**. To repeat it, replace the three zeros in the [match changes](outputs/fixture_phase_summary.csv) with the [alternative changes](outputs/zero_hit_audit.csv) divided by 100, then average all 21 matches. [Code](analysis/audit_calendar.py) · [Check the calculation](analysis/test_calendar.py)

</details>

<details>
<summary>What changes if a match label must have a pre-kickoff source?</summary>


In the frozen dictionary, `source_date` can refer to the quoted post. The page carrying it may be later. For example, the [Sevilla source](https://www.sporekrani.com/haberler/82341/bedava-canli-mac-izle-sevilla-fenerbahce-9-mart-exxen-link) quotes the club’s 8 March post in a 9 March article. The [11 June highlights](https://www.youtube.com/watch?v=pyqfw1ltsQg) list publication at 23:40:32 Türkiye time, after the 20:45 kickoff. A [separate report](https://www.yenisafak.com/spor/kupada-final-gunu-4537569) quotes the club using the same hashtag on 10 June.

The frozen label rule required a dated source but did not require that the source itself predate kickoff. A post hoc audit found that the cited sources for `#FBvKON` and `#KYSvFB` document an official result post and an in-play goal post, respectively. A pre-match beIN post used the alternate `#FBvKNY` for Fenerbahçe–Konyaspor. For Kayserispor–Fenerbahçe, no exact pre-kickoff hashtag was verified in the targeted search, so the strict sensitivity uses the canonical fixture pair. The same exact `#GSvFB` and `#FBvİBFK` labels were independently verified in pre-match sources, so those labels stay the same. The original dictionary and primary estimate remain frozen.

**What if we exclude both kinds of fixture at once?** I removed the two fixtures with canonical home–away names (IDs 234955 and 234973) and the two for which I could not verify pre-kickoff use of the original hashtag (247199 and 234919). With the original labels on the remaining 17 fixtures, the mean change was **+3.03 percentage points**. Of their 86 post-kickoff national-only top-ten pairs, **43 (50.0%)** showed the label further down the city list. The first calculation averages `post_minus_pre_top10` across the remaining rows. The second sums `city_below_10` and divides by the sum of `mismatches`. This is an exploratory exclusion of fixtures selected by label provenance. All retained fixtures still use one exact label, and other wording for the same match can appear in a list independently of that label. [Fixture estimates](outputs/fixture_phase_summary.csv) · [Headline counts](outputs/headline_by_fixture.csv)

Rechecking the selected raw snapshots with those stricter source choices gives a descriptive point estimate of **+3.33 percentage points** across 21 fixtures. Excluding the two fixtures under their original labels gives **+2.86 points** across 19 fixtures. These are post hoc sensitivity estimates. The pre-specified primary 95% match-clustered interval remains −0.77 to +8.06 points and includes zero. The result is not evidence of a reliable increase and is not causal. The source-level record and reproducible calculation are in [the timing audit](outputs/label_source_timing_audit.csv) and [the sensitivity table](outputs/source_timing_sensitivity.csv). Sources include the [post-match Fenerbahçe–Konyaspor result source](https://www.republika.rs/sport/fudbal/416729/nastavlja-se-raspadanje-konje-stanojevic-i-dalje-bez-gola-i-pobede-na-kormilu-orlova), [pre-match #FBvKNY beIN source](https://www.sporekrani.com/haberler/82311/bedava-canli-mac-izle-fenerbahce-konyaspor-25-subat-bein-link), [KYSvFB goal source](https://www.fcupdate.nl/voetbalnieuws/2023/03/absolute-wereldgoal-kadioglu-helpt-fenerbahce-aan-overwinning), [pre-match #GSvFB source](https://www.sporekrani.com/haberler/82509/bein-link-galatasaray-fenerbahce-4-haziran-canli-mac-izle), and [pre-match #FBvİBFK source](https://www.yenisafak.com/spor/kupada-final-gunu-4537569).

</details>

### Does the headline depend on the label?

Yes. In this exploratory check we held the same 2,903 pairs fixed and changed the label rule. Each time we identified the national-only top-ten mismatches from scratch among the 1,456 post-kickoff pairs. No city-only mismatch appeared after kickoff under any of the four rules.

| Label rule | Original 100 retained | New pairs | City rank below the top ten / national-only pairs | Mean change, percentage points |
|---|---:|---:|---:|---:|
| Original | 100 | 0 | 56/100 (56.0%) | +3.39 |
| Merge I and İ | 100 | 9 | 56/109 (51.4%) | +4.03 |
| Konyaspor pre-match hashtag and 4 March fixture name | 90 | 9 | 45/99 (45.5%) | +3.33 |
| Both alternatives together | 90 | 18 | 45/108 (41.7%) | +3.97 |

<details>
<summary>Which substitutions changed the result?</summary>

The two substitutions above change the count through the Konyaspor fixture. With `#FBvKON`, the city listed the label below tenth in 11 of 12 qualifying pairs. With `#FBvKNY`, none of 11 qualifying pairs had a lower local entry. The Kayserispor fixture contributed zero under either rule. This shows why the share above one half depends on the chosen labels. The last column instead averages within-city changes equally across cities and matches, keeping all 21 games. The alternatives use the same archives and provide no independent replication. [Counts and changes](outputs/headline_sensitivity.csv) · [Calculation](analysis/audit_context.py)

The top-20 comparison also varies with the rule. All resolved pairs still come from İstanbul, 18 under the original labels and 17 under the two substitutions, with either spelling rule. In all four cases the nine new mismatches share one national observation. The substituted Kayserispor label concerns 4 March. The 6 April cup match retains `#FBvKYS`.

</details>

## How much does one match matter?

At depth 10, disagreement rose in 13 fixtures, fell in four and stayed the same in four. Only [six of the 21 matches](outputs/fixture_phase_summary.csv) showed both a top-ten rise and a full-list decline. A two-sided sign test on the 17 non-ties gave p = 0.049. It tests whether increases and decreases are equally likely. The interval above describes uncertainty in the mean change. [Statistical summary](outputs/overall_summary.csv) · [Omit one fixture at a time](outputs/leave_one_fixture_out.csv)

The sign test assumes independent signs across matches. The bootstrap keeps cities and times together within each match and treats matches as independent resampling units. The same team played throughout this period, and events spanning several games could link their results. The interval describes sensitivity to the mix of matches under that assumption.

<details>
<summary>Omit each game and check for basketball overlaps</summary>

Omitting each match in turn gave a first-10 change between +1.83 and +4.53 percentage points. The largest individual rise occurred on 19 January. Fenerbahçe Beko also began a EuroLeague game against Monaco 15 minutes after the football kickoff that evening. A screen of the official men's EuroLeague schedule found two other tipoffs inside our football windows, on 16 March and 6 April. All three fixtures remain in the estimate. The screen covers EuroLeague start times only. Concurrent events and other match-related topics can compete for space on each list. [Fixture-by-fixture screen](outputs/euroleague_calendar_screen.csv) · [EuroLeague schedule](https://api-live.euroleague.net/v2/competitions/E/seasons/E2022/games)

</details>

## What changes when list depth changes?

The median of the 21 within-match changes was +2.08 points for the top ten and 0.00 for full lists. At full depth, nine matches declined, eight tied and four increased. Subtracting the full-list change from the top-ten change within each game gave 12 positive, five zero and four negative contrasts. A positive contrast can occur even if both rates rise. Only six fixtures had a strictly positive top-ten change and a strictly negative full-list change. These descriptive checks supplement the original mean.

I subtracted two changes within each match, keeping cities and half hours fixed, then averaged the 21 differences. The first two rows differ only in where the longer list stops.

| Paired change in percentage points | Mean | 95% interval |
|---|---:|---:|
| Top ten minus full lists | +6.66 | +0.58 to +13.66 |
| Top ten minus equal lengths | +3.74 | −0.91 to +9.15 |
| Full lists minus equal lengths | −2.92 | −6.10 to −0.34 |

Some of the first gap comes from unequal lengths. The second interval includes zero. Omitting each match in turn gives means of +4.49 to +7.83 in the first row and +1.77 to +4.76 in the second. These ranges describe the point estimates only.

The design specified the comparison of the top ten and full lists. We added these paired intervals, the variable cutoff and the city exclusions after seeing the results. We resampled 21 whole matches with replacement 10,000 times using seed 20261130 and the same match order for each measure. Intervals are pointwise bootstrap percentiles, with no adjustment for multiple comparisons. These exploratory contrasts describe sensitivity to measurement. They cannot establish a general increase in disagreement. [Every match](outputs/depth_by_fixture.csv) · [All intervals](outputs/depth_contrasts.csv) · [Calculation](analysis/audit_depth_contrasts.py)

## How much does one city matter?

For each of the 12 omissions we retained the same 21 fixtures and averaged the other 11 cities within each fixture. The result without İstanbul was +0.32 points. All other exclusions gave +3.41 to +4.08. The main analysis retains every city. In İstanbul alone, the equally weighted mean moved from 6.35% to 43.57%. Its pooled counts were 8/121 and 53/121. Different numbers of valid half hours per match account for the small difference between the pooled and weighted rates.

<details>
<summary>Inspect repeated national snapshots and collection order</summary>

There were 125 distinct national snapshots in each phase. The 50 pre-kickoff mismatches shared 13 of them. The 100 after kickoff shared 54. The median absolute time gap was 140 seconds in both phases, across all valid comparisons. After kickoff, the city record preceded the national one in 739 of 1,456 pairs and 73 of 100 mismatches.

Collection order also varied by city. İstanbul was recorded before Türkiye in 108/121 post-kickoff pairs, including 45/53 mismatches. İzmir preceded Türkiye in 103/122 pairs and recorded four mismatches in total. This timing limits any attempt to infer geographic diffusion or fan behavior. [City and timing checks](outputs/city_influence.csv) · [Code](analysis/audit_cities.py)

</details>

### Did the city also miss nearby names?

First, keep only pairs where **Türkiye ranked the match label in its first ten**. This differs from the earlier calculation that included either top ten. Before kickoff there were two city-only pairs, so the national condition leaves 269 of the 271 visible pairs. After kickoff it leaves all 1,122. Results below pool city–time pairs. They answer a different question from the equally weighted change over time.

| When the national top ten contained the label | İstanbul missed it | Other 11 cities missed it, pooled | Games with both denominators positive |
|---|---:|---:|---:|
| Before | 6/22 (27.3%) | 42/247 (17.0%) | 9 |
| From kickoff | 53/93 (57.0%) | 47/1,029 (4.6%) | 18 |

In 16 of the 18 comparable games after kickoff, İstanbul missed the label more often than the pooled other cities. Two were tied. A game with no national appearance has no conditional rate. Across the [four spelling and label rules](outputs/conditional_city_misses.csv) İstanbul's post-kickoff miss rate ranges from 55.6% to 61.2%, compared with 4.6% to 5.4% elsewhere. We chose this split after inspecting the results.

**Would a neighbouring name also go missing?** For the same 1,122 pairs under the original rule, I checked whether the city’s first ten contained the names immediately above and below the match label in Türkiye's top ten. A label at rank 1 has just one neighbour, rank 2. For a label at rank 4, if the city misses rank 3 but carries rank 5, that pair scores ½. Each pair contributes once. I used first occurrences of distinct normalized names without extending either top ten. The closest available name was always one rank away.

| Post-kickoff pairs | Match label missed | Adjacent names missed | All other names missed¹ |
|---|---:|---:|---:|
| İstanbul (93) | 57.0% | 52.7% | 66.7% |
| Other cities pooled (1,029) | 4.6% | 3.8% | 8.9% |
| İstanbul, shared times (71) | 56.3% | 50.7% | 65.8% |
| Other cities, shared times (781) | 5.4% | 4.7% | 9.6% |

¹ Mean fraction missing among all other distinct names in each national top ten. The last two rows restrict the comparison to the same 71 national snapshots with valid pairs in all 12 cities. Local collection times can still differ.

<details>
<summary>Reconstruct the 15 April example from the rank flags</summary>

In the [1,122 paired observations](outputs/neighbour_pairs.csv), filter to fixture `234962`, city `Istanbul`, bin `2`. For each national rank, 0 means the city included that name in its first ten, 1 means it missed it, and a blank skips an empty or repeated name. The three ranks around the label on 15 April give the following result.

| Türkiye rank | 3 | 4 · #FBvANK | 5 |
|---|---:|---:|---:|
| In İstanbul’s top ten? | Yes | No | Yes |
| Miss score | 0 | 1 | 0 |

This pair contributes 1 for the label and (0 + 0)/2 = 0 for its neighbours. This example is unusual. In 42 of İstanbul’s 53 misses, all available neighbours were also missing. In seven cases only one of two neighbours was missing. In just four, all available neighbours were present. The [offline test](analysis/test_evidence.py) rebuilds all twelve percentages from the rank columns. Verifying the names behind those columns still requires the raw archives.

</details>

The city gap persists for neighbouring names. Within İstanbul the match label is missed slightly more often than its neighbours and less often than all other names on average. Some of those names may also concern football. Neither benchmark isolates a football effect. This is an exploratory comparison with shared snapshots. [Counts and ranks](outputs/national_neighbours.csv) · [Calculation](analysis/audit_neighbours.py)

### What else was below tenth?

In **71 of the 100 pairs**, the city’s top ten also missed at least one topic immediately above or below the match label in Türkiye’s top ten. I then checked for all these names further down the same city lists. The opening example is excluded because both neighbours made İstanbul’s top ten.

| Pairs with a joint miss | Pairs kept | Label lower down | Mean share of missed neighbours lower down |
|---|---:|---:|---:|
| All | 71/100 | 36/71 (50.7%) | 73.2% |
| İstanbul | 49/53 | 23/49 (46.9%) | 77.6% |
| Other cities | 22/47 | 13/22 (59.1%) | 63.6% |

**One pair, one vote.** Consider only adjacent topics that missed the city’s top ten. Fifty pairs had one, 21 had two. On 2 February, in the fifth half hour from kickoff, Türkiye’s second-ranked match label was 22nd in İstanbul. Rank 1 was absent and rank 3 was 23rd. The label scores 1 and its neighbours average ½. Neighbours scored 1 in 49 pairs, ½ in six and 0 in 16. Their mean is (49 + 6 × ½) / 71 = 73.2%.

**Limits.** The other 29 pairs contained 20 lower ranks. The 71 selected pairs use 51 national snapshots across 16 games, a different sample from the 71 shared timestamps above. Most of the gap comes from İstanbul. Other cities contribute just eight national snapshots from five games. This exploratory comparison selects joint misses and can include other football topics. It cannot identify a football effect.

[All 100 pairs](outputs/neighbour_recovery.csv) · [Summary](outputs/neighbour_recovery_summary.csv) · [Code](analysis/audit_recovery.py) · [Independent check](analysis/test_recovery.py). For the two neighbour rank fields, a blank means there was no eligible neighbour on that side and 0 means the name was missing from the returned city list. The label’s city rank is blank for absence, as in the original table.

### How much else did the two lists share?

We examined this after seeing the İstanbul result. We removed each fixture’s chosen label on both sides of each valid pair. We then took the first nine distinct, nonempty normalized names in the original order and counted the size of the intersection. Nine keeps the comparison equal when one of the first ten entries is the match label. In 84 of 3,153 distinct snapshots we needed to read past the tenth entry to obtain nine other names.

| Mean shared names out of nine | Before | From kickoff |
|---|---:|---:|
| İstanbul and Türkiye | 5.76 | 3.06 |
| Other 11 cities and Türkiye, averaged equally | 7.80 | 8.15 |

The table averages valid slots within each city and match, then weights matches equally. Other names can still refer to the match. İstanbul differed in the composition of its lists even outside the chosen label, so a football-specific explanation would go beyond these observations. [City results](outputs/list_context_by_city.csv) · [Calculation](analysis/audit_context.py)

**Repeated entries.** The primary cutoff uses the first ten positions as returned. Of 3,153 distinct snapshots, 112 included a repeated normalized name in those positions. In a separate check, we kept the match label eligible and read until we had ten distinct nonempty normalized names. This changed none of the 2,903 top-ten classifications.

### Did overlap also fall on other evenings?

**Yes, by less on average.** I selected İstanbul after seeing the 21-game result. Before calculating the other evenings I [committed the comparison rule](https://github.com/selimergincan/dsa210-course-project/blob/171075a436434febd5b6b95aee6b44427e60f88d/analysis/evening_plan.md). This is exploratory. On both dates remove the index game's label and count shared names among the first nine remaining distinct topics. Other football terms can remain.

| Same eligible bins across 20 games | Earlier three hours | Later three hours | Change in shared topics |
|---|---:|---:|---:|
| Match evening | 5.63 | 3.06 | −2.57 |
| Same time, same weekday one week earlier or later | 5.49 | 4.74 | −0.75 |

The mean match change minus the comparison change was **−1.82 topics**. That contrast was negative for 17 games and positive for three. A negative contrast can also mean a smaller increase. Shared names fell on average even away from match days. Other events, reusing dates and choosing İstanbul after seeing its result limit interpretation.

<details>
<summary>Account for all 42 candidate comparisons and recompute the contrast</summary>

Try both offsets, with no replacements. One candidate was outside January–June, eight had a Fenerbahçe game and 18 June had only two common earlier bins and three later ones. This leaves 11 June without a comparison. The 32 eligible pairings used 27 dates, five used twice. Twelve games had both comparisons. The table therefore differs from the 21-game table above.

Require at least four bin positions with valid pairs on both dates per phase. Average only those common positions. For each match average its eligible date contrasts, then weight games equally. Calculate differences before rounding. On 15 April, overlap fell from 6.17 to 1.00. At the same hours it went from 7.67 to 5.00 on 8 April and from 8.00 to 6.67 on 22 April. The contrast for that game is −3.17 topics.

[All 42 comparisons](outputs/evening_pairs.csv) · [Summary](outputs/evening_summary.csv) · [Calculation](analysis/audit_evenings.py) · [Independent checks](analysis/test_evenings.py). Each bin string holds six counts in time order separated by vertical bars. A dot marks an unusable pair. The comparison concerns overlap in other topics. It cannot establish what caused a match label to change rank.

</details>

### Did the city gap widen more on match evenings?

**Yes, by 26.80 percentage points on average.** The earlier check counted names shared by İstanbul and Türkiye. Here I ask whether İstanbul diverged more than **the same other cities** around kickoff, compared with the same hours a week away. I used every distinct topic in Türkiye’s top ten, including times when the match label never appeared. This is an exploratory follow-up to the 21-game study. The separate 33-game comparison conditions on a nationally visible hashtag.

[Plan saved before calculating these gaps](https://github.com/selimergincan/dsa210-course-project/blob/4f070755e354fe0f62a62c804d7f60fe2158b09b/analysis/city_evening_plan.md) · [Bin counts](outputs/city_evening_bins.csv) · [Date pairs](outputs/city_evening_pairs.csv) · [Summary](outputs/city_evening_summary.csv) · [Code](analysis/audit_city_evenings.py) · [Tests](analysis/test_city_evenings.py)

| İstanbul minus other cities, in percentage points | Earlier three hours | Later three hours | Change |
|---|---:|---:|---:|
| Fenerbahçe match evening | +20.73 | +53.96 | +33.23 |
| Same weekday and clock time, a week earlier or later | +26.84 | +33.27 | +6.43 |

In 16 of the 20 games the gap widened more, or narrowed less, on the match evening. The other four contrasts were negative. The **95% group bootstrap interval was +13.72 to +39.84 points**. Leaving out one group at a time gave +23.69 to +30.10 points.

- **Does the selected label drive this?** Removing it from the national set on both dates, without filling its place, gave **+26.93 points**. Other football topics could remain.
- **Were comparison evenings free of football?** Fenerbahçe did not play on any of the 27 dates, but the [league calendar](extension/fixtures.csv) shows other Süper Lig matches on ten. Keeping only the 17 dates without a played league fixture gave **+30.80 points** across 15 games and 20 date pairs. This restriction also changes which games contribute.

<details>
<summary>How the paired calculation works</summary>

I started with the [32 eligible date pairs](outputs/evening_pairs.csv) from the earlier comparison. All 32 passed the city checks, with **367 of 384** possible paired half hours. In each bin I used the original nearest-snapshot rule, a ten-minute tolerance and lists of at least ten entries. Match-night record IDs must match the original paired table. A city needed four common bins in each phase. A bin needed İstanbul and at least seven of the same other cities on both dates. A date pair needed four such bins per phase.

Each row of the bin file identifies the game, date, phase and half hour. The column named for a city counts distinct nonempty national top-ten names absent from its local top ten. Divide by `topics`. Blanks indicate unavailable pairs. For the label removal check, subtract the city's `_label` indicator from its count and `has_label` from the denominator. Ranks below ten never fill a vacancy.

For each bin, subtract the other cities’ mean miss rate from İstanbul’s. Average bins within each three-hour phase. Subtract the earlier gap from the later one on each date, then subtract the comparison change from the match change. Average the available date pairs per game, then give each game equal weight. Differences use unrounded values.

Five comparison dates recur. I kept games connected by a shared comparison date together in 15 groups, ordered by smallest numeric fixture ID. I drew 15 groups with replacement per draw using Python `Random(20270101).choices`, retained equal game weights and took sorted positions 250 and 9,750 of 10,000 draws. This interval does not capture all calendar dependence. I selected İstanbul after seeing the main results. Concurrent events and changing lists could explain the contrast.

</details>

### When did the gap widen?

The two evenings started at different levels. Was the match-night gap already widening faster before kickoff? I split each phase into two 90-minute blocks and compared the two evenings at the same times. All four blocks retain the **same 20 games and 32 date pairs**.

| Minutes relative to kickoff | Match night | A week apart | Match minus comparison | Change from preceding block (95% interval) |
|---|---:|---:|---:|---:|
| −180 to −90 | 21.02 | 25.67 | −4.65 | — |
| −90 to 0 | 20.03 | 28.34 | −8.30 | −3.65 (−13.41 to +5.42) |
| 0 to +90 | 37.22 | 29.37 | +7.85 | +16.16 (+5.15 to +26.51) |
| +90 to +180 | 70.68 | 36.92 | +33.76 | +25.91 (+14.08 to +39.01) |

Entries are percentage points. The first two columns of numbers show İstanbul minus the other cities in the share of national top-ten topics missed locally. The change between the two **pre-kickoff** blocks allows both a fall and a rise. This cannot establish parallel trends. The largest separation came 90–180 minutes after kickoff. The exact onset and cause remain unknown.

<details>
<summary>Weights, missing half hours and uncertainty</summary>

This [exploratory plan](https://github.com/selimergincan/dsa210-course-project/blob/435dd9c975e841074c9b8d5e8dace94ac9918ffe/analysis/clock_plan.md) followed the original findings. I kept the same common cities in each paired bin as in the three-hour calculation. Each 90-minute block needed two of its three bins. I averaged bins within each block, then comparisons within games, then games equally. Each consecutive change compares unrounded differences within the same games. I reused the 15-group bootstrap above. These intervals are descriptive and unadjusted for multiple comparisons.

The additional [half-hour plot](https://selimergincan.github.io/dsa210-course-project/#city-evenings) was suggested during review. It uses available date pairs in each half hour, with equal weights for games. Individual points cover 18–20 games and 28–32 date pairs. No gaps are imputed. Averaging the plotted points would change the weights. Use the block table above to compare the same games.

**Could the changing sample explain the first and last points?** After seeing the plot, I compared the first and sixth half hours after kickoff. I started from the same 32 date pairs and kept the original eligibility rule. A city needed valid data on **both dates in at least four of the same six half hours before kickoff and at least four after**. Within each date pair I then required İstanbul and at least seven other eligible cities observed at both endpoints on both dates. I held that set of cities fixed across the two endpoints. I averaged comparisons within games, then games equally.

For the 19 games and 30 pairs that qualified, the city gap on match nights went from 23.06 points in the first half hour to 80.89 in the sixth. On comparison nights it went from 23.85 to 40.03. The curves still separated in this subset. Requiring the same cities across **all six** post-kickoff bins left 11 games and 16 pairs, below the 15-game minimum for reporting estimates.

[Four blocks](outputs/city_blocks.csv) · [Twelve half hours](outputs/city_half_hours.csv) · [Matched endpoints](outputs/city_endpoints.csv) · [Code](analysis/audit_city_blocks.py) · [Tests](analysis/test_city_blocks.py)

</details>

### What if the top tens shared nothing?

**The national topics often appeared further down İstanbul’s list.** On 15 April at 23:16 in İstanbul and 23:17:34 nationally, the two top tens shared no name. Of Türkiye’s ten topics, nine appeared below rank ten in İstanbul. The match label ranked 2nd nationally and 49th locally. Only one of İstanbul’s top ten appeared anywhere in the 48 national entries.

A reviewer flagged these cases after seeing the [evening contrast](#did-the-city-gap-widen-more-on-match-evenings). I recorded the [raw-list checks](https://github.com/selimergincan/dsa210-course-project/blob/04e062e42b374691b72636248259e713ed0e06b4/analysis/zero_overlap_plan.md) before running them. This is a post hoc diagnostic. The original estimate and coverage rule stay fixed.

**How many?** In the 20-game sample, 31 of 117 valid post-kickoff İstanbul pairs had zero overlap, across 14 games. Before kickoff there were 6 such pairs out of 116, all on 3 January. The counts here use each match bin once, before matching it to one or two comparison evenings. On 9 February and 28 May, both comparison dates, the top tens had no common name in any of the twelve bins.

| Direction in the 31 post-kickoff pairs | Topic observations | Found below tenth on the other list | With both lists cut to the shorter length |
|---|---:|---:|---:|
| Türkiye to İstanbul | 305 | 237 | 235 |
| İstanbul to Türkiye | 310 | 19 | 19 |

I counted distinct nonempty normalized names within each top ten. Five national lists contributed nine names each. A name can recur across snapshots. Every İstanbul list had 50 entries and contained at least five national top-ten names further down. The national lists had 44–50 entries. The last column checks whether unequal list lengths explain the asymmetry.

**Were the same lists repeated?** Each of the 31 İstanbul top tens differed in membership from at least one immediately adjacent valid half hour. Of 62 possible comparisons with the previous or following bin, 48 were available and all 48 changed. I never crossed a missing bin or the end of the six-hour window. The two records in each pair were 93 to 516 seconds apart. These observations rule out an unchanged list across the observed transitions. They cannot tell us when the source refreshed or whether collection issues contributed. I used `as_of` for pairing and did not infer freshness from `created_at`.

**What was visible?** In 12 of the 31 pairs, İstanbul listed the selected match label below tenth. None of the 31 local top tens contained the literal string `fenerbahçe` or `fenerbahce` after normalization, compared with 7 of the other 86. Abbreviations, player names and other football references can still appear. The strings cannot establish what people discussed.

**How much do the zeros contribute?** The 32 date pairs have 367 usable matched positions. One position compares the same half hour across two evenings and can reuse a match bin. In 82 positions at least one evening had no shared top-ten name. They contribute **+10.618 points**. The 285 positions with overlap on both dates contribute **+16.185 points**. Together they give +26.803 points, or **+26.80** at the precision used above. For each contribution I kept the original phase, date and game weights and set the other positions’ contributions to zero without rescaling. Both terms use the same 20 games.

Removing those 82 positions and requiring four bins per phase leaves 22 date pairs covering just 14 games. That falls below the [15-game minimum](analysis/city_evening_plan.md), so I report only coverage for the deletion check. The split above describes influence without discarding outcomes.

[Counts and timestamps](outputs/zero_overlap_lists.csv) · [Summary](outputs/zero_overlap_summary.csv) · [Contributions per game](outputs/zero_overlap_parts.csv) · [Code](analysis/audit_zero_overlap.py) · [Tests](analysis/test_zero_overlap.py)

In the ledger, `previous` and `following` are blank when no adjacent valid pair is available. A zero label rank means absence from the returned list. The summary counts each national and local timestamp pair once per side and phase, including on reused comparison dates. The contribution table retains both comparisons where available.

## Timing check

The original comparison pairs the city with one national snapshot. As an exploratory diagnostic, we went back to the national archives. For **every valid city record** we took the nearest national observations strictly before and after it. Each had to be in the original half hour, within ten minutes of the city observation and at least ten entries long. One of these can be the original national observation. The two records therefore provide context rather than independent replication.

| Top-ten mismatches | Both national observations agree with the original national status | At least one differs | No usable pair | Total |
|---|---:|---:|---:|---:|
| Before kickoff | 33 | 0 | 17 | 50 |
| From kickoff | 66 | 16 | 18 | 100 |
| From kickoff, İstanbul subset | 38 | 4 | 11 | 53 |

The national label was in the top ten in every original post-kickoff mismatch. Seeing it on both sides of the local timestamp is consistent with a persistent difference at the sampled times. The label could have briefly left the top ten in between. Different observations cannot identify the cause of a mismatch. The check keeps the local record fixed and does not measure local transitions. We retained every original pair for the main estimate, including those without two neighbors.

<details>
<summary>Trace the timing records</summary>

The [per-pair export](outputs/timing_brackets.csv) joins to [paired windows](outputs/paired_windows.csv) by fixture, city, phase and bin. Empty offsets indicate unavailable comparisons. The [script](analysis/audit_timing.py) also builds the explorer's timing display. Its status always refers to the original top ten.

</details>

### What if we move the sampling time?

With the same city slots, **estimates ranged from +1.49 to +3.41 points**. The original midpoint (+3.39) was near the high end. Giving each of the 1,800 target seconds equal weight, the median was **+1.61**. Only 40 target seconds gave an estimate at least as large as the original. Adjacent seconds often select identical records. These counts describe the clock rule. The primary 95% interval still includes zero.

[Try the clock](https://selimergincan.github.io/dsa210-course-project/#clock-check) · [Exploratory plan saved before this sweep](https://github.com/selimergincan/dsa210-course-project/blob/435dd9c975e841074c9b8d5e8dace94ac9918ffe/analysis/clock_plan.md) · [All 1,800 targets](outputs/clock_sweep.csv)

| Target within every half hour | Same 2,903 slots, points | Reapply coverage, points | Pairs after reapplying coverage |
|---|---:|---:|---:|
| 05:00 | +1.49 | +1.38 | 2,795 |
| 15:00, original | +3.39 | +3.39 | 2,903 |
| 25:00 | +1.61 | +1.16 | 2,779 |

Both clocks use one national observation shared across cities. Each local observation must be nearest to that national observation in the same half hour, at most ten minutes away. The first rule keeps all originally valid cities in each half hour. The second allows the set to change and reapplies the original minimum of four bins per phase and eight cities per game. All 21 games remained eligible with 244 to 252 game–city combinations. With changing coverage estimates ranged from +0.67 to +3.44 points.

<details>
<summary>How the sweep works and why the estimate can still turn negative</summary>

The [snapshot ledger](outputs/clock_snapshots.csv) gives the time in seconds from the bin's start, the returned length and the first rank of the label, blank if absent. The raw run reads 9,750 records. The [offline code](analysis/audit_clock.py) reconstructs the original timestamps and top-ten classifications, including exclusions, for all 3,024 slots. It checks the midpoint against the original rates.

For each target from 0 to 1,799 seconds, use the nearest eligible national time, breaking ties earlier. For the fixed slots, national times must have a valid nearest match for **every** originally included city. For changing coverage, select the national time first, then check eligibility. Ordered times *a* and *b* switch at the first integer strictly above (*a* + *b*) / 2. The code updates the affected games only at these switches. Most adjacent targets therefore select the same records. They are far from 1,800 independent replications.

**What if we picked a different target for every bin after seeing the outcome?** Among 250 nonempty half hours, 177 allowed more than one national anchor while keeping the original city slots. In 89 of 2,903 slots the mismatch status could flip, 39 before and 50 from kickoff. A choice for one city can constrain the others.

Within each half hour I scored every feasible shared anchor at the original weights. A mismatch contributes 100 / (21 × 12 × valid bins for that game, city and phase) points, negative before kickoff and positive afterwards. Summing the smallest contribution from each half hour gives **−1.10 points**. Summing the largest gives **+4.86**. These extremes deliberately use outcomes to choose records. They bound this fixed-slot exercise only. Neither is an alternative estimate of the primary result.

[Choices and signed contributions](outputs/clock_bins.csv) · [Tests](analysis/test_clock.py)

</details>

## Moving the rank cutoff

We added a [cutoff profile](outputs/cutoff_profile.csv) after examining the full-list and city results. At each rank from 1 through 33, both lists stop at that rank. All 2,903 pairs remain eligible. For each city we average the 21 within-match changes, then average the included cities. This gives the same weights as averaging cities first because all cities qualified in every match. The browser computes these curves from ranks and checks them against the Python export in the test suite.

Across all cities, changes ranged from +1.83 points at rank 15 to +7.08 at rank 1. Excluding İstanbul, rank 9 gave −0.60 and rank 10 gave +0.32. No other single omission yielded a negative estimate at any shared fixed cutoff. These nested comparisons share observations and have no simultaneous confidence band. The estimates say nothing about a common cutoff above 33, where keeping every pair becomes impossible.

## Rebuild

**Offline.** The [short commands](README.md#reproduce) use Python’s standard library. The [runner](analysis/reproduce.py) checks four saved fingerprints and reproduces 26 outputs from the published tables and [ranks](docs/data.js). The [rank audit](analysis/audit_headline.py) checks all 3,024 slots, including exclusions. It links the 100 headline pairs to times and ranks. Checking the ranks against the original lists requires the full run.

**Full verification.** From the repository root, use Python 3.13 and Node.js. The downloader checks each archive against its [catalogue](data/dataverse_manifest.csv) size and MD5. If Harvard returns a maintenance page or HTTP 429, use the offline checks and consult [Dataverse status](https://support.dataverse.harvard.edu/status) before retrying. Skip the first command if all 78 archives are already in `data/raw/`.

```bash
python analysis/download_data.py
python analysis/reproduce.py --raw
python extension/study.py --raw
```

<details>
<summary>Individual rebuild steps for inspecting or updating outputs</summary>

These commands write to the working copy. The full verification command above works in temporary storage.

```bash
python analysis/verify_data.py
python pilot/audit_pairing.py data/raw
python -m unittest discover -s analysis
python analysis/preflight_coverage.py
python analysis/run_analysis.py
python analysis/summarize_visibility.py
python analysis/audit_equal_depth.py
python analysis/build_explorer_data.py
python analysis/audit_depth_contrasts.py
python analysis/audit_cities.py
python analysis/audit_headline.py
python analysis/audit_timing.py
python analysis/audit_transitions.py
python analysis/audit_primary.py
python analysis/prepare_pilot_blind_audit.py
node analysis/audit_label_source_timing.cjs
python analysis/audit_context.py
python analysis/audit_followup.py
python analysis/audit_evenings.py
python analysis/audit_city_evenings.py
python analysis/audit_zero_overlap.py
python analysis/audit_clock.py
python analysis/audit_city_blocks.py
python analysis/audit_visibility_parts.py
python analysis/build_clock_data.py
python analysis/audit_recovery.py
python analysis/audit_fixture_names.py
python analysis/audit_pilot_labels.py
```

</details>

<details>
<summary>Refresh the calendar, test the site or regenerate the figures</summary>

To refresh the contextual basketball calendar, run `python analysis/check_euroleague_calendar.py` with an internet connection. The source-timing script rechecks selected records with the alternative labels. It does not re-fetch news articles.

The [explorer export](analysis/build_explorer_data.py) reads ranks from the paired archive timestamps and checks the outcomes and weighted rates against the analysis CSVs. The optional [browser checks](analysis/check_explorer.cjs) use Node.js, Playwright and Chrome. With Chrome installed, run `npm install --no-save --package-lock=false playwright@1.62.1` once if Playwright is missing, then `node analysis/check_explorer.cjs` from the project root. Append `--preview` to regenerate the seven GitHub screenshots, `--evening-preview` for the evening profile, `--names-preview` for the naming and next-interval graphics or `--rank-preview` for the rank-11 comparison alone. Set `BROWSER_CHANNEL=msedge` to use Edge instead. To test the [published site](https://selimergincan.github.io/dsa210-course-project/) instead of the offline copy, set the environment variable `EXPLORER_URL` to `https://selimergincan.github.io/dsa210-course-project/` before running the same check. It also checks for HTTP errors and assets requested outside the project directory. [Artwork and font credits](docs/assets/credits.md)

</details>

<details>
<summary>Check one match by hand · Antalyaspor–Fenerbahçe, 3 January</summary>

Filter the [paired records](outputs/paired_windows.csv) to fixture `234850`. Read bins 1–6 in order within each phase. Each digit shows whether `#ANTvFB` appeared in the top ten (1 for present, 0 for absent). Compare each city's digits with Türkiye's in the same column.

| List | Before | From kickoff | Mismatches before → from kickoff |
|---|---|---|---|
| Türkiye | `000000` | `111111` | Reference |
| İstanbul | `001100` | `000000` | 2 → 6 |
| Eskişehir, Gaziantep, İzmir, Kayseri and Konya | `000000` | `011111` | 0 → 1 each |
| Other six cities | `000000` | `111111` | 0 → 0 each |

Here every city contributed six pairs per phase. The game therefore went from 2/72 to (6 + 5)/72, a change of **+12.50 percentage points**. When a city has missing intervals, calculate the two rates for each city before averaging. [Independent raw-record check](outputs/primary_audit.json) · [Pre-analysis file fingerprints](outputs/pre_analysis_versions.json)

</details>

The browser suite checks all 12,096 city–interval classifications (21 matches × 12 cities × 12 slots × 4 display settings). It compares the 12-city rates at each setting and all city exclusions with the Python tables. It also exercises keyboard navigation, both languages, 20 viewport widths and offline assets. The [uncertainty plot](docs/intervals.js) uses the original spelling throughout. Its three estimates and six endpoints come from the same analysis as the [interval table](outputs/depth_contrasts.csv). The tests also check all 1,800 time targets in both series, the 12 half hours and the four 90-minute blocks against the CSVs. The site reads only the exported observations and local assets. The images in the README capture its original spelling setting.

**Verification on 1 January 2027.** All 126 main tests and 15 extension tests passed. The four design fingerprints matched. The main runner verified 78 previously downloaded archives and regenerated 66 files, including the sampling sweep, visibility contributions, evening profiles and matched endpoints. All matched after normalizing line endings. This count excludes the separate online EuroLeague screen, manual responses, frozen records and screenshots.

The [league extension](extension/README.md#reproduce) also matched the 199 TFF fixtures and the archived national and city ranks. Use the 1,745 rows of [rank flags](extension/neighbours.csv) and the city timestamps to reproduce the [two post hoc checks](extension/context.csv) offline. The full run verifies the flags against the names on the lists. A fresh download of one archive returned HTTP 429 during this check.
