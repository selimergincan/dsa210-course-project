"""Build small local inputs for the sampling slider and evening profiles."""

import json

from audit_primary import OUT, ROOT, check, read_csv


def steps(series):
    """Encode the first second of each run of identical displayed values."""
    check(len(series) == 1800, "Incomplete clock sweep")
    result = []
    for tick, row in enumerate(series):
        check(int(row["second"]) == tick and int(row["free_games"]) == 21,
              "Clock coverage changed")
        values = [float(row[f"{policy}_{key}"]) for policy in ("fixed", "free")
                  for key in ("pre_pct", "post_pct", "change_pp")]
        values.extend(int(row["free_" + key]) for key in ("pre_n", "post_n", "cities"))
        if not result or values != result[-1][1:]:
            result.append([tick, *values])
    return result


def chart(rows):
    series = []
    for r in rows:
        check(int(r["games"]) >= 15, "Insufficient games for the chart")
        series.append(dict(games=int(r["games"]), pairs=int(r["pairs"]),
                           match=float(r["match_gap"]), other=float(r["comparison_gap"])))
    return series


def main():
    data = dict(steps=steps(read_csv(OUT / "clock_sweep.csv")),
                halves=chart(read_csv(OUT / "city_half_hours.csv")),
                blocks=chart(read_csv(OUT / "city_blocks.csv")))
    check((len(data["halves"]), len(data["blocks"])) == (12, 4), "Incomplete profile")
    path = ROOT / "docs" / "clock.js"
    path.write_text("window.MATCH_CLOCK = " + json.dumps(data, separators=(",", ":")) + ";\n",
                    encoding="utf8", newline="\n")


if __name__ == "__main__":
    main()
