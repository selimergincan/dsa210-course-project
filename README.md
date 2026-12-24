# Fenerbahçe beyond the top ten

Selim Ergincan · DSA 210 · Sabancı University · January–June 2023

**Fourth in Türkiye, eleventh in İstanbul.** Was the match trending in both places? A glance at Twitter’s top ten gives one answer. One more line gives another.

I tracked one label per Fenerbahçe match across 21 games and 12 cities in the lab’s [#Seçim2023 archive](https://doi.org/10.7910/DVN/QJA1ZW). After kickoff, 100 comparisons showed the label in the national top ten alone. **In 56 of them, the city also listed it further down.** Across all valid pairs, the estimated rise in top-ten disagreement was **3.39 percentage points**, with a 95% interval spanning zero.

[Results](#results) · [City check](#city-check) · [Methods and evidence](EVIDENCE.md) · [Türkçe](PROJE_PROTOKOLU.md) · [Explorer](#explorer) · [Reproduce](#reproduce)

![At 21:10 Türkiye ranked #FBvANK fourth. About two minutes earlier İstanbul ranked it eleventh. The top-ten mismatch rate rose in İstanbul and fell across the 12 cities on average.](outputs/matchday.png)

On 15 April, Fenerbahçe played Ankaragücü. Each point above represents a half hour. The blue band marks the top ten. A **mismatch** occurs when just one list contains it at the chosen depth. In İstanbul, mismatches rose from **2/6 to 4/6**. Looking at both full lists, all 12 intervals agreed.

This example shows what a cutoff can hide. Only İstanbul recorded an increase that day. The average across all 12 cities **fell from 22.50% to 9.72%**.

## Results

How often did a city and Türkiye disagree in the three hours before kickoff compared with the three hours starting at kickoff?

| Entries examined | Before | From kickoff | Change in percentage points | 95% interval |
|---|---:|---:|---:|---:|
| **Top 10** · primary | 3.37% | 6.77% | **+3.39** | −0.77 to +8.06 |
| Full returned lists | 6.87% | 3.60% | −3.27 | −7.65 to +0.69 |
| Stop both at the shorter length · exploratory | 4.01% | 3.66% | −0.34 | −2.42 to +2.10 |

Each row uses the same **2,903 valid comparisons**. We averaged cities equally within each match, then weighted matches equally. Changes use unrounded rates. We resampled whole matches to estimate uncertainty. Each interval allows a change in either direction.

**How much does list length matter?** In 1,962 pairs, the lists differed in length. Before the Gaziantep match, `#GFKvFB` ranked 50th nationally. Adana returned 49 entries. At 49 on each side, the mismatch disappears. Across the study, most of the full-list decline disappears when we make this adjustment. [Paired depth comparisons](outputs/depth_contrasts.csv)

<details>
<summary>See all 21 matches and why the denominator matters</summary>

![Before and after rates for each match. For six matches the top-ten rate rose and the full-list rate fell.](outputs/phase_disagreement.svg)

At the top ten, disagreement rose in 13 matches, fell in four and stayed unchanged in four. Only six matches showed both a top-ten rise and a full-list decline. The median match changed by +2.08 points at the top ten and 0.00 on the full lists. The full-list average of −3.27 points therefore deserves some context. The largest decline alone was −30.56 points against Gaziantep. [All match changes](outputs/depth_by_fixture.csv)

The match label reached at least one top ten much more often after kickoff. Among just those visible pairs, the raw fraction of mismatches **fell** from 50/271 (18.5%) to 100/1,122 (8.9%). The main question counts every valid pair, including those where both lists lacked the label. [Counts and denominators](outputs/visibility_by_depth_phase.csv)

</details>

## City check

**İstanbul accounted for 53 of the 100 mismatches after kickoff.** Leaving it out reduces the estimated rise from +3.39 to +0.32 points. Leaving out any other single city gives +3.41 to +4.08 points. We tried every city after seeing the data and kept all 12 in the primary analysis.

![City bars split mismatches into labels below tenth place and labels absent from the archived city list. In İstanbul, 25 were below tenth and 28 were absent.](outputs/city-check.png)

The chart counts comparisons. Several cities can share one national observation. List timestamps also differ. These rankings cannot tell us which city reacted first, where supporters live or whether kickoff caused the change. [All 12 checks](outputs/city_influence.csv)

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

## Why this study

I play football. When I saw *Sivas* without a date, I could not identify a particular game. *Fenerbahçe – Sivasspor* was different. That distinction helps explain why I tracked a specific label for each game. [My pilot judgments](outputs/selim_pilot_responses.csv)

Earlier research compared [national and city trends](https://doi.org/10.1038/s41598-024-58006-w). Here the fixture calendar fixes the sample, including matches whose label never appeared. Following the same label in the same pair of snapshots lets us separate **ranking below a cutoff** from **absence in the archive**. [Related work and methods](EVIDENCE.md) · [18-study comparison](PROJE_PROTOKOLU.md)

## Explorer

You can read the study and inspect both charts here on GitHub. For the interactive version in English or Turkish, open `docs/index.html` from a local copy in a browser. All [site files](docs/) work offline.

- On **15 April**, switch to **Top 20**. Both lists now contain `#FBvANK` in the highlighted interval.
- Under **Findings**, open **How many matches followed both patterns?** Compare all 21 games on a common scale. Select a row to inspect the ranks in the current city.
- Try **#GFKvFB** with **Full lists** and **Equal length**. Inspect the two timestamps and list lengths.
- In **Findings**, try the İstanbulspor spelling check. Then select any city in the bar chart to omit it. The city check always uses the original top ten.

## Reproduce

The checks below run on the included ranks and tables with Python 3.13. They work offline and require no extra packages.

```bash
python -m unittest discover -s analysis
python analysis/audit_depth_contrasts.py
python analysis/audit_cities.py
```

[Full rebuild from raw records and browser tests](EVIDENCE.md#rebuild) · [Frozen analysis plan](outputs/protocol_pre_analysis.md) · [File fingerprints](outputs/pre_analysis_versions.json) · [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)

I selected the football case and supplied the pilot judgments. AI assisted with literature searches, programming, analysis checks, writing, the web interface and [cover illustration](docs/assets/credits.md).
