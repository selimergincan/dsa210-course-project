# Fenerbahçe beyond the top ten

Selim Ergincan · DSA 210 · Sabancı University · January–June 2023

**Fourth in Türkiye, eleventh in İstanbul.** On 15 April, the Fenerbahçe–Ankaragücü hashtag missed İstanbul’s Twitter top ten by a single place.

How often did city and national trends disagree around kickoff, and how much depended on where I stopped reading? I tracked one label per game across **21 Fenerbahçe matches and 12 cities** in the [#Seçim2023 archive](https://doi.org/10.7910/DVN/QJA1ZW).

Top-ten disagreement rose by an estimated **3.39 percentage points** on average after kickoff, though a small decline is also plausible. In [100 of 1,456 comparisons](outputs/headline_pairs.csv) after kickoff, only Türkiye’s top ten contained the label. **In 56 of those 100, the city listed it further down.**

[Results](#results) · [City check](#city-check) · [Explorer](#explorer) · [Türkçe](PROJE_PROTOKOLU.md) · [Methods and evidence](EVIDENCE.md)

![At 21:10 Türkiye ranked #FBvANK fourth. About two minutes earlier İstanbul ranked it eleventh. The top-ten mismatch rate rose in İstanbul and fell across the 12 cities on average.](outputs/matchday.png)

The blue band marks the top ten. Each half hour contributes one pair of snapshots when both qualify. Nearby symbols are spaced slightly apart to keep both visible. A **mismatch** means just one list contains the label at the chosen depth.

That day, İstanbul’s mismatches rose from **2 of 6** half hours to **4 of 6**. Looking at the full lists, all 12 intervals agreed. İstanbul was the only city where top-ten disagreement rose that day. The average across all cities fell from 22.50% to 9.72%.

**How typical was 11th place?** Only five of the 100 missed by one spot. City ranks 11–20 account for 18 cases, deeper ranks for 38. The other 44 city lists ended without the label. [Follow the same 100 pairs](EVIDENCE.md#where-were-the-56)

![Reading to rank 20 brings the 15 April label into both lists, but brings the 6 April label into Türkiye’s list alone. Across 1,456 pairs, 18 mismatches disappear and nine appear.](outputs/rank-eleven.png)

All 18 resolved pairs came from **İstanbul across 11 matches**. The nine new mismatches shared **one national snapshot** paired with nine cities. [How 100 became 91](EVIDENCE.md#how-did-100-become-91)

## Why this study

I play football. In my [pilot review](outputs/selim_pilot_responses.csv), “Sivas” alone told me too little. Even knowing both teams leaves a problem. Sivasspor hosted Fenerbahçe in the league on 29 April and again in the cup on 3 May. The [fixture calendar](data/fixtures_2023_h1.csv) tells the games apart. The five May games were used to develop the method and stayed out of the main analysis.

I checked each match for the other 20 games’ labels. On 4 June, the national list ranked the derby label `#GSvFB` first and January’s reverse fixture label `#FBvGS` 27th. [See where both appeared](outputs/calendar_label_audit.csv)

[Najafi and colleagues, Fig. 6](https://www.nature.com/articles/s41598-024-58006-w#Fig6) already found distinctive trends in İstanbul. My question concerns **where the same match label sits on two lists around kickoff**. I chose matches from the calendar, kept three whose labels never appeared in the paired lists, and changed the cutoff on the very same observations. [Comparison with 18 studies](PROJE_PROTOKOLU.md)

## Results

I compared the three hours before kickoff with the three hours starting at kickoff. In each row, the 95% interval for the change includes zero.

| Entries examined | Before | From kickoff | Change in percentage points | 95% interval |
|---|---:|---:|---:|---:|
| **Top 10** · primary | 3.37% | 6.77% | **+3.39** | −0.77 to +8.06 |
| Full returned lists | 6.87% | 3.60% | −3.27 | −7.65 to +0.69 |
| Stop both at the shorter length · exploratory | 4.01% | 3.66% | −0.34 | −2.42 to +2.10 |

Each row uses the same **2,903 valid comparisons**. Pooling all post-kickoff pairs gives 100/1,456 = 6.87% at the top ten. Averaging cities equally within each match, then weighting matches equally, gives **6.77%**. Changes use unrounded rates. We resampled whole matches to estimate uncertainty.

**How far apart are the two estimates?** Subtracting the full-list change from the top-ten change within each match gives an average gap of **+6.66 points** (95% interval +0.58 to +13.66). This exploratory comparison measures how much the answer depends on list depth. The interval has no adjustment for multiple comparisons. [Paired calculation](EVIDENCE.md#what-changes-when-list-depth-changes)

**Does the label matter?** Using pre-match alternatives for two fixtures changes which pairs qualify. The share falls from 56/100 to 45/99. The average change in disagreement moves much less, from +3.39 to +3.33 percentage points. [Check the four label rules](EVIDENCE.md#does-the-headline-depend-on-the-label)

**How much does list length matter?** In 1,962 pairs, the lists differed in length. Before the Gaziantep match, `#GFKvFB` ranked 50th nationally. Adana returned 49 entries. At 49 on each side, the mismatch disappears. Across the study, most of the full-list decline disappears when we make this adjustment. [Paired depth comparisons](outputs/depth_contrasts.csv)

<details>
<summary>See all 21 matches and why the denominator matters</summary>

**How much does one game contribute to the 56?** The 19 January match against Rizespor supplied 25 of the 100 mismatches, including 19 labels below tenth place locally. Without that match the fraction is 37/75 (49.3%). The 56/100 describes these pooled pairs. It does not imply a majority in a typical game. [Counts for each match](outputs/headline_by_fixture.csv)

![Before and after rates for each match. For six matches the top-ten rate rose and the full-list rate fell.](outputs/phase_disagreement.svg)

At the top ten, disagreement rose in 13 matches, fell in four and stayed unchanged in four. Only six matches showed both a top-ten rise and a full-list decline. The median match changed by +2.08 points at the top ten and 0.00 on the full lists. The full-list average of −3.27 points therefore deserves some context. The largest decline alone was −30.56 points against Gaziantep. [All match changes](outputs/depth_by_fixture.csv)

The match label reached at least one top ten much more often after kickoff. Among just those visible pairs, the raw fraction of mismatches **fell** from 50/271 (18.5%) to 100/1,122 (8.9%). The main question counts every valid pair, including those where both lists lacked the label. [Counts and denominators](outputs/visibility_by_depth_phase.csv)

</details>

## City check

**İstanbul accounted for 53 of the 100 mismatches after kickoff.** Leaving it out reduces the estimated rise from +3.39 to +0.32 points. Leaving out any other single city gives +3.41 to +4.08 points. We tried every city after seeing the data and kept all 12 in the primary analysis.

![City bars split mismatches into labels below tenth place and labels absent from the archived city list. In İstanbul, 25 were below tenth and 28 were absent.](outputs/city-check.png)

**İstanbul differed even on other topics.** After removing the match label, we compared the first nine distinct names remaining on each list. After kickoff, İstanbul shared an average of 3.06 names with Türkiye, compared with 8.15 for the other 11 cities. Some names may still relate to football. These rankings cannot tell us which city reacted first, where supporters live or whether kickoff caused the change. [City checks and limitations](EVIDENCE.md#how-much-does-one-city-matter)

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
