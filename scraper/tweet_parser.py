import re

HASHTAG_PATTERN = re.compile(r"#([A-Za-z0-9_]+)")
def extract_hashtags(text: str) -> list[str]:
    if not text:
        return []
    return list(set(HASHTAG_PATTERN.findall(text)))


MENTION_PATTERN = re.compile(r"@([A-Za-z0-9_]{1,15})")
def extract_mentions(text: str) -> list[str]:
    if not text:
        return []
    return list(set(MENTION_PATTERN.findall(text)))


def parse_count(text: str) -> int:
    if not text:
        return 0

    match = re.search(r"([\d,.]+)\s*([km]?)", text.lower())
    if not match:
        return 0

    number, suffix = match.groups()
    number = number.replace(",", "")

    try:
        value = float(number)
        if suffix == "k":
            value *= 1_000
        elif suffix == "m":
            value *= 1_000_000
        return int(value)
    except ValueError:
        return 0


def extract_tweet_id(permalink: str) -> str | None:
    match = re.search(r"/status/(\d+)", permalink)
    return match.group(1) if match else None
