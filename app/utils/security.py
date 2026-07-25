from __future__ import annotations

import re

# Oddiy spam/flood belgilari: takrorlangan belgi, ortiqcha ko'p link
_REPEATED_CHAR = re.compile(r"(.)\1{9,}")          # 10+ marta takrorlangan belgi
_URL_PATTERN = re.compile(r"https?://\S+")


def looks_like_spam(text: str) -> bool:
    if _REPEATED_CHAR.search(text):
        return True
    if len(_URL_PATTERN.findall(text)) >= 3:       # 3+ ta link bitta xabarda
        return True
    return False


def escape_html(text: str) -> str:
    return (
        text.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )
