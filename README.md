# download-ci-cd

Daily NSE / Screener / global index downloader, run by GitHub Actions.

## Run locally
```bash
pip install -r requirements.txt && python -m playwright install chromium
cp /path/to/screener_auth.json .   # gitignored
bash master.sh                      # outputs -> data/YYYYMMDD/
```

## CI
Workflow: `.github/workflows/download.yml`. It runs Mon–Fri at 18:30 IST, and you can also start it from the Actions tab.

Secrets (Settings → Secrets → Actions):
- `SCREENER_AUTH_JSON` – the contents of `screener_auth.json` (refresh it when the session expires)
- `HTTPS_PROXY` (optional) – an India-based proxy, in case NSE blocks GitHub IPs

If NSE returns 401/403 on GitHub runners, register a self-hosted runner and set `runs-on: self-hosted`.

## License
Code: MIT (see LICENSE). Data downloaded by these scripts belongs to NSE India and Screener.in and is subject to their terms of use; the MIT license covers code only.
