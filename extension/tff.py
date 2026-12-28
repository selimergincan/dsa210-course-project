"""Rebuild the January–June 2023 Süper Lig calendar from all 38 TFF matchweeks.

Run python extension/tff.py --check to compare the live schedule to fixtures.csv.
Omit --check to regenerate it. For offline use, --cache DIR reads UTF-8 copies
of the official pages named week1.html through week38.html instead of fetching.
Times are the scheduled local times in Türkiye (UTC+03:00).
"""

import argparse
import csv
from datetime import datetime
from html import unescape
from io import StringIO
from pathlib import Path
import re
from time import sleep
from urllib.error import URLError
from urllib.request import Request, urlopen


OUTPUT = Path(__file__).with_name("fixtures.csv")
WEEK = "https://www.tff.org/Default.aspx?hafta={}&pageID=1628"
MATCH = "https://www.tff.org/Default.aspx?pageId=29&macId={}"
FIELDS = ("match_id", "week", "date", "time", "home_id", "away_id", "status", "url")

# Official TFF club identifiers, with names as displayed in the study period.
CLUBS = {
    "39": "KASIMPAŞA A.Ş.",
    "51": "CORENDON ALANYASPOR",
    "52": "FRAPORT TAV ANTALYASPOR",
    "72": "YUKATEL KAYSERİSPOR",
    "74": "DEMİR GRUP SİVASSPOR",
    "121": "ATAKAŞ HATAYSPOR",
    "3590": "BEŞİKTAŞ A.Ş.",
    "3592": "FENERBAHÇE A.Ş.",
    "3595": "MKE ANKARAGÜCÜ",
    "3596": "TRABZONSPOR A.Ş.",
    "3600": "ARABAM.COM KONYASPOR",
    "3603": "ADANA DEMİRSPOR A.Ş.",
    "3604": "GALATASARAY A.Ş.",
    "3611": "VAVACARS FATİH KARAGÜMRÜK",
    "3617": "İSTANBULSPOR A.Ş.",
    "3629": "BITEXEN GİRESUNSPOR",
    "3661": "HANGİKREDİ ÜMRANİYESPOR",
    "3665": "MEDİPOL BAŞAKŞEHİR FK",
    "3672": "GAZİANTEP FUTBOL KULÜBÜ A.Ş.",
}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def page(week, cache):
    if cache is not None:
        return (cache / f"week{week}.html").read_text(encoding="utf-8")
    request = Request(WEEK.format(week), headers={"User-Agent": "DSA210-fixture-check/1.0"})
    for attempt in range(3):
        sleep(0.4 if attempt == 0 else 2 ** attempt)
        try:
            with urlopen(request, timeout=20) as response:
                return response.read().decode("cp1254", errors="replace")
        except (URLError, TimeoutError):
            if attempt == 2:
                raise


def status(day, time, home, away, score):
    """Identify withdrawals using the TFF decisions, never the score alone.

    3–0 ruling from 6 February: https://www.tff.org/default.aspx?ftxtID=39572&pageID=285
    Clubs named by TFF: https://www.tff.org/default.aspx?ftxtID=39836&pageID=285
    """
    withdrawn = {"121", "3672"} if day >= "2023-02-06" else set()
    if {home, away} & withdrawn:
        expected = ("0", "3") if home in withdrawn else ("3", "0")
        check(not time and score == expected and not {home, away} <= withdrawn,
              f"Unexpected award for {home} vs {away} on {day}")
        return "awarded"
    check(re.fullmatch(r"(?:[01]\d|2[0-3]):[0-5]\d", time) and all(g.isdigit() for g in score),
          f"Invalid kickoff or score for {home} vs {away} on {day}")
    return "played"


def parse_week(week, source):
    # The same page also shows the entire season without times. Take only
    # the dedicated weekly results table, with one kickoff field per match.
    games = re.findall(r'<tr class="haftaninMaclariTr">(.*?)</tr>', source, re.S)
    check(len(games) == 9, f"Expected nine league fixtures in week {week}")
    rows = []
    for game in games:
        def field(key):
            values = re.findall(fr'<span [^>]*_{key}"[^>]*>([^<]*)</span>', game)
            check(len(values) == 1, f"Missing or duplicate {key} in week {week}")
            return unescape(values[0]).strip()

        ids = set(re.findall(r"macId=(\d+)", game, re.I))
        check(len(ids) == 1, f"Inconsistent match link in week {week}")
        match_id = ids.pop()
        home, away = re.findall(r"kulupID=(\d+)", game, re.I)
        day = datetime.strptime(field("lblTarih"), "%d.%m.%Y").date().isoformat()
        time = field("lblSaat")
        check("2022-08-01" <= day < "2023-07-01", f"Unexpected season for {match_id}")
        if day >= "2023-01-01":
            check((field("Label4"), field("Label1")) == (CLUBS[home], CLUBS[away]),
                  f"Club names or identifiers changed for {match_id}")
        state = status(day, time, home, away, (field("Label5"), field("Label6")))
        rows.append(dict(match_id=match_id, week=week, date=day, time=time,
                         home_id=home, away_id=away, status=state, url=MATCH.format(match_id)))
    clubs = {r[key] for r in rows for key in ("home_id", "away_id")}
    check(len(clubs) == 18 and clubs <= CLUBS.keys(), f"Inconsistent clubs in week {week}")
    return rows


def calendar(cache=None):
    season = [row for week in range(1, 39) for row in parse_week(week, page(week, cache))]
    check(len({r["match_id"] for r in season}) == 342, "Duplicate match identifier")
    check(len({(r["home_id"], r["away_id"]) for r in season}) == 342, "Duplicate home-away pair")
    # Filtering by date includes the postponed week 14 game played on 26 February.
    rows = [r for r in season if "2023-01-01" <= r["date"] < "2023-07-01"]
    played = [r for r in rows if r["status"] == "played"]
    check(len(rows) == 199 and len(played) == 170, "Expected 170 played and 29 awarded fixtures")
    check(sum("3592" in (r["home_id"], r["away_id"]) for r in played) == 19,
          "Expected 19 played Fenerbahçe league fixtures")
    return sorted(rows, key=lambda r: (r["date"], r["time"], int(r["match_id"])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", type=Path, help="Read existing UTF-8 weekN.html files offline")
    parser.add_argument("--check", action="store_true", help="Verify without writing")
    args = parser.parse_args()
    rows = calendar(args.cache)
    content = StringIO()
    writer = csv.DictWriter(content, fieldnames=FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    if args.check:
        check(OUTPUT.read_text(encoding="utf-8") == content.getvalue(), "fixtures.csv differs from TFF")
    else:
        OUTPUT.write_bytes(content.getvalue().encode("utf-8"))
    print(f"{'Verified' if args.check else 'Wrote'} {len(rows)} fixtures (170 played, 29 awarded).")


if __name__ == "__main__":
    main()
