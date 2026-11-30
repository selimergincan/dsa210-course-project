# Local vs national visibility of Fenerbahçe match trends

**DSA 210 · Sabancı University · Individual course project**
**Status:** the research question and metadata eligibility checks are in place; a source-backed draft label dictionary now covers all 21 held-out fixtures. It is not frozen yet, and the main archive outcomes have not been examined.

## Research question

For Fenerbahçe first-team matches in the first half of 2023, how did disagreement between Turkey's and 12 cities' lists about match-specific trend visibility change from the three hours before kickoff to the three hours starting at kickoff? How much does using the full list returned by the archive change the first-10 result?

The unit is an archived trend-list entry. “Visible” means that a pre-specified, match-specific label appears in a list. It does not measure tweet volume, people, fan support, voting, or cause and effect.

## Why this question

Our focused review shows that broad city–country trend similarity, Turkish football tweet activity around matches, event-driven Twitter activity spikes around football, derby hashtag analysis, and club-account hashtag use have all been studied. The project therefore makes a narrow course-project contribution: a reproducible, fixture-anchored comparison of source-verified match labels in paired Turkey/city trend snapshots, across pre-kickoff and kickoff-to-+3-hour windows, with a same-record comparison of the first 10 entries and all entries returned in the archive. This is a specific application and measurement design, not a claim that football trends or city–country similarity are new, and not a “first study” claim.

Selim's long-term football experience will contribute to a blinded, documented review of ambiguous labels, especially cases that could refer to another sport or event. This is the project's personal contribution; it is not presented as a dataset or as proof of scientific novelty.

## Data and scope

- The trend archive is the Viral Lab's #Secim2023 collection, Harvard Dataverse version 8. It provides monthly Turkey and 12-city files for January–June 2023.
- `data/dataverse_manifest.csv` records the source file IDs, sizes, and MD5 checksums. All 78 downloaded files matched the catalogue's size and checksum and passed a gzip read check on 30 November 2026.
- `data/fixtures_2023_h1.csv` records 26 played Fenerbahçe first-team fixtures, plus two awarded matches that were not played and will be excluded.
- Five May fixtures were used in a four-city discovery pilot while the event-label and matching rules were developed. The primary, held-out analysis therefore uses the other 21 played fixtures. May remains a separately reported pilot and will not be combined with the main estimate.
- Raw archive files are not redistributed in this repository. Download them from Dataverse and verify them against the manifest before running the analysis.

## Planned method

For each fixture, compare Turkey with each of the 12 city archives in six consecutive 30-minute intervals in each phase: the three hours before kickoff and the three hours starting at kickoff. Select the Turkey snapshot nearest each interval's midpoint, then the nearest city snapshot from that same interval. The primary comparison requires a maximum 10-minute timestamp gap and at least 10 topics on both lists. Each valid pair is classified as both visible, city only, Turkey only, or neither.

The primary summary compares first-10 disagreement before versus after kickoff, pairing the same eligible cities within each fixture. We then compare first-10 and full-list disagreement on the same matched records. Cities are averaged within each fixture and fixtures receive equal weight. The full methods, denominator rules, exclusions, hypotheses, and robustness checks are in [`PROJE_PROTOKOLU.md`](PROJE_PROTOKOLU.md). No main outcome has been examined yet.

## Project files

- `PROJE_PROTOKOLU.md` — detailed Turkish research and analysis protocol.
- `data/fixtures_2023_h1.csv` — sourced fixture inventory.
- `data/match_labels.csv` — source-backed primary match labels, their label type, and rationale.
- `data/dataverse_manifest.csv` — data-source manifest and checksums.
- `pilot/` — May discovery pilot and its separate pairing audit.
- `analysis/` — reproducible Python analysis (in progress).
- `outputs/` — final tables and figures (not yet generated).

## Sources

- [Course project instructions](https://sucourse.sabanciuniv.edu/plus/pluginfile.php/917669/mod_resource/content/1/project-instructions.pdf)
- [Course announcement, 24 November 2026](https://sucourse.sabanciuniv.edu/plus/mod/forum/discuss.php?d=95161)
- [#Secim2023 dataset, version 8](https://doi.org/10.7910/DVN/QJA1ZW)
- [Najafi et al. (2024), #Secim2023 dataset paper](https://doi.org/10.1038/s41598-024-58006-w)
- [Ozturkcan et al. (2019), analysis of Turkish football tweets](https://doi.org/10.1080/0144929X.2019.1583284)
- [Higham et al. (2014), event-driven social media spikes including football matches](https://arxiv.org/abs/1406.2017)
- [Van Horn, Beveridge & Morey (2016), trend circulation across locations](https://dhq-static.digitalhumanities.org/pdf/000271.pdf)
- [Akpınar (2022), event-specific derby hashtag analysis](https://doi.org/10.52693/jsas.1214612)
- [Tabuk & Karadağ (2022), Turkish clubs' official Twitter accounts and hashtags](https://doi.org/10.30769/usbd.1211775)
- [Author analysis notebook](https://github.com/ViralLab/Secim2023_Dataset/blob/master/notebooks/data_analysis.ipynb)

## Reproducibility and AI disclosure

The final workflow will run from the documented archive files, fixture table, and event-label dictionary to all reported tables and figures. The repository will include the Python version, tests, data-source details, and limitations. The project uses AI assistance for literature discovery, coding, method review, and drafting. We will independently verify source claims, label decisions, calculations, and generated outputs; Selim remains responsible for the final work and interpretations.

## Current progress

- 2026-11-27 — Private GitHub repository created and its URL submitted for the course checkpoint.
- 2026-11-30 — Downloaded and verified the 78-file source archive; documented the May discovery holdout; prepared the full-period fixture ledger and revised protocol.
- 2026-11-30 — Expanded the focused related-work comparison to include a football event-spike study; narrowed novelty wording and corrected label normalization at the analysis interface. All 23 unit tests pass.
- 2026-11-30 — Read the two-page course project instructions in the authenticated course session; corrected the GitHub presentation requirement and created an initial, sourced label dictionary. Main trend names and outcomes remain unopened.
