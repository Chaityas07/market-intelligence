from scraper.twitter_scraper import TwitterScraper
from storage.parquet_writer import convert_jsonl_to_parquet

if __name__ == "__main__":
    scraper = TwitterScraper()
    try:
        scraper.run()
    finally:
        scraper.driver.quit()
        print("[INFO] Finalizing parquet files...")
