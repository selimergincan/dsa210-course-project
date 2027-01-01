# What changes when we move the clock?

These are exploratory checks, added 1 January 2027 after seeing the estimates for the [21 matches](../README.md#results) and the [20 matched evenings](city_evening_plan.md). The original midpoint rule, samples, intervals and main result stay fixed. A reviewer is checking timing too. I wrote these rules before computing the new series or reading the reviewer's new results.

## One clock for every half hour

We already varied the ten-minute tolerance and looked at national records either side of a fixed local record. Here *both* timestamps can move.

- Keep the 21 games, original labels, twelve half hours per game and first ten entries. For each region in each half hour, export only time in seconds from the left boundary, list length and the first rank of the normalized label, blank when absent. Half hours include their left boundary only. Reuse the archive's duplicate and normalization rules.
- Try each **whole second from 0 through 1,799** as a common target in every half hour. Choose one national record nearest the target, shared by all cities. Choose each local record nearest that national time. Break ties earlier at both steps. Keep both records in the bin, at least ten entries per list, at most 600 seconds apart. Selection never uses the label's rank.
- For the main timing check, hold the original 2,903 city slots fixed. Consider only national choices with a valid nearest partner for **every** city originally included in that bin. A bin with no original pairs contributes nothing. Never add a city slot. The midpoint must reproduce the original timestamps, statuses and means. Report how often a choice was possible and how many original pairs can change their mismatch status.
- Separately, let coverage change. Choose the national observation first, then apply the original eligibility rules from scratch. Require four valid bins per phase per city and eight cities per match. Show game and pair counts. Below 15 games give coverage only.
- In each case average within city and phase, then equally over eligible cities per game and equally over games. Report the full target series, its range and values at 5, 15 and 25 minutes. As a stress test only, let each nonempty bin pick its own feasible national time to minimize or maximize the fixed-slot change. Keep the national record shared, cities nearest, and weights unchanged. These outcome-informed extremes are neither plausible policies nor confidence limits.

## Did the gap start opening before kickoff?

Use the already published [city counts](../outputs/city_evening_bins.csv) and the 32 included date pairs. Keep the original common cities in each bin. Split each three-hour phase into two 90-minute blocks. Require at least two retained bins per block on both dates, and use that same set of date pairs throughout. Stop at coverage below 15 games.

Within each block take the mean İstanbul-minus-others gap in the share of national top-ten topics missing locally. Subtract the comparison evening at the same clock time, then average date pairs within game and games equally. Report the four levels and all three consecutive changes, including the **early to late pre-kickoff** change. Rebuild groups of games linked by reused comparison dates. With at least ten groups, give descriptive 95% group bootstrap intervals for the changes using the [existing procedure](city_evening_plan.md). Do not infer parallel trends, a causal effect or a precise onset time. These comparisons share data and carry no multiplicity adjustment.
