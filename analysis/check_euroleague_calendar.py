"""Screen football match dates against Fenerbahçe's 2022/23 men's EuroLeague starts."""

import csv
import json
from datetime import datetime, timedelta
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://api-live.euroleague.net/v2/competitions/E/seasons/E2022/games"


def main():
    with urlopen(Request(SOURCE, headers={"Accept": "application/json", "User-Agent": "DSA210-calendar-audit/1.0"}),
                 timeout=30) as response:
        schedule = json.load(response)
    games = schedule["data"]
    if len({g["gameCode"] for g in games}) != schedule["total"]:
        raise ValueError("Incomplete EuroLeague schedule response")
    club = [g for g in games if any(g[side]["club"]["code"] == "ULK" for side in ("local", "road"))]
    if len(club) != 39 or not all(g["played"] and g["utcDate"] for g in club):
        raise ValueError("Expected a complete played schedule (34 league, five playoff games)")
    with (ROOT / "data/fixtures_2023_h1.csv").open(encoding="utf-8-sig", newline="") as stream:
        fixtures = list(csv.DictReader(stream))
    rows = []
    for fixture in fixtures:
        if fixture["status"] != "played":
            continue
        kickoff = datetime.fromisoformat(fixture["kickoff_tsi"])
        if kickoff.month == 5:
            continue
        same_day = []
        for game in club:
            tipoff = datetime.fromisoformat(game["utcDate"]).astimezone(kickoff.tzinfo)
            if tipoff.date() == kickoff.date():
                same_day.append((tipoff, game))
        if len(same_day) > 1:
            raise ValueError("Unexpected multiple EuroLeague games for this club on a single date")
        row = dict(fixture_id=fixture["fixture_id"], football_kickoff_tsi=fixture["kickoff_tsi"],
                   same_day_tipoff="no", tipoff_in_six_hour_window="no", tipoff_tsi="",
                   basketball_home="", basketball_away="", euroleague_game_code="", source=SOURCE)
        for tipoff, game in same_day:
            inside = -timedelta(hours=3) <= tipoff - kickoff < timedelta(hours=3)
            row.update(same_day_tipoff="yes", tipoff_in_six_hour_window="yes" if inside else "no",
                       tipoff_tsi=tipoff.isoformat(), basketball_home=game["local"]["club"]["name"],
                       basketball_away=game["road"]["club"]["name"], euroleague_game_code=game["gameCode"])
        rows.append(row)
    with (ROOT / "outputs/euroleague_calendar_screen.csv").open("w", encoding="utf-8", newline="") as out:
        writer = csv.DictWriter(out, rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(games)} season games, {len(club)} club games, {len(rows)} football dates")
    print("Same-date EuroLeague starts:", sum(r["same_day_tipoff"] == "yes" for r in rows))
    print("Starts in a football window:", sum(r["tipoff_in_six_hour_window"] == "yes" for r in rows))


if __name__ == "__main__":
    main()
