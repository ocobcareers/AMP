# How the mentor page gets its data

The student page updates itself. There is no sync to run for everyday changes.

```
Internal tracker  --IMPORTRANGE-->  External sheet (Mentors tab)  --Publish to web CSV-->  alumni-mentors.html
(staff edit here)                   (public columns only)                                  (loads the CSV on every visit)
```

## The pieces

| Piece | Where |
|---|---|
| Internal tracker (staff edit here) | Sheet ID `1Yrgp_y4EOEUEAmwDXEItWCSNgBEFO6svOCvXZzVFUMY` |
| External sheet (owned by the OCOB careers account) | Sheet ID `18SK5Um7uIqe4kVu7d20jEQYfTawVRtBp0zcB-Hfr44U` |
| Published CSV of the external Mentors tab | `SHEET_CSV_URL` in `alumni-mentors.html` (`2PACX-1vQwyHy3k...`) |
| Live page (GitHub Pages, `main` branch) | https://ocobcareers.github.io/AMP/alumni-mentors.html |
| Repo | https://github.com/ocobcareers/AMP |

`index.html` just redirects to `alumni-mentors.html`.

## Everyday updates

1. Edit the internal tracker (Mentor Capacity or Mentor Details).
2. The external sheet picks up the change through IMPORTRANGE (usually within a minute).
3. Google refreshes the published CSV about every 5 minutes.
4. The next time a student loads the page, they see the change.

To **hide a mentor**, check "Hide from Student Page" on the internal Mentor Capacity tab.
To **mark a mentor on leave**, check "On Leave" on the same tab.

## Changing the page itself

Edit `alumni-mentors.html`, commit, and push `main`. GitHub Pages redeploys in about a minute.

## How the external sheet is wired

- Hidden tabs **Import - Capacity** and **Import - Details** use IMPORTRANGE formulas in row 1 that
  point at the internal tracker's ID.
  - Capacity pulls Mentor Capacity A, C:D, H (status, with spot counts removed: "3 OPEN" becomes
    "OPEN", "OVERBOOKED" becomes "FULL"), and J:K (On Leave, Hide from Student Page). Column I is
    Pairing Factors (private), so never widen this range to include it.
  - Details pulls Mentor Details A, E, F, S, J, K, G, M (name, job title, company, LinkedIn,
    industries, concentrations, bio, affinities). Coach Type was removed in Dec 2026.
- The **Mentors** tab filters out hidden mentors and joins the two import tabs. Its columns are:
  Mentor, Role, Company, Status, On Leave, LinkedIn, Industries, Concentrations, Bio, Affinities.

**If the internal tracker is ever replaced by a copy**, change the ID in every IMPORTRANGE formula on
both import tabs. Then open each import tab and click **Allow access** once. Until you do, the
Mentors tab says "Waiting for access".

**If the external sheet is ever replaced**, publish its Mentors tab (File > Share > Publish to web >
Mentors > CSV), put the new link in `SHEET_CSV_URL`, and push.

## Privacy rules (never break these)

- Never read the **Mentee Matches** tab (student names and emails).
- Never read email columns, **Notes**, **Pairing Factors**, **Preferred Communication**, or **Experience Level**.
- Never show spot counts (capacity, matched, available). Students see only Open / Full / Not taking mentees.
- Only the columns listed above may reach the external sheet or the page.

## Troubleshooting

- **Page shows an old list:** the page falls back to a backup list built into the file (`const MENTORS = ...`)
  when the CSV fails to load or the sheet is mid-refresh. Open the `SHEET_CSV_URL` link in a browser
  to check that it returns the mentor list.
- **Mentors tab says "Waiting for access" or shows `#REF!`:** see "If the internal tracker is ever
  replaced" above.

## Backup list (rarely needed)

The backup list inside `alumni-mentors.html` only shows if the live CSV can't load. The old scripts
that rebuilt it (`from_sheet_export.py`, `build_page.py`) were written for the earlier sheet layout and
no longer match. Update them before using them. `exclude.json` is an old hide list that only those
scripts read. The live page ignores it, so use the "Hide from Student Page" checkbox instead.
