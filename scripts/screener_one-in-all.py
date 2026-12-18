from playwright.sync_api import sync_playwright
from pathlib import Path
from datetime import datetime
import re

import os
AUTH_FILE = os.environ.get("SCREENER_AUTH_FILE", "screener_auth.json")

BASE_URL = "https://www.screener.in"
EXPLORE_URL = "https://www.screener.in/explore/"

TODAY = datetime.now().strftime("%Y%m%d")

DOWNLOAD_DIR = Path("downloads") / TODAY
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)


def sanitize_filename(name):
    return re.sub(r'[\\/*?:"<>| ]+', "_", name)


def login_if_required(browser):

    if Path(AUTH_FILE).exists():
        print(f"Using existing auth file: {AUTH_FILE}")
        return

    if os.environ.get("CI"):
        raise SystemExit(
            f"Auth file {AUTH_FILE} not found. Set the SCREENER_AUTH_JSON secret."
        )

    print("\nAuth file not found.")
    print("Opening login page...\n")

    context = browser.new_context()

    page = context.new_page()

    page.goto(
        "https://www.screener.in/login/",
        wait_until="domcontentloaded"
    )

    input(
        "\nLogin manually and press ENTER here when complete..."
    )

    context.storage_state(path=AUTH_FILE)

    print(f"\nSaved login state to {AUTH_FILE}")

    context.close()


def discover_screens(context):

    page = context.new_page()

    print("\nDiscovering screeners...")

    page.goto(
        EXPLORE_URL,
        wait_until="domcontentloaded",
        timeout=120000
    )

    page.wait_for_timeout(5000)

    print("Page Title:", page.title())

    links = page.locator("a")

    count = links.count()

    screens = {}

    for i in range(count):

        try:
            href = links.nth(i).get_attribute("href")

            if not href:
                continue

            if "/screens/" not in href:
                continue

            if href.startswith("/"):
                href = BASE_URL + href

            text = links.nth(i).inner_text().strip()

            if not text:
                text = f"screen_{len(screens)+1}"

            screens[href] = text

        except Exception:
            pass

    page.close()

    print(f"\nFound {len(screens)} screeners")

    return screens


def download_screen(context, url, name):

    page = context.new_page()

    print(f"\nOpening: {name}")

    page.goto(
        url,
        wait_until="domcontentloaded",
        timeout=120000
    )

    page.wait_for_timeout(5000)

    export_btn = page.locator("button").filter(has_text="EXPORT")

    if export_btn.count() == 0:

        print(f"EXPORT button not found for {name}")

        page.close()

        return

    try:

        with page.expect_download(timeout=120000) as download_info:
            export_btn.first.click()

        download = download_info.value

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        filename = (
            sanitize_filename(name)
            + "_"
            + timestamp
            + ".csv"
        )

        filepath = DOWNLOAD_DIR / filename

        download.save_as(str(filepath))

        print(f"Downloaded: {filepath}")

    except Exception as e:

        print(f"Failed: {name}")
        print(e)

    page.close()


def main():

    with sync_playwright() as p:

        browser = p.chromium.launch(
            headless=False
        )

        login_if_required(browser)

        context = browser.new_context(
            storage_state=AUTH_FILE,
            accept_downloads=True
        )

        screens = discover_screens(context)

        if not screens:

            print(
                "\nNo screens discovered. Check login or page layout."
            )

            browser.close()
            return

        print("\n========== SCREENERS ==========")

        for idx, (url, name) in enumerate(
            screens.items(),
            start=1
        ):
            print(f"{idx}. {name}")

        print("\n===============================")

        for url, name in screens.items():

            try:
                download_screen(
                    context,
                    url,
                    name
                )

            except Exception as e:

                print(f"Error downloading {name}")
                print(e)

        context.close()

        browser.close()

    print("\nAll downloads completed.")


if __name__ == "__main__":
    main()
