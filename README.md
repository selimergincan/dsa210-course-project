# Fenerbahçe beyond the top ten

Selim Ergincan · DSA 210 · Sabancı University · January–June 2023

**Fourth in Türkiye, eleventh in İstanbul.** On 15 April, the Fenerbahçe–Ankaragücü hashtag missed İstanbul’s Twitter top ten by a single place.

How often did just one of the two top tens show the match label in the three hours before kickoff and the three hours from kickoff? I tracked one label per game across **21 Fenerbahçe matches and 12 cities** using the course’s lab-provided [#Seçim2023 archive](https://doi.org/10.7910/DVN/QJA1ZW). A **mismatch** means only one list showed the selected label at the chosen depth. Fans could discuss the same match under other names.

**Across all games**, top-ten disagreement rose by an estimated **3.39 percentage points** on average. The 95% interval runs from −0.77 to +8.06 points, so a small decline is also plausible. The April match below went the other way across the 12 cities.

**Where did the lists diverge?** When the label made Türkiye’s top ten after kickoff, İstanbul’s top ten missed it in **53/93** comparisons (57.0%). The other 11 cities missed it in **47/1,029** (4.6%). This [exploratory split](#city-check) also appeared for nearby topics.

[Results](#results) · [City check](#city-check) · [Explorer](#explorer) · [Türkçe](PROJE_PROTOKOLU.md) · [Methods and evidence](EVIDENCE.md)

![At 21:10 Türkiye ranked #FBvANK fourth. About two minutes earlier İstanbul ranked it eleventh. The top-ten mismatch rate rose in İstanbul and fell across the 12 cities on average.](outputs/matchday.png)

The blue band marks the top ten. Each half hour contributes one pair of snapshots when both qualify. Nearby symbols are spaced slightly apart to keep both visible.

That day, İstanbul’s mismatches rose from **2 of 6** half hours to **4 of 6**. Looking at the full lists, all 12 intervals agreed. İstanbul was the only city where top-ten disagreement rose that day. The average across all cities fell from 22.50% to 9.72%.

**What did the city’s top ten leave out?** In the 1,456 comparisons from kickoff, the match label made Türkiye’s top ten alone [100 times](outputs/headline_pairs.csv). I followed those same pairs into the full city lists. The label ranked below tenth in **56** and was absent from the returned list in **44**. Only five ranked exactly 11th. Across four label rules, **42% to 56%** of the qualifying city lists showed the label below tenth. [Follow the same 100 pairs](EVIDENCE.md#where-were-the-56)

![Reading to rank 20 brings the 15 April label into both lists, but brings the 6 April label into Türkiye’s list alone. Across 1,456 pairs, 18 mismatches disappear and nine appear.](outputs/rank-eleven.png)

All 18 resolved pairs came from **İstanbul across 11 matches**. The nine new mismatches shared **one national snapshot** paired with nine cities. [How 100 became 91](EVIDENCE.md#how-did-100-become-91)

## Why this study

I play football. In my [pilot review](outputs/selim_pilot_responses.csv), “Sivas” alone told me too little. Even knowing both teams leaves a problem. Sivasspor hosted Fenerbahçe in the league on 29 April and again in the cup on 3 May. The [fixture calendar](data/fixtures_2023_h1.csv) tells the games apart. The five May games were used to develop the method and stayed out of the main analysis.

I checked each match for the other 20 games’ labels. On 4 June, the national list ranked the derby label `#GSvFB` first and January’s reverse fixture label `#FBvGS` 27th. [See where both appeared](outputs/calendar_label_audit.csv)

[Najafi and colleagues, Fig. 6](https://www.nature.com/articles/s41598-024-58006-w#Fig6) found distinctive trends in İstanbul. This project uses the football calendar to choose when to look and follows one label per match across the national and city lists. Changing the cutoff on the same pair shows whether a top-ten miss comes from a lower rank or absence from the returned list. Three scheduled matches whose labels never appeared in the paired lists still contribute to the main comparison. [Comparison with 18 studies](PROJE_PROTOKOLU.md)

## Results

I compared the three hours before kickoff with the three hours starting at kickoff. In each row, the 95% interval for the change includes zero.

| Entries examined | Before | From kickoff | Change in percentage points | 95% interval |
|---|---:|---:|---:|---:|
| **Top 10** · primary | 3.37% | 6.77% | **+3.39** | −0.77 to +8.06 |
| Full returned lists | 6.87% | 3.60% | −3.27 | −7.65 to +0.69 |
| Stop both at the shorter length · exploratory | 4.01% | 3.66% | −0.34 | −2.42 to +2.10 |

Each row uses the same **2,903 valid comparisons**. Pooling all post-kickoff pairs gives 100/1,456 = 6.87% at the top ten. Averaging cities equally within each match, then weighting matches equally, gives **6.77%**. Changes use unrounded rates. We resampled whole matches to estimate uncertainty.

**How much of the gap reflects unequal list lengths?** Subtracting the full-list change from the top-ten change within each match gives a mean gap of **+6.66 points** (95% interval +0.58 to +13.66). Stopping both lists at the shorter length reduces the gap to **+3.74** (−0.91 to +9.15). That interval includes zero. These exploratory intervals have no adjustment for multiple comparisons. [Paired calculation](EVIDENCE.md#what-changes-when-list-depth-changes)

**Does the label matter?** Using pre-match alternatives for two fixtures changes which pairs qualify. The share of those pairs where the city listed the label below tenth falls from 56/100 to 45/99. The estimated change in disagreement goes from +3.39 to +3.33 percentage points. [Check the four label rules](EVIDENCE.md#does-the-headline-depend-on-the-label)

**How much does list length matter?** In 1,962 pairs, the lists differed in length. Before the Gaziantep match, `#GFKvFB` ranked 50th nationally. Adana returned 49 entries. At 49 on each side, the mismatch disappears. Across the study, most of the full-list decline disappears when we make this adjustment. [Paired depth comparisons](outputs/depth_contrasts.csv)

<details>
<summary>See all 21 matches and why the denominator matters</summary>

**How much do individual games contribute to the 56?** Weighting each of the 16 matches with a mismatch equally gives 53.1%, compared with 56% when pooling the pairs. Eight of the 16 matches had a majority below tenth. Rizespor and Konyaspor supplied 19 and 11 of the 56 lower ranks. Omitting both leaves 26/63 (41.3%). I chose these two after counting their contributions. [Counts for each match](outputs/headline_by_fixture.csv) · [Weighting and single-match exclusions](EVIDENCE.md#where-were-the-56)

![Before and after rates for each match. For six matches the top-ten rate rose and the full-list rate fell.](outputs/phase_disagreement.svg)

At the top ten, disagreement rose in 13 matches, fell in four and stayed unchanged in four. Only six matches showed both a top-ten rise and a full-list decline. The median match changed by +2.08 points at the top ten and 0.00 on the full lists. The full-list average of −3.27 points therefore deserves some context. The largest decline alone was −30.56 points against Gaziantep. [All match changes](outputs/depth_by_fixture.csv)

The match label reached at least one top ten much more often after kickoff. Among just those visible pairs, the raw fraction of mismatches **fell** from 50/271 (18.5%) to 100/1,122 (8.9%). The main question counts every valid pair, including those where both lists lacked the label. [Counts and denominators](outputs/visibility_by_depth_phase.csv)

**Can the denominator alone reverse the result?** Yes. In an [exploratory comparison of the same 119 match–city combinations](EVIDENCE.md#same-matches-and-cities-different-denominators), disagreement rose from 9.22% to 13.36% across all valid pairs. Counting only pairs where at least one top ten showed the label, it fell from 27.08% to 14.12%. Both calculations cover the same 11 matches with identical weights.

</details>

## City check

**İstanbul accounted for 53 of the 100 mismatches after kickoff.** Leaving it out reduces the estimated rise from +3.39 to +0.32 points. Leaving out any other single city gives +3.41 to +4.08 points. We tried every city after seeing the data and kept all 12 in the primary analysis.

![City bars split mismatches into labels below tenth place and labels absent from the archived city list. In İstanbul, 25 were below tenth and 28 were absent.](outputs/city-check.png)

**Why 53/121 and 53/93?** Of 121 valid İstanbul pairs, 93 contained the label in Türkiye’s top ten. Within these 93, İstanbul missed the match label 57.0% of the time and neighbouring national names 52.7% of the time. The broader city gap makes a football-specific explanation hard to defend. Some nearby names may also concern football. [See the same comparison at 71 shared timestamps](EVIDENCE.md#did-the-city-also-miss-nearby-names)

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

The study and figures are readable here on GitHub. For the interactive version in English or Turkish, open `docs/index.html` from a local copy in a browser. All [site files](docs/) work offline.

- Select **See the example**, then **Show top 20**. Both lists now contain `#FBvANK`. Under **How can rank 11 flip the result?**, open 6 April at the top ten and repeat the same step.
- Select **All 100 pairs** and choose **34+**. Open the 15 April example on the chart. İstanbul ranked the label 49th. Compare **Full lists** with **Equal length** to see what happens when Türkiye’s list ends at 48.
- Under **Findings**, open **How many matches followed both patterns?** Compare all 21 games on a common scale. Select a row to inspect the ranks in the current city.
- Try **#GFKvFB** with **Full lists** and **Equal length**. Inspect the two timestamps and list lengths.
- In **Findings**, try the İstanbulspor spelling check. Then select any city in the bar chart to omit it. The city check always uses the original top ten.

## Reproduce

From the repository root, use Python 3.13 to verify four saved files, check all 3,024 time slots and rebuild eight outputs from the included ranks and tables. These checks run offline, require no extra packages and leave the published files untouched.

```bash
python -m unittest discover -s analysis
python analysis/reproduce.py
```

[Full rebuild from raw records and browser tests](EVIDENCE.md#rebuild) · [Frozen analysis plan](outputs/protocol_pre_analysis.md) · [File fingerprints](outputs/pre_analysis_versions.json) · [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)

I selected the football case and supplied the pilot judgments. AI assisted with literature searches, programming, analysis checks, writing, the web interface and [cover illustration](docs/assets/credits.md).
