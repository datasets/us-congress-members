"""Download the unitedstates/congress-legislators data files into archive/.
    python3 scripts/fetch.py        (standard library only)

legislators-historical.json and legislators-current.json from
https://unitedstates.github.io/congress-legislators/ (CC0; updated as members change). The two
files (about 15 MB) are not committed (see .gitignore); archive/sources.json records their URLs,
sizes and sha256, and the upstream repository's git history holds every version.
Requests carry an identified User-Agent with a project contact; no personal details.
"""
import datetime, hashlib, json, pathlib, time, urllib.request

ARCHIVE = pathlib.Path(__file__).resolve().parent.parent / "archive"
UA = "datahub-commons-refresh/1.0 (+https://github.com/datasets; hello@datahub.io)"
BASE = "https://unitedstates.github.io/congress-legislators/"

files = []
for name in ("legislators-historical.json", "legislators-current.json"):
    for attempt in range(1, 6):
        try:
            with urllib.request.urlopen(urllib.request.Request(BASE + name, headers={"User-Agent": UA}), timeout=120) as r:
                body = r.read()
            break
        except Exception as e:  # noqa: BLE001 - retry network errors, then fail loudly
            if attempt == 5:
                raise SystemExit(f"fetch: {BASE + name}: {e}")
            time.sleep(10 * attempt)
    json.loads(body)  # must parse
    (ARCHIVE / name).write_bytes(body)
    files.append({"name": name, "url": BASE + name, "bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()})
meta = {"retrieved": datetime.date.today().isoformat(), "userAgent": UA, "files": files}
(ARCHIVE / "sources.json").write_text(json.dumps(meta, indent=2) + "\n")
print(", ".join(f"{f['name']} {f['bytes']} bytes" for f in files))
