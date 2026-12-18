#!/usr/bin/env python3

import requests
from datetime import datetime
from pathlib import Path

DOWNLOAD_DIR = Path("./nse_downloads")
DOWNLOAD_DIR.mkdir(exist_ok=True)

today = datetime.now().strftime("%d%m%Y")

files = {
    f"bulk_{today}.csv":
        "https://nsearchives.nseindia.com/content/equities/bulk.csv",

    f"block_{today}.csv":
        "https://nsearchives.nseindia.com/content/equities/block.csv",

    f"shortselling_{today}.csv":
        f"https://nsearchives.nseindia.com/archives/equities/shortSelling/shortselling_{today}.csv"
}

headers = {
    "User-Agent": (
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/138.0.0.0 Safari/537.36"
    )
}

session = requests.Session()
session.headers.update(headers)

for filename, url in files.items():
    try:
        print(f"Downloading {filename}")

        r = session.get(url, timeout=30)

        if r.status_code == 200:
            outfile = DOWNLOAD_DIR / filename
            outfile.write_bytes(r.content)
            print(f"Saved -> {outfile}")
        else:
            print(f"Failed ({r.status_code}) -> {url}")

    except Exception as e:
        print(f"Error downloading {filename}: {e}")

print("Done")
