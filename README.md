# Job Market Radar

A scraper and grader that finds truly entry-level roles (SDR/BDR, solutions and implementation, customer success, analyst, data) in NYC and remote US. It pulls from five sources, dedupes across them, reads each description to catch hidden experience requirements, and writes a ranked list plus a JSON feed for a dashboard.

One run sees about 5,800 postings and keeps about 4,200 after dedupe. Of those, roughly 2,600 grade as Fit or Stretch. The final filter cuts that to a short list of about 500.

## Pipeline

| Step | Script | Output |
|---|---|---|
| LinkedIn guest API sweep (past month, entry/associate, NYC + remote) | `li_scan.py` | `li_raw.json` |
| Pull each LinkedIn description, applicant count, comp | `li_det.py` | `li_det.json` |
| Greenhouse + Lever boards for the companies in `ats_slugs.txt` | `gh_scan.py` | `gh_raw.json` |
| Ashby boards (slugs discovered from earlier caches) | `ashby.py` | `ashby.json` |
| Built In NYC listing + detail pages | `bi_all.py`, `bi_fix.py` (uses `bics_lib.py`) | `bi_raw.json` |
| YC companies hiring in NYC + their job pages | `ycco.py`, `ycjobs.py` | `yc_ny_jobs.json` |
| Merge, dedupe, classify, grade | `all_roles.py` (uses `roles_lib.py`) | `out/roles.json`, `out/excluded.json` |
| Data-role sweep over the ATS and YC caches | `ds_scan.py` | `ds_roles.json` |
| Final filter and score | `final_list.py` | `final_keep.json` |
| Write the ranked list (NYC first, remote separate) | `write_list.py` | `out/entry-level-*.md`, `.csv` |

`roles_lib.py` holds the classifier: role family, seniority, NYC vs remote, new-grad signals, and `years()`, which reads "N+ years" asks in context. The context check keeps real experience asks ("3+ years of B2B sales experience") and skips false hits like "founded 10 years ago," "4-year vesting," or "serving customers for 20 years."

`final_list.py` keeps Fit roles posted within 45 days with no 1+ year ask. It drops senior and enterprise titles, staffing firms, insurance and MLM-style listings. It also checks each LinkedIn "remote" row against the description text, because LinkedIn's remote filter lets through many on-site and hybrid jobs.

## Run

Python 3.11+ and `curl` on PATH. No API keys.

```bash
mkdir run && cd run                      # caches land in the working directory
curl -s https://www.ycombinator.com/companies -o ycco.html
cp ../ats_slugs.txt .
python ../li_scan.py && python ../li_det.py
python ../gh_scan.py && python ../ashby.py
python ../bi_all.py && python ../bi_fix.py
python ../ycco.py && python ../ycjobs.py
python ../all_roles.py && python ../ds_scan.py
python ../final_list.py && python ../write_list.py
```

Environment variables:

- `RADAR_OUT`: output folder. Defaults to `out/`.
- `RADAR_TRACKER`: optional path to an application tracker CSV with `company`, `role`, `stage`, `applied`, `next_action`, `next_date` columns. When it is set, roles already in the tracker are flagged and dropped from the final list, and `pipeline.csv` is written.

`write_list.py` contains a hand-picked shortlist (dict `P`) from one run. Edit it for your own picks.

The scrapers use public, unauthenticated pages and pause between requests. Keep request rates low.
