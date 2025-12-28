from datetime import datetime, timezone, timedelta

from selenium.webdriver.common.by import By


def is_within_last_hours(timestamp_utc: str, hours: int) -> bool:
    try:
        tweet_time = datetime.fromisoformat(
            timestamp_utc.replace("Z", "+00:00")
        )
        return datetime.now(timezone.utc) - tweet_time <= timedelta(hours=hours)
    except Exception:
        return False


def is_logged_in(driver) -> bool:
    """
    Detects login state by checking for tweet composer or profile elements.
    """
    try:
        driver.find_element(By.XPATH, "//a[@aria-label='Profile']")
        return True
    except Exception:
        return False
