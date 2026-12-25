import re


def clean_title(title: str) -> str:
    if not title:
        return "بدون عنوان"

    title = re.sub(r'[^\w\s\-\.]', '', title)
    title = re.sub(r'\s+', ' ', title).strip()

    if len(title) > 100:
        title = title[:97] + "..."

    return title


def truncate_text(text: str, max_length: int = 80) -> str:
    if not text:
        return ""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def is_valid_url(url: str) -> bool:
    if not url:
        return False

    patterns = [
        r'^https?://',
        r'pornhub\.com',
        r'xvideos\.com',
        r'xnxx\.com',
    ]

    return any(re.search(p, url) for p in patterns)
