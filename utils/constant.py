HASHTAGS = [
    "#nifty50",
    "#banknifty",
    "#sensex",
    "#intraday"
] # List of hashtags to scrape


TOTAL_TWEETS_TARGET = 2000 # Global tweet target
LOOKBACK_HOURS = 24 # Last 24 hours of tweets
MAX_SCROLLS_PER_HASHTAG = 2 # Max scroll attempts per hashtag
EMPTY_SCROLL_THRESHOLD = 2 # Stop if this many consecutive empty scrolls

RAW_DIR = "data/raw"
PROCESSED_DIR = "data/processed"
COOKIE_PATH = "data/checkpoints/x_cookies.json"

HEADLESS = True  # Run browser in headless mode