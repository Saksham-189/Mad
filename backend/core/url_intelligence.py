import re
from ipaddress import ip_address
from urllib.parse import unquote, urlsplit

import idna


MAX_URL_LENGTH = 5000
URL_PATTERN = re.compile(r"""(?<![\w@])(?:https?://|www\.)[^\s<>"'\x60]+""", re.IGNORECASE)
DNS_LABEL = re.compile(r"[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?")
CREDENTIAL_WORDS = re.compile(r"\b(?:login|log[\s_-]+in|signin|sign[\s_-]+in|verify|password|otp|banking)\b")
ACCOUNT_WORDS = re.compile(r"\b(?:account|update|secure|support)\b")
SHORTENERS = (
    "bit.ly", "tinyurl.com", "goo.gl", "t.co", "ow.ly",
    "is.gd", "buff.ly", "adf.ly", "bit.do", "cutt.ly",
)


def extract_urls(text: str) -> list[str]:
    urls = []
    for match in URL_PATTERN.finditer(text or ""):
        url = match.group().rstrip(".,;!?")
        for opening, closing in ("()", "[]", "{}"):
            while url.endswith(closing) and url.count(closing) > url.count(opening):
                url = url[:-1]
        urls.append(url)
    return list(dict.fromkeys(urls))


def analyze_url(value: str) -> dict:
    url = value.strip()
    if not url or len(url) > MAX_URL_LENGTH or any(
        char.isspace() or ord(char) < 32 or char in '\\<>"' for char in url
    ):
        raise ValueError("Enter a valid HTTP or HTTPS URL.")

    try:
        has_scheme = re.match(r"^[a-z][a-z0-9+.-]*://", url, re.IGNORECASE)
        parsed = urlsplit(url if has_scheme else f"https://{url}")
        if parsed.scheme not in ("http", "https") or not parsed.hostname:
            raise ValueError
        hostname = parsed.hostname.removesuffix(".")
        if "%" in hostname:
            raise ValueError
        port = parsed.port
        try:
            address = ip_address(hostname)
        except ValueError:
            address = None
            hostname = idna.encode(hostname, uts46=True).decode("ascii").removesuffix(".")
            labels = hostname.split(".")
            if len(hostname) > 253 or len(labels) < 2 or not all(DNS_LABEL.fullmatch(label) for label in labels):
                raise ValueError
            if labels[-1].isdigit():
                raise ValueError
    except ValueError:
        raise ValueError("Enter a valid HTTP or HTTPS URL with a domain or IP address.") from None

    signals: list[tuple[float, str]] = []
    if parsed.username is not None:
        signals.append((0.75, "Text before an @ sign can hide the actual destination."))
    if address:
        signals.append((0.55, "The link uses a numeric IP address instead of a domain."))
    if parsed.scheme == "http":
        signals.append((0.15, "The link specifies HTTP, which does not encrypt the connection."))
    if port is not None and port != {"http": 80, "https": 443}[parsed.scheme]:
        signals.append((0.15, "The link specifies a nonstandard web port."))
    if not address:
        if any(hostname == domain or hostname.endswith("." + domain) for domain in SHORTENERS):
            signals.append((0.45, "A link-shortening service hides the final destination."))
        labels = hostname.split(".")
        if any(label.startswith("xn--") for label in labels):
            signals.append((0.35, "The domain uses an internationalized spelling. Check for lookalike characters."))
        if len(hostname.removeprefix("www.").split(".")) >= 5:
            signals.append((0.2, "The domain has several subdomains that can make it harder to identify."))
        host_words = " ".join(labels[:-1]).replace("-", " ")
        if CREDENTIAL_WORDS.search(host_words) and ACCOUNT_WORDS.search(host_words):
            signals.append((0.35, "The domain name combines account or support terms with a request to sign in or verify."))
    path_and_query = unquote(f"{parsed.path} {parsed.query}").lower().replace("_", " ")
    if CREDENTIAL_WORDS.search(path_and_query):
        signals.append((0.2, "The URL mentions signing in, verification, or sensitive credentials."))
    if len(url) >= 150:
        signals.append((0.1, "A long URL can make the destination harder to check."))

    score = round(min(sum(weight for weight, _ in signals), 1.0), 2)
    level = "HIGH RISK" if score >= 0.7 else "REVIEW" if score >= 0.35 else "LOW SIGNALS"
    return {"domain": hostname, "score": score, "level": level, "signals": [reason for _, reason in signals]}


def url_risk_score(text: str) -> dict:
    links = []
    for url in extract_urls(text):
        try:
            report = analyze_url(url)
        except ValueError:
            report = {
                "domain": None,
                "score": 0.35,
                "level": "REVIEW",
                "signals": ["The link could not be parsed as a valid HTTP or HTTPS URL."],
            }
        if report not in links:
            links.append(report)
    return {
        "url_present": bool(links),
        "url_risk": max((link["score"] for link in links), default=0.0),
        "links": links,
    }
