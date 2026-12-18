"""Build data/*.csv from the unitedstates/congress-legislators files in archive/.
    python3 scripts/build.py        (standard library only)

  data/members.csv           one row per person who has served in Congress (bioguide id)
  data/terms.csv             one row per elected or appointed term (House: 2 years; Senate: 6 years)
  data/congress-summary.csv  one row per Congress: members at its start, women, median age, parties

Members at the start of each Congress: those with a term covering the date the Congress first met
(the most common House term start date in the Congress's period) or beginning within 14 days of it;
later replacements are not counted. Congress periods begin on 4 March of each odd year from 1789 to
1933 (1st to 73rd) and 3 January from 1935 (74th on). Age is in whole years on the first-met date,
for members with a known birthday.
The build stops if a record has no bioguide id or terms, a term has no type, start or end, or the
number of current members is implausible.
"""
import csv, datetime as dt, json, pathlib, statistics
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
A = ROOT / "archive"


def fail(msg):
    raise SystemExit(f"build: {msg}")


people = json.load(open(A / "legislators-historical.json")) + json.load(open(A / "legislators-current.json"))
current_ids = {p["id"]["bioguide"] for p in json.load(open(A / "legislators-current.json"))}
if not 500 <= len(current_ids) <= 545:
    fail(f"{len(current_ids)} current members")
D = dt.date.fromisoformat
members, terms = [], []
for p in people:
    bid = p.get("id", {}).get("bioguide")
    if not bid or not p.get("terms"):
        fail(f"record without bioguide id or terms: {p.get('name')}")
    n = p["name"]
    name = n.get("official_full") or " ".join(x for x in (n.get("first"), n.get("middle"), n.get("last"), n.get("suffix")) if x)
    bio = p.get("bio", {})
    ts = sorted(p["terms"], key=lambda t: t["start"])
    for t in ts:
        if t.get("type") not in ("rep", "sen") or not t.get("start") or not t.get("end"):
            fail(f"{bid}: bad term {t}")
        terms.append({"bioguide_id": bid, "name": name, "chamber": "House" if t["type"] == "rep" else "Senate",
                      "start": t["start"], "end": t["end"], "state": t.get("state", ""),
                      "district": t.get("district", "") if t["type"] == "rep" else "",
                      "party": t.get("party", ""), "how": t.get("how", "")})
    members.append({"bioguide_id": bid, "name": name, "birthday": bio.get("birthday", ""), "gender": bio.get("gender", ""),
                    "first_term_start": ts[0]["start"], "last_term_end": ts[-1]["end"],
                    "house_terms": sum(t["type"] == "rep" for t in ts), "senate_terms": sum(t["type"] == "sen" for t in ts),
                    "first_party": ts[0].get("party", ""), "last_party": ts[-1].get("party", ""),
                    "states": ";".join(dict.fromkeys(t.get("state", "") for t in ts)),
                    "currently_serving": "true" if bid in current_ids else "false"})


def congress_start(n):
    year = 1789 + 2 * (n - 1)
    return dt.date(year, 3, 4) if n <= 73 else dt.date(year, 1, 3)


by_id = {m["bioguide_id"]: m for m in members}
latest_start = max(D(t["start"]) for t in terms)
house_starts = [D(t["start"]) for t in terms if t["chamber"] == "House"]
summary = []
n = 1
while congress_start(n) <= latest_start:
    cs, nxt = congress_start(n), congress_start(n + 1)
    # Term start dates in the source are usually the date the Congress first met, which before 1935
    # was often months after 4 March; use the most common House term start in the Congress's period.
    starts = Counter(d for d in house_starts if cs <= d < nxt)
    if not starts:
        break
    first_met = starts.most_common(1)[0][0]
    seated = {}
    for t in terms:
        if D(t["start"]) <= first_met + dt.timedelta(days=14) and D(t["end"]) > first_met:
            seated.setdefault((t["bioguide_id"], t["chamber"]), t)
    ids = {b for b, _ in seated}
    ages = []
    for b in ids:
        bd = by_id[b]["birthday"]
        if bd:
            d = D(bd)
            ages.append(first_met.year - d.year - ((first_met.month, first_met.day) < (d.month, d.day)))
    women = sum(by_id[b]["gender"] == "F" for b in ids)
    # Jefferson's Democratic-Republicans appear as "Republican" in early records; the modern
    # Republican Party dates from 1854, so earlier "Republican" seats count as others.
    parties = [t["party"] if (t["party"] != "Republican" or first_met >= dt.date(1855, 1, 1)) else "Democratic-Republican" for t in seated.values()]
    summary.append({"congress": n, "start_date": cs.isoformat(), "first_met": first_met.isoformat(), "members": len(ids),
                    "house_members": sum(c == "House" for _, c in seated), "senators": sum(c == "Senate" for _, c in seated),
                    "women": women, "women_share": round(100 * women / len(ids), 1),
                    "median_age": (lambda m: int(m) if m == int(m) else m)(statistics.median(ages)) if ages else "", "members_with_birthday": len(ages),
                    "democrats": parties.count("Democrat"), "republicans": parties.count("Republican"),
                    "others": len(parties) - parties.count("Democrat") - parties.count("Republican")})
    n += 1


def write(name, rows):
    with open(ROOT / "data" / name, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    print(f"data/{name}: {len(rows)} rows")


members.sort(key=lambda m: (m["first_term_start"], m["bioguide_id"]))
terms.sort(key=lambda t: (t["start"], t["bioguide_id"], t["chamber"]))
write("members.csv", members)
write("terms.csv", terms)
write("congress-summary.csv", summary)
