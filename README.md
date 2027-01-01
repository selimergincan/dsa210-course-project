# Fenerbahçe beyond the top ten

Selim Ergincan · DSA 210 · Sabancı University · January–June 2023

**[Open the interactive study · Etkileşimli siteyi aç →](https://selimergincan.github.io/dsa210-course-project/)**

**Fourth in Türkiye, eleventh in İstanbul.** About 40 minutes into Fenerbahçe–Ankaragücü on 15 April, `#FBvANK` missed İstanbul’s Twitter top ten by one place. What would we learn by reading further down that city list, then checking the next half hour?

[Van Horn and colleagues](https://dhq-static.digitalhumanities.org/pdf/000271.pdf#page=9) suggested a national trend might sit just below a city’s top ten. Their US lists stopped at ten. I used the fixture calendar and longer lists from the course’s [#Seçim2023 archive](https://doi.org/10.7910/DVN/QJA1ZW) to track the same label across ranks and time.

**[Primary result](#results)** · I counted a mismatch when just one top ten included the label. Across 21 matches and 12 cities, the average mismatch rate changed by **+3.39 percentage points** between the three hours before kickoff and the three hours that followed (95% interval −0.77 to +8.06). The direction remains uncertain.

**What did the city list show?** From kickoff, all [100 mismatches across 1,456 pairs](outputs/headline_pairs.csv) went the same way. The label made Türkiye’s top ten but missed the city’s. **İstanbul accounted for 53 of the 100.** In the same city lists, I found the label below tenth in 56 and absent in 44. Those 56 represent 3.85% of all 1,456 pairs.

**What happened next?** In the next half hour the label made the city’s top ten in **6 of 40** eligible İstanbul cases and **36 of 45** elsewhere. This [exploratory follow-up](EVIDENCE.md#what-happened-in-the-next-half-hour) uses 85 pairs. Fourteen misses fell in the last interval and one lacked a valid next pair.

**Did İstanbul also stand out without Fenerbahçe?** Of [151 other league matches](#when-fenerbahçe-sits-out), 33 allowed a comparison **between cities in the three hours from kickoff**. When a match hashtag made Türkiye’s top ten, it missed the local top ten more often in İstanbul than elsewhere. [Neighbouring topics showed a similar gap](extension/README.md#was-the-gap-specific-to-match-hashtags). The +3.39 estimate applies only to the 21 Fenerbahçe matches.

[Next half hour](#one-snapshot-two-cities) · [City check and other evenings](#city-check) · [Explorer](#explorer) · [Türkçe](PROJE_PROTOKOLU.md) · [Methods and evidence](EVIDENCE.md)

![At 21:10 Türkiye ranked #FBvANK fourth. About two minutes earlier İstanbul ranked it eleventh. The top-ten mismatch rate rose in İstanbul and fell across the 12 cities on average.](outputs/matchday.png)

**One game, two directions.** The blue band marks the top ten. On 15 April, the two top tens disagreed in **2 of 6** half hours before kickoff and **4 of 6** from kickoff in İstanbul. The 12-city average fell from 22.50% to 9.72% that day. [Compare the 21 matches](#results)

## One snapshot, two cities

At 21:10 on 15 April, the national list paired with both İstanbul and İzmir. Neither city ranked `#FBvANK` in its top ten. In the next half hour, İstanbul still ranked the label 11th. İzmir moved it from 33rd to 2nd.

[![Next half hour after a local miss. İstanbul 6/40, other cities 36/45. On 15 April the national rank went from fourth to second while İstanbul stayed at 11 and İzmir went from 33 to 2.](outputs/followup.png)](https://selimergincan.github.io/dsa210-course-project/#followup)

Could different games explain the gap? I compared **11 national snapshots** where İstanbul and at least one other city both missed the label and had a valid next pair. Giving each snapshot equal weight, the next-interval rates were **18.2% and 73.4%**. These snapshots cover just seven matches. The difference held under [four label rules](EVIDENCE.md#what-happened-in-the-next-half-hour). We cannot tell how fast people reacted.

## When Fenerbahçe sits out

[Compare both samples on the site](https://selimergincan.github.io/dsa210-course-project/#other-clubs) · [Plan saved before the new counts](extension/PLAN.md) · [Results and code](extension/README.md)

I built one hashtag per game from dated club codes. Of **151 other Süper Lig matches**, 42 had a national hit in the three hours from kickoff, 34 reached the national top ten and 33 had enough paired city observations. I compared İstanbul with other cities at the same national snapshot, then averaged snapshots within games and gave games equal weight.

- **At the time**, the label missed İstanbul’s top ten in 47.98% of these opportunities versus 12.25% elsewhere. The **35.73-point gap** (95% bootstrap interval +21.35 to +50.93) split almost evenly between lower ranks and absences. It was 35.44 points in the 24 games with independent evidence for the exact hashtag.
- **One half hour later**, İstanbul’s entry rate was 28.73 points lower across all eligible pairs. Counting only shared misses and weighting games equally put the gap at 3.29 points lower. Those 15 games leave room for a large difference in either direction. [Compare the counts, weights and intervals](extension/README.md#why-the-next-half-hour-depends-on-the-denominator)

**Was the 35.73-point miss gap specific to match hashtags?** Nearby topics in Türkiye’s top ten showed a 30.30-point gap on the same lists. The extra 5.43 points for the hashtag had a 95% bootstrap interval of −4.54 to +16.24. With all other top-ten topics as the benchmark, the difference changed sign to −3.08 points (−13.04 to +8.17). Both intervals include zero. We cannot tell whether the match hashtags stand out from other topics. [Compare neighbouring ranks and collection times](extension/README.md#was-the-gap-specific-to-match-hashtags)

This is exploratory. Beşiktaş or Galatasaray played in 25 of the 33 games. The period and archive are the same. The original before/after result stays separate.

## What did the city list actually show?

At 19:11 on 19 March, İstanbul’s list lacked `#ALYvFB` but ranked **Alanyaspor - Fenerbahçe** 19th. I checked the two team names together, home team first, for every game.

![Of 100 local top-ten misses, 56 listed the label lower down. Seven of the remaining 44 listed the two teams together. In the 19 March example the hashtag was sixth nationally and absent locally, while the fixture name was 18th and 19th.](outputs/label-check.png)

[Seven of those 44 lists](outputs/fixture_name_pairs.csv) contained the fixture name, all from two games. The other 37 lacked both expressions. In **all 44 cases** the same city listed the original label in another half hour of that three-hour window, sometimes only earlier. One missing entry tells us little about how much people discussed the game. Adding the fixture name left the same 100 post-kickoff top-ten mismatches and gave an [exploratory change of +3.26 points](EVIDENCE.md#what-if-we-also-look-for-the-fixture-name).

<details>
<summary>Why does reading ten more entries create nine new mismatches?</summary>

![Reading to rank 20 brings the 15 April label into both lists, but brings the 6 April label into Türkiye’s list alone. Across 1,456 pairs, 18 mismatches disappear and nine appear.](outputs/rank-eleven.png)

All 18 resolved pairs came from **İstanbul across 11 matches**. The nine new mismatches shared **one national snapshot** paired with nine cities. On 6 April those nine city lists omitted the hashtag but ranked the fixture name 18th to 24th. [How 100 became 91](EVIDENCE.md#how-did-100-become-91)

</details>

## Why this study

I play football. In my [pilot review](outputs/selim_pilot_responses.csv), “Sivas” told me too little. Even `#SVSvFB` fits two games. Sivasspor hosted Fenerbahçe in the league on 29 April and in the cup on 3 May. The [calendar](data/fixtures_2023_h1.csv) distinguishes them. I used the five May games to develop the pairing rule and [kept them out of the main analysis](EVIDENCE.md#fixtures-pilot-and-analysis).

I tracked one expression per game, including [three that never appeared](EVIDENCE.md#what-was-in-the-three-windows-with-no-label-hit). The calendar tells me when to look. The longer lists show how far down to look. Of 56 lower ranks, **only five were exactly 11th**. Another 13 were 12th to 20th, and 38 were below 20th. [Ranks and absences](EVIDENCE.md#where-were-the-56) · [Shared labels](EVIDENCE.md#can-a-label-appear-during-another-match) · [18 related studies](PROJE_PROTOKOLU.md)

## Results

**Primary question · How did top-ten disagreement change around kickoff?** A mismatch means the label appeared in only one top ten, in either direction. Comparing the three hours from kickoff with the previous three, the average change was **+3.39 percentage points** (95% interval −0.77 to +8.06). A small decline is plausible too.

I paired lists from the same half hour, at most ten minutes apart. Each row uses the same **2,903 pairs**. All three intervals include zero. Because every match started in the evening, the comparison cannot isolate a football effect.

| Entries examined | Before | From kickoff | Change in percentage points | 95% interval |
|---|---:|---:|---:|---:|
| **Top 10** · primary | 3.37% | 6.77% | **+3.39** | −0.77 to +8.06 |
| Full returned lists | 6.87% | 3.60% | −3.27 | −7.65 to +0.69 |
| Stop both at the shorter length · exploratory | 4.01% | 3.66% | −0.34 | −2.42 to +2.10 |

The table gives cities equal weight within each game, then gives games equal weight. I took differences before rounding and resampled whole matches for the intervals. Pooling pairs instead gives 50/1,447 before and 100/1,456 from kickoff (+3.41 points).

**Would another sampling time give the same answer?** [Move the clock](https://selimergincan.github.io/dsa210-course-project/#clock-check) for all 21 games. Keeping the same city slots, the estimate was +1.49 points at minute 5, +3.39 at the original midpoint and +1.61 at minute 25. The midpoint is near the high end of [all 1,800 choices](EVIDENCE.md#what-if-we-move-the-sampling-time).

**How sensitive is 56/100?** The share below tenth ranges from **42% to 56%** across [four single-label rules](EVIDENCE.md#does-the-headline-depend-on-the-label). Rizespor and Konyaspor supplied 30 of the 56 lower ranks. Removing these two games after seeing their contributions leaves 26/63 (41.3%).

<details>
<summary>Why unequal list lengths matter</summary>

In 1,962 pairs the lists differed in length. Before the Gaziantep match, `#GFKvFB` ranked 50th nationally. Adana returned 49 entries. At 49 on each side, the mismatch disappears. Across the study, most of the full-list decline disappears when we make this adjustment.

Subtracting the full-list change from the top-ten change within each match gives a mean gap of **+6.66 points** (95% interval +0.58 to +13.66). Stopping both lists at the shorter length reduces the gap to **+3.74** (−0.91 to +9.15). These exploratory intervals have no adjustment for multiple comparisons. [Paired calculation](EVIDENCE.md#what-changes-when-list-depth-changes) · [Table](outputs/depth_contrasts.csv)

</details>

<details>
<summary>See all 21 matches and why the denominator matters</summary>

Among the 16 games with a post-kickoff mismatch, eight had a majority below tenth. Weighting these games equally gives 53.1%. [Counts by match](outputs/headline_by_fixture.csv) · [Single-match exclusions](EVIDENCE.md#where-were-the-56)

![Before and after rates for each match. For six matches the top-ten rate rose and the full-list rate fell.](outputs/phase_disagreement.svg)

Top-ten disagreement rose in 13 games, fell in four and stayed unchanged in four. Six games showed both a top-ten rise and a full-list decline. [All 21 changes](outputs/depth_by_fixture.csv)

The label reached at least one top ten much more often from kickoff. Among those pairs alone, the mismatch fraction **fell** from 50/271 (18.5%) to 100/1,122 (8.9%). The primary comparison includes pairs where both top tens lacked the label. [Same 119 match–city groups, different denominators](EVIDENCE.md#same-matches-and-cities-different-denominators)

With the original weights across all 21 games, greater visibility contributed +7.91 points and less disagreement when visible contributed −4.52. The two parts add up to +3.39. [How the arithmetic works](EVIDENCE.md#how-can-both-rates-move-in-opposite-directions)

</details>

## City check

[Najafi and colleagues](https://www.nature.com/articles/s41598-024-58006-w#Fig6) documented İstanbul’s distinctive trends in this archive. **İstanbul accounted for 53 of the 100 mismatches after kickoff.** Leaving it out reduces the estimated rise from +3.39 to +0.32 points. Leaving out any other single city gives +3.41 to +4.08 points. We tried every city after seeing the data and kept all 12 in the primary analysis.

![City bars split mismatches into labels below tenth place and labels absent from the archived city list. In İstanbul, 25 were below tenth and 28 were absent.](outputs/city-check.png)

**Why 53/121 and 53/93?** Of 121 valid İstanbul pairs, 93 contained the label in Türkiye’s top ten. Within these 93, İstanbul missed the match label 57.0% of the time and neighbouring national names 52.7% of the time. In the other 11 cities pooled, those figures were 4.6% (47/1,029) and 3.8%. İstanbul missed nearby names almost as often as the match label. Some of those names could also concern football. To see whether the gap was wider on match nights, I compared **all** top-ten topics across evenings. [See the same comparison at 71 shared timestamps](EVIDENCE.md#did-the-city-also-miss-nearby-names)

[Where the missing neighbours ranked](EVIDENCE.md#what-else-was-below-tenth) · [Complete city tables](outputs/list_context_by_city.csv)

**Did İstanbul’s gap widen more on match nights?** I measured the share of distinct topics in Türkiye’s top ten missing from each city’s top ten. For 20 Fenerbahçe games I compared the same cities at the same hours one week earlier or later. The gap between İstanbul and the other cities widened by 33.23 percentage points on match nights and 6.43 on comparison nights.

The difference in changes was **+26.80 points** (95% interval +13.72 to +39.84). Even after removing the match label it was +26.93 points. This exploratory comparison cannot tell us why the lists diverged. [See all 27 comparison dates](EVIDENCE.md#did-the-city-gap-widen-more-on-match-evenings) · [Earlier check on shared names](EVIDENCE.md#did-overlap-also-fall-on-other-evenings)

**When did the gap widen?** In the first half hour after kickoff the gaps were close, at 23 points on match nights and 25 a week apart. In the last half hour they were 77 and 42. The [90-minute comparison](EVIDENCE.md#when-did-the-gap-widen) keeps the same 20 games throughout. It shows no clear widening in the lead-up to kickoff.

[![İstanbul minus the other cities. The largest gaps on match nights appear 90 to 180 minutes after kickoff. The line for a week earlier or later rises less.](outputs/evening-profile.png)](https://selimergincan.github.io/dsa210-course-project/#city-evenings)

**What if the two top tens shared nothing?** That happened in 31 of 117 valid İstanbul snapshots after kickoff in these 20 games. On 15 April at 23:16, **nine of Türkiye’s ten topics** still appeared further down İstanbul’s list, including `#FBvANK` at 49. [Open the example](https://selimergincan.github.io/dsa210-course-project/#city-zero) · [Check all 31 lists](EVIDENCE.md#what-if-the-top-tens-shared-nothing)

<details>
<summary>Does the result depend on choosing exactly ten entries?</summary>

Every list had at least 33 entries. With all 12 cities, the estimated change was positive at every fixed cutoff from 1 to 33. Only the omission of İstanbul produced any negative estimates, at ranks 7–9 and 14–15. The 33 exploratory estimates reuse the same observations.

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
- Select **100 top-ten misses** to follow any city across six half hours. Choose **34+**. Open the 15 April example on the chart. İstanbul ranked the label 49th. Compare **Full lists** with **Equal length** to see what happens when Türkiye’s list ends at 48.
- Open **What else appeared in the 44 lists?** Choose İstanbul at 19:11:04 on 19 March to compare the hashtag with the fixture name at the same two times.
- In **Findings**, try the İstanbulspor spelling check. Then select a city in the bar chart to omit it. The city check always uses the original top ten.

## Reproduce

From the repository root, use Python 3.13 to verify four saved files, check all 3,024 time slots and rebuild 26 outputs from the included ranks and tables. These checks run offline, require no extra packages and leave the published files untouched.

```bash
python -m unittest discover -s analysis
python analysis/reproduce.py
python -m unittest discover -s extension
python extension/study.py
```

[Full rebuild from raw records and browser tests](EVIDENCE.md#rebuild) · [30 November design](https://github.com/selimergincan/dsa210-course-project/blob/99c5e1bfc559110a94b75fe92b390a16fe410fed/PROJE_PROTOKOLU.md) · [Plan saved with the first results on 2 December](outputs/protocol_pre_analysis.md) · [File fingerprints](outputs/pre_analysis_versions.json) · [Course instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)

I selected the football case and supplied the pilot judgments. I used ChatGPT for literature searches, programming, analysis checks, writing, the web interface and the [cover illustration](docs/assets/credits.md). Claude reviewed the calculations and interpretation, suggested comparing other evenings and helped identify the timing and visibility checks.
