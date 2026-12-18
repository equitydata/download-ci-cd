import sys
import os
from datetime import datetime
import pandas as pd
from playwright.sync_api import sync_playwright

def scrape_global_indices():
    print("Initializing headless browser context...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        page = context.new_page()
        
        url = "https://in.investing.com/indices/major-indices"
        print(f"Navigating to {url}...")
        
        try:
            page.goto(url, wait_until="domcontentloaded", timeout=45000)
            
            print("Waiting for data tables to populate...")
            page.wait_for_selector("table tbody tr", timeout=15000)
            
            print("Parsing table structural data...")
            
            headers = ["Name", "Last", "High", "Low", "Chg.", "Chg. %", "Time"]
            rows_data = []
            
            row_elements = page.query_selector_all("table tbody tr")
            
            for row in row_elements:
                cells = [td.inner_text().strip() for td in row.query_selector_all("td")]
                clean_cells = [c for c in cells if c != ""]
                
                if clean_cells:
                    final_row = clean_cells[:7]
                    if len(final_row) == 7:
                        rows_data.append(final_row)
            
            if not rows_data:
                print("Error: Could not extract valid 7-column rows from table.")
                sys.exit(1)
                
            df = pd.DataFrame(rows_data, columns=headers)
            df["Name"] = df["Name"].str.replace(r"\n+", " ", regex=True)
            
            # Generate filename with _date_time (YYYYMMDD_HHMMSS)
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_filename = f"major_global_indices_{timestamp}.csv"
            
            df.to_csv(output_filename, index=False)
            
            print("\n=== Success! Data Sample ===")
            print(df.head(10).to_string(index=False))
            print("============================\n")
            print(f"Saved {len(df)} index rows to: {os.path.abspath(output_filename)}")
            
        except Exception as e:
            print(f"\nAn error occurred during execution: {str(e)}")
            sys.exit(1)
        finally:
            browser.close()

if __name__ == "__main__":
    scrape_global_indices()
