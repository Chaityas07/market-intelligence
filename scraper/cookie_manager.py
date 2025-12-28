import pickle
import os

COOKIE_FILE = "data/state/cookies.pkl"


def load_cookies(driver) -> bool:
    if not os.path.exists(COOKIE_FILE):
        return False

    with open(COOKIE_FILE, "rb") as f:
        cookies = pickle.load(f)

    for cookie in cookies:
        cookie.pop("sameSite", None)
        driver.add_cookie(cookie)

    return True


def save_cookies(driver):
    cookies = driver.get_cookies()
    if not cookies:
        return

    os.makedirs(os.path.dirname(COOKIE_FILE), exist_ok=True)
    with open(COOKIE_FILE, "wb") as f:
        pickle.dump(cookies, f)
