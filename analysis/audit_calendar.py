"""Check whether a different fixture's label occurs in a selected window.

This exploratory check uses the normalized, ordered names already loaded by
audit_context.py. A snapshot contributes at most once per count, even when
many cities share one national record or a name occurs twice. A label can
match outside its assigned window without revealing which game people meant.
"""

from collections import defaultdict

from audit_primary import DATA, check, read_csv
from run_analysis import normalize_label


def calendar_audit(pairs, names, labels, display=None):
    """Return one row per fixture, including fixtures without a label hit."""
    if display is None:
        display = {r["fixture_id"]: r["label"] for r in read_csv(DATA / "match_labels.csv")
                   if r["tier"] == "primary" and r["status"] == "verified"}
    check({f: {normalize_label(s)} for f, s in display.items()} == labels,
          "Calendar audit needs the original one-label dictionary")
    owner = {normalize_label(s): f for f, s in display.items()}
    check(len(owner) == len(labels), "Different fixture labels normalize to the same name")

    dates, snapshots = {}, defaultdict(dict)
    for p in pairs:
        fixture = p["fixture_id"]
        dates[fixture] = p["date"]
        for side in ("country", "city"):
            key = p[side + "_record_id"]
            slot = (p["phase"], p["bin"])
            check(snapshots[fixture].setdefault(key, slot) == slot,
                  "One snapshot assigned to different half hours")
    check(snapshots.keys() == labels.keys(), "Incomplete fixture coverage")

    rows = []
    for f in sorted(dates, key=lambda k: (dates[k], k)):
        own, others, crossed = [], [], set()
        for key, slot in snapshots[f].items():
            first = {}
            for pos, name in enumerate(names[key], 1):
                if name in owner:
                    first.setdefault(owner[name], pos)
            rank = first.pop(f, None)
            if rank:
                own.append(rank)
            if first:
                crossed.update(first)
                others.append((key, slot, rank, min(first.values())))
        # Prefer a national example so a reader can find it in several city rows.
        example = min(others, key=lambda r: (not r[0].startswith("Turkey_"), r[0]), default=None)
        ranks = [r[3] for r in others]
        rows.append(dict(
            fixture_id=f, date=dates[f], label=display[f], snapshots=len(snapshots[f]),
            own_top10=sum(r <= 10 for r in own), own_full=len(own),
            other_top10=sum(r <= 10 for r in ranks), other_full=len(others),
            other_labels=" | ".join(sorted(display[k] for k in crossed)),
            other_half_hours=len({r[1] for r in others}),
            other_min_rank=min(ranks, default=""), other_max_rank=max(ranks, default=""),
            own_at_rank_1_with_other=sum(r[2] == 1 for r in others),
            example_record_id=example[0] if example else "",
            example_own_rank=example[2] if example else "",
            example_other_rank=example[3] if example else "",
        ))
    return rows
