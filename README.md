# Fenerbahçe beyond the top ten

Selim Ergincan · DSA 210 · Sabancı University · January–June 2023

**[Open the interactive study · Etkileşimli siteyi aç →](https://selimergincan.github.io/dsa210-course-project/)**

**Fourth in Türkiye, eleventh in İstanbul.** About 40 minutes into Fenerbahçe–Ankaragücü on 15 April, `#FBvANK` missed İstanbul’s Twitter top ten by one place. When a match label made Türkiye’s top ten but missed a city’s, where did it go?

I tracked one label per game across **21 matches and 12 cities** in the course’s [#Seçim2023 archive](https://doi.org/10.7910/DVN/QJA1ZW). In the three hours from kickoff, [100 of 1,456 national–city pairs](outputs/headline_pairs.csv) fit that pattern. I read further down **those same 100 city lists**. **56 ranked the label below tenth and 44 did not list it.** The 56 represent 3.85% of all 1,456 pairs.

**Did the two top tens disagree more often after kickoff?** Here I counted both directions, including cases where only the city listed the label. Compared with the previous three hours, the average change was **+3.39 percentage points** with equal weight per city and match. The 95% interval spans −0.77 to +8.06 points. A small decline is plausible too.

[Results](#results) · [City check](#city-check) · [Explorer](#explorer) · [Türkçe](PROJE_PROTOKOLU.md) · [Methods and evidence](EVIDENCE.md)

![At 21:10 Türkiye ranked #FBvANK fourth. About two minutes earlier İstanbul ranked it eleventh. The top-ten mismatch rate rose in İstanbul and fell across the 12 cities on average.](outputs/matchday.png)

The blue band marks the top ten. İstanbul accounted for 53 of the 100 mismatches from kickoff. On 15 April, its count rose from **2 of 6** half hours to **4 of 6**. Across all 12 cities the rate fell from 22.50% to 9.72% that day.

## What did the city list actually show?

At 19:11 on 19 March, İstanbul’s list lacked `#ALYvFB` but ranked **Alanyaspor - Fenerbahçe** 19th. I checked the two team names together, home team first, for every game.

![Of 100 local top-ten misses, 56 listed the label lower down. Seven of the remaining 44 listed the two teams together. In the 19 March example the hashtag was sixth nationally and absent locally, while the fixture name was 18th and 19th.](outputs/label-check.png)

I found the fixture name in [7 of the 44 lists](outputs/fixture_name_pairs.csv) without the original label. All seven came from just two games. Adding the name left the same 100 post-kickoff top-ten mismatches. Before kickoff, two pairs went from neither list to city only, bringing the estimated increase to **+3.26 points**. This [exploratory check](EVIDENCE.md#what-if-we-also-look-for-the-fixture-name) shows why we can describe the visibility of a label, but cannot tell how much a city discussed the match.

<details>
<summary>Why does reading ten more entries create nine new mismatches?</summary>

![Reading to rank 20 brings the 15 April label into both lists, but brings the 6 April label into Türkiye’s list alone. Across 1,456 pairs, 18 mismatches disappear and nine appear.](outputs/rank-eleven.png)

All 18 resolved pairs came from **İstanbul across 11 matches**. The nine new mismatches shared **one national snapshot** paired with nine cities. [How 100 became 91](EVIDENCE.md#how-did-100-become-91)

</details>

## Why this study

I play football. In my [pilot review](outputs/selim_pilot_responses.csv), “Sivas” alone told me too little. Even knowing both teams leaves a problem. Sivasspor hosted Fenerbahçe in the league on 29 April and again in the cup on 3 May. The [fixture calendar](data/fixtures_2023_h1.csv) tells the games apart. I used the five May games to develop the pairing rule and [kept them out of the main analysis](EVIDENCE.md#fixtures-pilot-and-analysis).

The tag `#SVSvFB` appears in the dictionaries for both Sivas games. Even the order of teams can mislead. On 4 June, Türkiye ranked `#GSvFB` first and January’s reverse fixture tag `#FBvGS` 27th. [Check for shared labels](EVIDENCE.md#can-a-label-appear-during-another-match)

[Najafi and colleagues, Fig. 6](https://www.nature.com/articles/s41598-024-58006-w#Fig6) documented İstanbul’s distinctive trends in this archive. [Van Horn and colleagues, pp. 9–10](https://dhq-static.digitalhumanities.org/pdf/000271.pdf#page=9) suggested that a national trend might already rank 11th or lower in a city. Their US lists stopped at ten.

The football calendar tells me when to look, even for the [three matches whose labels never appeared](EVIDENCE.md#what-was-in-the-three-windows-with-no-label-hit). The longer lists let me measure how far below tenth the label was in the very same city snapshot. Of the 56 lower ranks, **only 5 were exactly 11th**, like the opening example. Another 13 were 12th to 20th, and 38 were below 20th. [All 100 ranks and absences](EVIDENCE.md#where-were-the-56) · [Comparison with 18 studies](PROJE_PROTOKOLU.md)

## Results

I paired each city’s list with Türkiye’s in the same half hour, at most ten minutes apart. The same **2,903 valid pairs** appear in each row. All three 95% intervals for the change include zero.

| Entries examined | Before | From kickoff | Change in percentage points | 95% interval |
|---|---:|---:|---:|---:|
| **Top 10** · primary | 3.37% | 6.77% | **+3.39** | −0.77 to +8.06 |
| Full returned lists | 6.87% | 3.60% | −3.27 | −7.65 to +0.69 |
| Stop both at the shorter length · exploratory | 4.01% | 3.66% | −0.34 | −2.42 to +2.10 |

Pooling pairs gives 50/1,447 before and 100/1,456 from kickoff, a rise of 3.41 points. The table gives each city equal weight within a match, then each match equal weight. We calculate changes before rounding and resample whole matches for the intervals.

**How sensitive is 56/100?** The share below tenth ranges from **42% to 56%** across [four single-label rules](EVIDENCE.md#does-the-headline-depend-on-the-label). Rizespor and Konyaspor alone contributed 30 of the 56 lower ranks. The fraction depends on which words and matches we count.

<details>
<summary>Why unequal list lengths matter</summary>

In 1,962 pairs the lists differed in length. Before the Gaziantep match, `#GFKvFB` ranked 50th nationally. Adana returned 49 entries. At 49 on each side, the mismatch disappears. Across the study, most of the full-list decline disappears when we make this adjustment.

Subtracting the full-list change from the top-ten change within each match gives a mean gap of **+6.66 points** (95% interval +0.58 to +13.66). Stopping both lists at the shorter length reduces the gap to **+3.74** (−0.91 to +9.15). These exploratory intervals have no adjustment for multiple comparisons. [Paired calculation](EVIDENCE.md#what-changes-when-list-depth-changes) · [Table](outputs/depth_contrasts.csv)

</details>

<details>
<summary>See all 21 matches and why the denominator matters</summary>

**What if we replace two labels?** Using the pre-match hashtag `#FBvKNY` for Konyaspor and the fixture name for Kayserispor on 4 March changes which pairs qualify. The fraction falls from 56/100 to 45/99, while the estimated change in disagreement moves from +3.39 to +3.33 points.

**How much do individual games contribute to the 56?** Weighting each of the 16 matches with a mismatch equally gives 53.1%, compared with 56% when pooling the pairs. Eight of the 16 matches had a majority below tenth. Rizespor and Konyaspor supplied 19 and 11 of the 56 lower ranks. Omitting both leaves 26/63 (41.3%). I chose these two after counting their contributions. [Counts for each match](outputs/headline_by_fixture.csv) · [Weighting and single-match exclusions](EVIDENCE.md#where-were-the-56)

![Before and after rates for each match. For six matches the top-ten rate rose and the full-list rate fell.](outputs/phase_disagreement.svg)

At the top ten, disagreement rose in 13 matches, fell in four and stayed unchanged in four. Only six matches showed both a top-ten rise and a full-list decline. The median match changed by +2.08 points at the top ten and 0.00 on the full lists. The full-list average of −3.27 points therefore deserves some context. The largest decline alone was −30.56 points against Gaziantep. [All match changes](outputs/depth_by_fixture.csv)

The match label reached at least one top ten much more often after kickoff. Among just those visible pairs, the raw fraction of mismatches **fell** from 50/271 (18.5%) to 100/1,122 (8.9%). The main question counts every valid pair, including those where both lists lacked the label. [Counts and denominators](outputs/visibility_by_depth_phase.csv)

**Can the denominator alone reverse the result?** Yes. In an [exploratory comparison of the same 119 match–city combinations](EVIDENCE.md#same-matches-and-cities-different-denominators), disagreement rose from 9.22% to 13.36% across all valid pairs. Counting only pairs where at least one top ten showed the label, it fell from 27.08% to 14.12%. Both calculations cover the same 11 matches with identical weights.

</details>

## City check

**İstanbul accounted for 53 of the 100 mismatches after kickoff.** Leaving it out reduces the estimated rise from +3.39 to +0.32 points. Leaving out any other single city gives +3.41 to +4.08 points. We tried every city after seeing the data and kept all 12 in the primary analysis.

![City bars split mismatches into labels below tenth place and labels absent from the archived city list. In İstanbul, 25 were below tenth and 28 were absent.](outputs/city-check.png)

**Why 53/121 and 53/93?** Of 121 valid İstanbul pairs, 93 contained the label in Türkiye’s top ten. Within these 93, İstanbul missed the match label 57.0% of the time and neighbouring national names 52.7% of the time. In the other 11 cities pooled, those figures were 4.6% (47/1,029) and 3.8%. The broader city gap makes a football-specific explanation hard to defend. Some nearby names may also concern football. [See the same comparison at 71 shared timestamps](EVIDENCE.md#did-the-city-also-miss-nearby-names)

<details>
<summary>Does the result depend on choosing exactly ten entries?</summary>

Every list had at least 33 entries. With all 12 cities, the estimated change was positive at every fixed cutoff from 1 to 33. Only the omission of İstanbul produced any negative estimates, at ranks 7–9 and 14–15. The estimates reuse the same observations. This exploratory check cannot establish 33 independent effects.

![The blue line stays above zero at every shared cutoff. The dashed line for the other 11 cities dips below zero near ranks 8 and 15.](outputs/cutoffs.png)

In the explorer, choose a city under **Cities** and move the slider. [All 33 cutoffs and 12 city exclusions](outputs/cutoff_profile.csv)

</details>

<details>
<summary>Could a few minutes between snapshots explain the mismatch?</summary>

In the opening example on 15 April, we have a national observation after the İstanbul snapshot but no qualifying one before it. Later in the same match we can check both sides.

| 15 April · local time | List | Was #FBvANK in the top ten? |
|---|---|---|
| 22:07:01 | Türkiye | Yes |
| **22:11:40** | **İstanbul** | **No** |
| 22:14:46 | Türkiye | Yes |

For 66 of the 100 post-kickoff mismatches, the national label was in the top ten both before and after the city snapshot. In 16 it was missing from at least one of those two lists. In 18 we lacked a usable pair. We cannot see what happened between snapshots. [Timing check](EVIDENCE.md#timing-check)

</details>

## Explorer

[Launch the explorer](https://selimergincan.github.io/dsa210-course-project/) and switch between **EN** and **TR** at the top. To use it offline, open `docs/index.html` from a local copy of the [site files](docs/).

- Select **See the example**, then **Show top 20**. Both lists now contain `#FBvANK`. Under **How can rank 11 flip the result?**, open 6 April at the top ten and repeat the same step.
- Select **100 top-ten misses** and choose **34+**. Open the 15 April example on the chart. İstanbul ranked the label 49th. Compare **Full lists** with **Equal length** to see what happens when Türkiye’s list ends at 48.
- Open **What else appeared in the 44 lists?** Choose İstanbul at 19:11:04 on 19 March to compare the hashtag with the fixture name at the same two times.
- In **Findings**, try the İstanbulspor spelling check. Then select a city in the bar chart to omit it. The city check always uses the original top ten.

## Reproduce

From the repository root, use Python 3.13 to verify four saved files, check all 3,024 time slots and rebuild 11 outputs from the included ranks and tables. These checks run offline, require no extra packages and leave the published files untouched.

```bash
python -m unittest discover -s analysis
python analysis/reproduce.py
```

[Full rebuild from raw records and browser tests](EVIDENCE.md#rebuild) · [Frozen analysis plan](outputs/protocol_pre_analysis.md) · [File fingerprints](outputs/pre_analysis_versions.json) · [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)

I selected the football case and supplied the pilot judgments. I used ChatGPT for literature searches, programming, analysis checks, writing, the web interface and the [cover illustration](docs/assets/credits.md). Claude provided a second review of the calculations and interpretation.
