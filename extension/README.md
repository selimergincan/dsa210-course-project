# What changes when Fenerbahçe sits out?

[See the two comparisons](https://selimergincan.github.io/dsa210-course-project/#other-clubs) · [Plan saved before the counts](https://github.com/selimergincan/dsa210-course-project/blob/c68fbb4f387adda32e76af94aa47dcb76e623b21/extension/PLAN.md) · [All 151 predictions](coverage.csv) · [Türkçe](../PROJE_PROTOKOLU.md#fenerbahçe-oynamadığında)

**How did İstanbul compare with other cities?** I compared cities at [149 matched observations](starts.csv) across 33 games without Fenerbahçe. Each observation fell in the three hours from kickoff, with the match hashtag in Türkiye’s top ten. Giving each game equal weight, I found that the hashtag missed the local top ten **35.73 percentage points** more often in İstanbul than elsewhere. Lower ranks accounted for 17.60 points and absences for 18.13. [Neighbouring topics](#was-the-gap-specific-to-match-hashtags) also showed a large gap (+30.30 points). We cannot tell whether the match hashtags differed from their neighbours.

**The next half hour depends on which misses we count.** Across all eligible pairs in 28 games, the hashtag entered the local top ten in 12/51 İstanbul cases and 81/155 elsewhere. İstanbul’s entry rate was 28.73 points lower. Requiring a shared miss and giving the 15 remaining games equal weight put the difference at −3.29 points. The [95% bootstrap interval](#why-the-next-half-hour-depends-on-the-denominator) spans −26.11 to +20.09 points, too wide to conclude that the rates were similar.

This exploratory comparison uses the same January–June 2023 archive. It asks what happened **given national visibility**. The [primary study](../README.md#results) still compares all eligible times before and after kickoff in 21 Fenerbahçe matches. No games or labels were added to it.

## Two questions, two denominators

| Question and sample | Games | Shared national records | İstanbul | Other cities | Gap in points |
|---|---:|---:|---:|---:|---:|
| Missed the city top ten · without FB | 33 | 149 | 47.98% | 12.25% | **+35.73** |
| Missed the city top ten · original FB | 18 | 93 | 58.24% | 4.37% | +53.87 |
| Entered next half hour after shared miss · without FB | 15 | 23 | 56.67% | 59.96% | **−3.29** |
| Entered next half hour after shared miss · original FB | 7 | 11 | 28.57% | 86.05% | −57.48 |

[Full comparison](comparison.csv) · [Per game](games.csv) · [All 149 shared starts](starts.csv)

Each shared national record has one İstanbul observation and at least seven other eligible cities. Each city was recorded within ten minutes of Türkiye’s timestamp. The local collection times can differ. For each record I averaged the other cities, then averaged records within games and gave games equal weight. The next-bin comparison keeps just the cities that missed together with İstanbul and have a valid pair in the very next half hour, with at least one such comparator. The label can leave Türkiye’s top ten. These matched, equal-game rates answer a narrower question than the [pooled counts of 6/40 and 36/45](../EVIDENCE.md#what-happened-in-the-next-half-hour).

For example, on **5 January** `#TSvGRS` ranked 4th, 4th and 5th nationally in the last three bins. İstanbul omitted it each time. Of the 11 other cities, four, three and five missed it respectively. The game contributes 100% − 36.36% = **+63.64 points**. Two days later `#BJKvKAS` made İstanbul’s top ten at all six starts, giving **−10.61 points**. Across all 33 games, 24 gaps were positive, six negative and three zero.

Raw counts help audit the weights. Of 149 İstanbul observations, 66 missed (30 lower, 36 absent). Other cities missed 169 of 1,596 (56 lower, 113 absent). For the next interval the raw entry counts were 9/23 and 41/91. Dividing those totals gives more weight to games with more observations.

## Why the next half hour depends on the denominator

The plan asks about cases where **both sides missed together**. After seeing the results I also computed the pooled counts used at the top of the main report. Both calculations require a valid next pair within the game. [Counts, weights and intervals](entry.csv) · [Calculation](entry.py)

| Next-bin entry rule | Without FB · İstanbul | Without FB · others | Gap in points | Original FB · İstanbul | Original FB · others |
|---|---:|---:|---:|---:|---:|
| All eligible pairs | 12/51 | 81/155 | −28.73 | 6/40 | 36/45 |
| Only shared misses, still counting pairs | 9/23 | 41/91 | −5.92 | 2/11 | 35/43 |
| Shared misses, then equal games | 56.67% | 59.96% | −3.29 | 28.57% | 86.05% |

**Most of the shift comes from which observations remain.** The shared rule sets aside 28 İstanbul misses with just three next-bin entries. It also sets aside 64 comparator misses with 40 entries. This changes who is being compared before any reweighting. Matches can have both kinds of observations.

In the games without Fenerbahçe, the descriptive 95% bootstrap intervals were −50.26 to −7.09 points for all eligible pairs and −26.11 to +20.09 for shared misses with equal game weights. The latter is too wide to establish similar entry rates. These intervals are post hoc. Each resamples the contributing groups for that calculation (25 and 13 groups respectively) using the procedure below. Original Fenerbahçe games form individual groups. Draws lacking one side are undefined and omitted, affecting one of 10,000 draws for the original pooled result.

## How 151 games became 33

1. The [TFF schedule](fixtures.csv) gave 199 fixtures. Remove 29 awards and 19 played Fenerbahçe matches. For the other **151** predict one exact hashtag per game from the [club codes](codes.csv). The [source log](sources.csv) has direct examples of 40 predictions. Some posts use different codes. In particular, Galatasaray used `#GSvAG` and the broadcaster used `#GSvANK` for the same game. Keep the fixed prediction throughout.
2. Of 906 post-kickoff national slots, 896 have a record. The predicted string appeared anywhere in **42 games**, and in the top ten in **34** (157 slots, 30 overlap groups, 16 clubs). Those counts passed the [coverage rules](PLAN.md) before the city analysis. A string absent from a list says little about the match under other names.
3. For each match, require four valid bins per phase in the same city and eight such cities. İstanbul had just three valid post-kickoff pairs for Galatasaray–Başakşehir on 8 May, costing all six starts. Two other starts lacked a valid İstanbul pair. On 4 March the gap was 604 seconds against a 600-second limit. On 21 May the city record was missing. That leaves **149 starts in 33 games, 29 groups and 16 clubs**, above the three thresholds again.

## Was the gap specific to match hashtags?

**The İstanbul gap also appears for other topics.** I added two exploratory checks on 30 December, after seeing the results. Both use the original 33 games. [Calculations](benchmarks.py) · [Estimates and intervals](context.csv)

| National top-ten item | İstanbul miss rate | Other cities | Gap in points | 95% bootstrap interval for the gap |
|---|---:|---:|---:|---:|
| Match hashtag | 47.98% | 12.25% | +35.73 | +21.35 to +50.93 |
| Nearest topics | 38.61% | 8.31% | +30.30 | +19.13 to +41.54 |
| Hashtag minus nearest topics, in points | +9.37 | +3.94 | **+5.43** | **−4.54 to +16.24** |

For each of the same 1,745 pairs at 149 national snapshots I checked which names in Türkiye’s top ten appeared in the city’s top ten. I kept each distinct normalized name at its first rank. I used the closest other rank to the hashtag, averaging both neighbours when tied (82 snapshots) and counting one otherwise (67). The [rank flags](neighbours.csv) use 1 for a miss, 0 for a hit and a blank for an empty or repeated name.

I subtracted the neighbour score from the hashtag score **within each pair** before applying the same city, snapshot and game weights and resampling the 29 overlap groups as described below. The interval for the extra 5.43 points includes zero.

The choice of comparison matters. Averaging **all other distinct topics** in each national top ten gives a gap of +38.81 points. The paired difference changes sign to −3.08 points (95% interval −13.04 to +8.17). This broader comparison mixes ranks. Both comparisons can include football topics, so neither establishes a football-specific effect.

**Could the order of collection explain the gap?** At 142 of 149 snapshots at least one other city was recorded before İstanbul and at least one after it. On those same 142 snapshots the hashtag gap was +36.07 points using all comparators, +35.72 using only earlier ones and +36.14 using only later ones. The gap persists in both orders. The cities in the two groups differ, and the records can still be minutes apart.

## How far does the result travel?

Beşiktaş or Galatasaray played in **25 of the 33** games. The comparison describes the particular nationally visible strings in this archive. It cannot estimate a typical league match, isolate club effects, or measure how quickly people reacted. The original study includes cups and uses its own sourced labels. Differences in magnitudes across the two samples need not reflect differences between fans.

| Check on the miss gap | Games | Gap in points |
|---|---:|---:|
| Exact prediction corroborated in the source log | 24 | +35.44 |
| No overlap with any Fenerbahçe game, including pilots and cups | 32 | +36.08 |
| Outside May | 29 | +34.26 |
| İstanbul club playing | 26 | +34.58 |
| No İstanbul club playing | 7 | +40.00 |
| Remove participating provinces from the comparator cities | 33 | +35.76 |
| No window overlap with another study fixture | 4 | +35.32 |

Omitting each club in turn gave +32.40 to +38.62 points. After observing the concentration I also removed Beşiktaş and Galatasaray together. The eight remaining games gave +38.03 points, too few to characterize the rest of the league. These splits are descriptive, especially the four isolated games. Keeping overlapping six-hour windows together gives a **95% bootstrap interval of +21.35 to +50.93 points**. Dropping one overlap group at a time gives +32.37 to +39.25. The bootstrap samples 29 groups with replacement 10,000 times, weighting games equally within each draw (sorted group IDs, Python `Random(20261228).choices`, one-based ranks 250 and 9,750). It cannot capture uncertainty about missed spellings, collection order or common news across dates.

## Reproduce

Run from the repository root with Python 3.13. All checks below leave the published files untouched. The first three work offline with the included tables.

```sh
python -m unittest discover -s extension
python extension/study.py
python extension/reference.py
```

[National ranks](national.csv) cover both phases for all games. [City ranks](cities.csv) cover the 34 candidates. Bins −6 to −1 precede kickoff and 1 to 6 follow it. A rank of zero means absence from an observed list. A blank means no selected record. Use the match ID as well as the time because simultaneous games can share a list. In [starts.csv](starts.csv) each denominator counts other cities and a blank follow-up indicates no eligible shared comparison.

To check the original sources, run `python extension/tff.py --check` with network access. After the [archive download and verification](../EVIDENCE.md#rebuild), run `python extension/study.py --national` for the screen or `python extension/study.py --raw` for the full comparison. The offline run compares the ranks using the published flags. The full run verifies both rank tables and the flags against the archives before comparing the summaries. Add `--write` only to regenerate the derived tables. The [plan](PLAN.md), [selection code](study.py) and [calculations](report.py) are separate from the original pipeline.
