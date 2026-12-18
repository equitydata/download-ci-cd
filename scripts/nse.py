#!/usr/bin/env python3

import time
import json
import csv
import argparse
from datetime import datetime

import pandas as pd
import requests

from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By


def sanitize_filename(name):
    return (
        name.replace(" ", "_")
        .replace(":", "_")
        .replace("/", "_")
        .replace("&", "and")
    )


def get_date_time():
    # Returns date and time formatted as YYYYMMDD_HHMMSS
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def get_all_indices():

    print("Downloading master index list...")

    session = requests.Session()

    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/136.0.0.0 Safari/537.36"
        ),
        "Accept": "application/json,text/plain,*/*",
        "Accept-Language": "en-US,en;q=0.9",
        "Referer": "https://www.nseindia.com/",
    }

    session.get(
        "https://www.nseindia.com/",
        headers=headers,
        timeout=30,
    )

    response = session.get(
        "https://www.nseindia.com/api/allIndices",
        headers=headers,
        timeout=30,
    )

    response.raise_for_status()

    data = response.json()

    df = pd.DataFrame(data["data"])

    master_file = f"NSE_ALL_INDICES_{get_date_time()}.csv"

    df.to_csv(master_file, index=False)

    print(f"Saved: {master_file}")
    print(f"Rows : {len(df)}")

    if "index" not in df.columns:
        raise Exception(
            f"Column 'index' not found. "
            f"Columns available: {list(df.columns)}"
        )

    indexes = (
        df["index"]
        .dropna()
        .astype(str)
        .str.strip()
        .tolist()
    )

    return indexes


def download_nse_csv(symbols):

    print("\nInitializing Chrome...")

    options = Options()

    options.add_argument("--headless")
    options.add_argument("--disable-gpu")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    options.add_argument(
        "user-agent=Mozilla/5.0 "
        "(Macintosh; Intel Mac OS X 10_15_7) "
        "AppleWebKit/537.36 "
        "(KHTML, like Gecko) "
        "Chrome/136.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(options=options)

    try:

        print("Establishing NSE session...")

        driver.get("https://www.nseindia.com/")
        time.sleep(5)

        total = len(symbols)

        for i, index_symbol in enumerate(symbols, start=1):

            print("\n" + "=" * 80)
            print(f"[{i}/{total}] {index_symbol}")
            print("=" * 80)

            encoded_symbol = (
                index_symbol
                .replace(" ", "%20")
                .replace("/", "%2F")
                .replace(":", "%3A")
            )

            api_url = (
                "https://www.nseindia.com/api/"
                f"equity-stock-indices?index={encoded_symbol}"
            )

            print(api_url)

            try:

                driver.get(api_url)

                time.sleep(2)

                try:
                    raw_json = (
                        driver.find_element(
                            By.TAG_NAME,
                            "pre"
                        ).text
                    )
                except Exception:
                    raw_json = (
                        driver.find_element(
                            By.TAG_NAME,
                            "body"
                        ).text
                    )

                if not raw_json.strip():
                    print("Empty response")
                    continue

                try:
                    data_obj = json.loads(raw_json)
                except Exception:
                    print(
                        "Invalid JSON returned by NSE."
                    )
                    print(
                        raw_json[:300]
                    )
                    continue

                if (
                    "data" not in data_obj
                    or len(data_obj["data"]) == 0
                ):
                    print(
                        "No constituent data found."
                    )
                    continue

                records = data_obj["data"]

                filename = (
                    f"{sanitize_filename(index_symbol)}"
                    f"_{get_date_time()}.csv"
                )

                headers = [
                    "SYMBOL",
                    "OPEN",
                    "HIGH",
                    "LOW",
                    "PREV. CLOSE",
                    "LTP",
                    "INDICATIVE CLOSE",
                    "CHNG",
                    "%CHNG",
                    "VOLUME (shares)",
                    "VALUE (₹ Crores)",
                    "52W H",
                    "52W L",
                    "30 D %CHNG"
                ]

                with open(
                    filename,
                    mode="w",
                    newline="",
                    encoding="utf-8"
                ) as f:

                    writer = csv.writer(f)

                    writer.writerow(headers)

                    for item in records:

                        value_rs = item.get(
                            "totalTradedValue"
                        )

                        if value_rs is not None:
                            value_crores = round(
                                value_rs / 10000000.0,
                                2
                            )
                        else:
                            value_crores = "-"

                        writer.writerow([
                            item.get("symbol", "-"),
                            item.get("open", "-"),
                            item.get("dayHigh", "-"),
                            item.get("dayLow", "-"),
                            item.get(
                                "previousClose",
                                "-"
                            ),
                            item.get(
                                "lastPrice",
                                "-"
                            ),
                            item.get(
                                "stockIndClosePrice",
                                "-"
                            ),
                            item.get(
                                "change",
                                "-"
                            ),
                            item.get(
                                "pChange",
                                "-"
                            ),
                            item.get(
                                "totalTradedVolume",
                                "-"
                            ),
                            value_crores,
                            item.get(
                                "yearHigh",
                                "-"
                            ),
                            item.get(
                                "yearLow",
                                "-"
                            ),
                            item.get(
                                "perChange30d",
                                "-"
                            )
                        ])

                print(
                    f"Saved: {filename}"
                )

            except Exception as e:
                print(
                    f"Failed: {index_symbol}"
                )
                print(e)

    finally:

        driver.quit()

        print(
            "\nChrome session closed."
        )


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--all",
        action="store_true",
        help="Download all NSE indices"
    )

    parser.add_argument(
        "symbols",
        nargs="*",
        help="Specific indices"
    )

    args = parser.parse_args()

    if args.all:

        indexes = get_all_indices()

        print(
            f"\nFound {len(indexes)} indexes"
        )

        print("\nFirst 10:")

        for idx in indexes[:10]:
            print(idx)

        download_nse_csv(indexes)

    elif args.symbols:

        download_nse_csv(args.symbols)

    else:

        download_nse_csv(
            ["NIFTY 50"]
        )


if __name__ == "__main__":
    main()
