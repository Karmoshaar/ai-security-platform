"""Rule-based link analysis.

This part is NOT machine learning: it is a transparent set of rules that explains
why a link looks risky. It only inspects the text of the URL and never opens it.
"""
import ipaddress
import re
from urllib.parse import urlsplit

URL_PATTERN = re.compile(r"(?:https?://|www\.)[^\s<>\"'،؛]+", re.IGNORECASE)
TRAILING_PUNCTUATION = ".,;:!?)]}»\"'؟"
SUSPICIOUS_THRESHOLD = 50

# Brand -> domains that really belong to it.
BRANDS = {
    "paypal": ("paypal.com", "paypal.me"),
    "apple": ("apple.com",),
    "icloud": ("icloud.com",),
    "microsoft": ("microsoft.com",),
    "google": ("google.com",),
    "amazon": ("amazon.com", "amazon.sa", "amazon.ae", "amazon.eg", "amazon.de", "amazon.co.uk"),
    "facebook": ("facebook.com",),
    "instagram": ("instagram.com",),
    "whatsapp": ("whatsapp.com",),
    "netflix": ("netflix.com",),
    "dhl": ("dhl.com", "dhl.de"),
    "aramex": ("aramex.com",),
}
RISKY_TLDS = {
    "xyz", "top", "click", "tk", "ml", "ga", "cf", "gq", "icu", "buzz",
    "win", "vip", "live", "shop", "site", "work", "rest", "cam", "zip", "mov",
}
SHORTENERS = {"bit.ly", "tinyurl.com", "t.ly", "is.gd", "cutt.ly", "rb.gy", "goo.gl", "ow.ly"}
SENSITIVE_WORDS = ("login", "signin", "verify", "secure", "account", "update", "password", "confirm", "wallet", "bank")
# Common look-alike substitutions, e.g. paypa1 -> paypal.
LOOKALIKES = str.maketrans({"0": "o", "1": "l", "3": "e", "4": "a", "5": "s"})


def _belongs_to(host: str, domain: str) -> bool:
    return host == domain or host.endswith("." + domain)


def _is_ip(host: str) -> bool:
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def analyze_url(url: str) -> dict:
    try:
        parts = urlsplit(url if "://" in url else "http://" + url)
        host = (parts.hostname or "").lower()
    except ValueError:
        return {"url": url, "risk_score": 60.0, "is_suspicious": True, "reasons": ["صيغة الرابط غير صالحة"]}

    score = 0
    reasons: list[str] = []

    def add(points: int, reason: str) -> None:
        nonlocal score
        score += points
        reasons.append(reason)

    if _is_ip(host):
        add(50, "الرابط يستخدم عنوان IP بدلاً من اسم موقع")
    if "@" in parts.netloc:
        add(50, "الرابط يحتوي على الرمز @ لإخفاء الموقع الحقيقي")
    if "xn--" in host or not host.isascii():
        add(40, "اسم الموقع يحتوي على أحرف قد تشبه أحرفاً أخرى")

    for brand, official in BRANDS.items():
        if any(_belongs_to(host, domain) for domain in official):
            continue
        labels = re.split(r"[.\-]", host)
        if brand in labels:
            add(50, f"يستخدم اسم {brand} لكنه ليس موقعها الرسمي")
            break
        if brand in [label.translate(LOOKALIKES) for label in labels]:
            add(60, f"اسم الموقع يقلّد {brand} بأحرف متشابهة")
            break

    tld = host.rsplit(".", 1)[-1]
    if tld in RISKY_TLDS:
        add(25, f"نطاق ‎.{tld} يُستخدم كثيراً في الروابط الاحتيالية")
    if any(_belongs_to(host, domain) for domain in SHORTENERS):
        add(30, "رابط مختصر يخفي الوجهة الحقيقية")

    official_site = any(_belongs_to(host, d) for domains in BRANDS.values() for d in domains)
    target = f"{host}{parts.path}".lower()
    found = [word for word in SENSITIVE_WORDS if word in target]
    if found and not official_site:
        add(20, "يحتوي على كلمات حساسة: " + "، ".join(found[:3]))
    if host.count("-") >= 2 or host.count(".") >= 4:
        add(15, "اسم الموقع طويل أو معقد بشكل غير معتاد")
    if parts.scheme.lower() == "http":
        add(10, "الاتصال غير مشفّر (http)")

    score = min(100, score)
    return {
        "url": url,
        "risk_score": float(score),
        "is_suspicious": score >= SUSPICIOUS_THRESHOLD,
        "reasons": reasons,
    }


def analyze_urls(text: str, limit: int = 10) -> list[dict]:
    urls = (match.rstrip(TRAILING_PUNCTUATION) for match in URL_PATTERN.findall(text))
    unique = list(dict.fromkeys(url for url in urls if url))
    return [analyze_url(url) for url in unique[:limit]]
