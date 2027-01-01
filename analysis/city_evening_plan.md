# Does İstanbul diverge more than other cities at the same hour?

I added this exploratory question on 1 January 2027 after seeing the [İstanbul overlap](evening_plan.md) and [league results](../extension/README.md). Those results and the calendar are already known. This plan precedes the new cross-city counts. It leaves both studies unchanged.

## Compare the same cities at the same clock times

- Start with the 32 included rows in [the existing ledger](../outputs/evening_pairs.csv). They link 20 Fenerbahçe games to 27 distinct comparison dates seven days earlier or later. Five dates recur. Never replace a date. Fenerbahçe did not play on those dates, but the [fixture calendar](../extension/fixtures.csv) shows Süper Lig games on ten of them.
- Use the original six half hours on either side of the anchor. In each bin take the national snapshot nearest its midpoint, then each city's nearest snapshot within that bin. Break ties earlier. Require two lists of length at least ten and at most ten minutes between them. On match dates check the choices against the original pairing.
- Keep a city only with at least four valid common bins in each phase across the two dates. For each bin require İstanbul and at least seven of the same other cities on both dates. Retain date pairs with at least four such bins in each phase. Report exclusions. Below 15 eligible games, stop at coverage.

## Score a bin without selecting on the match label

Use all distinct nonempty normalized names in the national top ten. Count the share missing from each local top ten, without filling vacancies from lower ranks. Subtract the mean of the other cities' shares from İstanbul's share. Repeat after removing the index game's label from the national set on both evenings. If no comparison topics remain, exclude that bin from both versions. Export counts only.

Average these gaps within phase. For each date pair subtract the comparison evening's change (later minus earlier) from the match evening's change. Average date pairs within a game, then games equally. Report all four levels and the contrast in percentage points. Also show the all-topic result restricted to comparison dates without a played Süper Lig match, using the same coverage floor. Other football and unrelated events can remain.

## Account for reuse

Keep games sharing a comparison date together, including indirect links. Report directions by game and the range after leaving out one connected group at a time. For the main all-topic contrast only, if at least ten groups remain, resample whole groups with replacement 10,000 times (sorted by smallest fixture ID, Python Random seed 20270101, equal weight per game, sorted positions 250 and 9,750). This descriptive interval cannot capture every calendar dependence.

This checks whether the city gap changes at comparable hours. It cannot identify a cause, isolate football topics, or replicate the 33-game hashtag comparison in a new period.
