import time
import random
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from datetime import datetime, timezone

from scraper.browser_manager import get_driver
from scraper.cookie_manager import load_cookies, save_cookies
from scraper.tweet_parser import extract_tweet_id, parse_count, extract_mentions, extract_hashtags

from utils.constant import (
    HASHTAGS,
    TOTAL_TWEETS_TARGET,
    LOOKBACK_HOURS,
    MAX_SCROLLS_PER_HASHTAG,
    EMPTY_SCROLL_THRESHOLD,
    HEADLESS
)
from utils.utils import is_within_last_hours, is_logged_in

from storage.parquet_writer import write_tweet, convert_jsonl_to_parquet
from storage.checkpoint_manager import (
    get_last_timestamp,
    update_last_timestamp
)


class TwitterScraper:
    def __init__(self):
        self.run_date = datetime.now(timezone.utc).strftime("%Y-%m-%d")

        self.driver = get_driver(headless=HEADLESS)
        self.driver.get("https://x.com")
        time.sleep(5)

        # load cookies
        cookies_loaded = load_cookies(self.driver)
        if cookies_loaded:
            self.driver.refresh()
            time.sleep(5)

        # check login status
        if not is_logged_in(self.driver):
            if HEADLESS:
                raise RuntimeError(
                    "Not logged in and running headless. "
                    "Please run once with HEADLESS=False and log in manually."
                )
            else:
                print("[ACTION REQUIRED] Please log in to Twitter/X manually.")
                input("Press ENTER after login...")
                save_cookies(self.driver)
        else:
            # Only save cookies if we confirmed login
            save_cookies(self.driver)

    # Open the search page for a given hashtag
    def open_search(self, hashtag: str):
        query = hashtag.replace("#", "%23")
        url = f"https://x.com/search?q={query}&f=live"
        self.driver.get(url)

        if not self._wait_for_timeline():
            print("[WARN] Timeline failed to load")

    # Scroll the timeline and collect tweets
    def scroll_and_collect(self, scrolls: int):
        collected = []
        seen_ids = set()

        retry_used = False
        empty_initial_scrolls = 0

        for i in range(scrolls):
            print(f"[INFO] Scrolling {i + 1}/{scrolls}")

            # Handle potential error overlays (rate limits)
            if self._handle_error_overlay():
                if retry_used:
                    print("[FATAL] Rate limit suspected")
                    return collected, True
                retry_used = True
                time.sleep(5)
                continue

            tweets = self.driver.find_elements(By.XPATH, "//article")
            new_found = 0

            # Parse each tweet found
            for tweet in tweets:
                try:
                    link = tweet.find_element(
                        By.XPATH, ".//a[contains(@href, '/status/')]"
                    ).get_attribute("href")

                    tweet_id = extract_tweet_id(link)
                    if not tweet_id or tweet_id in seen_ids:
                        continue

                    seen_ids.add(tweet_id)
                    new_found += 1

                    text = tweet.find_element(By.XPATH, ".//div[@lang]").text
                    # ---- Username ----
                    username = None
                    try:
                        spans = tweet.find_elements(By.XPATH, ".//span")
                        for span in spans:
                            usernameTemp = span.text.strip()
                            if usernameTemp.startswith("@") and len(usernameTemp) > 1:
                                username = usernameTemp[1:]  # remove @
                                break
                    except Exception:
                        pass
                    # ---- Mentions and Hashtags----
                    mentions = extract_mentions(text)
                    hashtags = extract_hashtags(text)
                    timestamp_utc = tweet.find_element(
                        By.XPATH, ".//time"
                    ).get_attribute("datetime")

                    replies = retweets = likes = views = 0
                    group = tweet.find_element(By.XPATH, ".//div[@role='group']")
                    label = group.get_attribute("aria-label") or ""

                    # ---- Engagement Metrics ----
                    for part in label.lower().split(","):
                        if "reply" in part:
                            replies = parse_count(part)
                        elif "repost" in part:
                            retweets = parse_count(part)
                        elif "like" in part:
                            likes = parse_count(part)
                        elif "view" in part:
                            views = parse_count(part)

                    # ---- Collect Tweet Data ----
                    collected.append({
                        "tweet_id": tweet_id,
                        "username": username,
                        "text": text,
                        "timestamp_utc": timestamp_utc,
                        "mentions": mentions,
                        "hashtags": hashtags,
                        "likes": likes,
                        "retweets": retweets,
                        "replies": replies,
                        "views": views,
                        "permalink": link
                    })

                except Exception:
                    continue

            if new_found == 0 and not collected:
                empty_initial_scrolls += 1
                if empty_initial_scrolls >= EMPTY_SCROLL_THRESHOLD:
                    print("[FATAL] Dead timeline detected")
                    return collected, True

            self.driver.execute_script(
                "window.scrollTo(0, document.body.scrollHeight);"
            )
            time.sleep(1.8 + random.random() * 1.2)

        return collected, False

    def run(self):
        total_collected = 0
        rate_limit_hit = False

        try:

            for hashtag in HASHTAGS:
                if total_collected >= TOTAL_TWEETS_TARGET:
                    break

                print(f"\n[INFO] Hashtag: {hashtag}")
                last_ts = get_last_timestamp(hashtag)

                self.open_search(hashtag)
                tweets, stop_all = self.scroll_and_collect(
                    MAX_SCROLLS_PER_HASHTAG
                )

                if stop_all:
                    rate_limit_hit = True
                    break

                newest_ts = last_ts
                stored = 0

                for tweet in tweets:
                    if not is_within_last_hours(
                            tweet["timestamp_utc"], LOOKBACK_HOURS
                    ):
                        continue

                    if last_ts and tweet["timestamp_utc"] <= last_ts:
                        continue

                    write_tweet(hashtag, tweet, self.run_date)
                    stored += 1
                    total_collected += 1

                    if not newest_ts or tweet["timestamp_utc"] > newest_ts:
                        newest_ts = tweet["timestamp_utc"]

                    if total_collected >= TOTAL_TWEETS_TARGET:
                        break

                if stored > 0 and newest_ts:
                    update_last_timestamp(hashtag, newest_ts)

                print(
                    f"[INFO] Stored {stored} tweets "
                    f"(total={total_collected})"
                )

        finally:
            print("[INFO] Finalizing parquet files...")
            convert_jsonl_to_parquet()
            save_cookies(self.driver)
            print("[INFO] Exit clean")

    def _handle_error_overlay(self) -> bool:
        try:
            error = self.driver.find_elements(
                By.XPATH,
                "//span[contains(text(),'Something went wrong')]"
            )
            if not error:
                return False

            retry = self.driver.find_elements(
                By.XPATH,
                "//button//span[text()='Retry']/ancestor::button"
            )
            if retry:
                retry[0].click()
                return True

            return True
        except Exception:
            return False

    def _wait_for_timeline(self, timeout: int = 20) -> bool:
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.presence_of_element_located((By.XPATH, "//article"))
            )
            time.sleep(3 + random.random() * 2)
            return True
        except Exception:
            return False
