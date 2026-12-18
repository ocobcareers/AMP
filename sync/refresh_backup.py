#!/usr/bin/env python3
"""Refresh the backup mentor list inside alumni-mentors.html from the live published sheet.

Usage:  python3 sync/refresh_backup.py

The page normally loads mentors live. The backup list is only used if that fails,
but it should still be current. This reads the same public CSV the page reads
(public columns only) and rewrites the MENTORS list and SYNCED_AT.
Fields the sheet doesn't have (domain, photo, roles) are kept from the old backup.
"""
import csv, io, json, re, datetime, pathlib, subprocess

PAGE = pathlib.Path(__file__).resolve().parent.parent / "alumni-mentors.html"

def clean(s): return re.sub(r"\s+", " ", str(s or "")).strip()
def split_list(s): return [clean(x) for x in str(s or "").split(",") if clean(x)]
def linkedin_url(s):
    m = re.search(r"linkedin(?:\.com)?/in/([A-Za-z0-9\-_%]+)", str(s or ""), re.I)
    return f"https://www.linkedin.com/in/{m.group(1)}/" if m else ""

html = PAGE.read_text()
url = re.search(r'const SHEET_CSV_URL = "([^"]+)"', html).group(1)
text = subprocess.run(["curl", "-sfL", "--max-time", "30", url], capture_output=True, check=True).stdout.decode("utf-8")   # curl: uses the Mac's certificates
rows = list(csv.reader(io.StringIO(text)))
head = [clean(h).lower() for h in rows[0]]
g = lambda r, k: r[head.index(k)] if k in head and head.index(k) < len(r) else ""

line = next(l for l in html.split("\n") if l.startswith("const MENTORS = "))
old = {m["name"]: m for m in json.loads(line[len("const MENTORS = "):].rstrip().rstrip(";"))}

out = []
for r in rows[1:]:
    name = clean(g(r, "mentor"))
    if not name: continue
    status, prev = g(r, "status"), old.get(name, {})
    out.append({
        "name": name, "role": clean(g(r, "role")), "company": clean(g(r, "company")),
        "domain": prev.get("domain", ""), "linkedin": linkedin_url(g(r, "linkedin")),
        "industries": split_list(g(r, "industries")), "concentrations": split_list(g(r, "concentrations")),
        "roles": prev.get("roles", []), "affinities": split_list(g(r, "affinities")),
        "coachType": clean(g(r, "coach type")),
        "bio": [clean(p) for p in re.split(r"\n\s*\n", str(g(r, "bio")).strip()) if clean(p)],
        "photo": prev.get("photo", ""),
        "paused": clean(g(r, "on leave")).lower() == "true" or "ON LEAVE" in status.upper(),
        "open": "OPEN" in status.upper(),
    })
out.sort(key=lambda m: m["name"])
if len(out) < 10 or any(re.search(r"waiting for access|allow access|#ref|#n/a|loading", m["name"], re.I) for m in out):
    raise SystemExit("Sheet looks mid-refresh; try again in a minute. Nothing changed.")

now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
html = html.replace(line, "const MENTORS = " + json.dumps(out, ensure_ascii=False) + ";")
html = re.sub(r'const SYNCED_AT ?="[^"]*";', f'const SYNCED_AT ="{now}";', html)
PAGE.write_text(html)
added = sorted(set(m["name"] for m in out) - set(old)); removed = sorted(set(old) - set(m["name"] for m in out))
print(json.dumps({"mentors": len(out), "open": sum(m["open"] and not m["paused"] for m in out), "added": added, "removed": removed, "synced_at": now}))
