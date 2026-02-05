# SEC.gov Alert Lists

This repo contains a small script that pulls recent SEC.gov filings and prints
three lists:

- Companies that released their **10-Q** filings (with links).
- Companies that released their **10-K** filings (with links).
- Companies that released other corporate announcements via **8-K** filings
  (with links).

## Usage

```bash
python3 alert_system.py --limit 10 --user-agent "Your Name your.email@example.com"
```

The SEC requires a descriptive User-Agent that includes contact information.
If you do not pass `--user-agent`, the script uses a placeholder string that you
should update for production usage.

## Notes

- The script uses the SEC Atom feeds for current filings.
- The `--limit` flag controls how many filings appear in each list.
