import re
import requests
from bs4 import BeautifulSoup

UA = "Mozilla/5.0 (compatible; SalesAssistantMVP/1.0; +https://example.local)"

def _clean_whitespace(s: str) -> str:
    s = re.sub(r"\s+", " ", s or "").strip()
    return s

def fetch_and_extract(url: str, timeout_sec: int = 15, max_chars: int = 12000) -> dict:
    """
    Fetch HTML and extract a compact text representation.
    Returns: {ok, status_code, title, text, error}
    """
    try:
        resp = requests.get(url, headers={"User-Agent": UA}, timeout=timeout_sec)
        status = resp.status_code
        if status >= 400:
            return {
                "ok": False,
                "status_code": status,
                "title": None,
                "text": "",
                "error": f"HTTP {status}"
            }

        html = resp.text or ""
        soup = BeautifulSoup(html, "html.parser")

        # Remove obvious noise
        for tag in soup(["script", "style", "noscript", "svg", "canvas"]):
            tag.decompose()

        title = _clean_whitespace(soup.title.get_text()) if soup.title else None

        # Meta description (nice signal)
        meta_desc = ""
        md = soup.find("meta", attrs={"name": "description"})
        if md and md.get("content"):
            meta_desc = _clean_whitespace(md.get("content"))

        # Collect headings and paragraphs
        parts = []
        if title:
            parts.append(f"TITLE: {title}")
        if meta_desc:
            parts.append(f"META_DESCRIPTION: {meta_desc}")

        def add_all(selector, prefix):
            for el in soup.select(selector):
                t = _clean_whitespace(el.get_text(" ", strip=True))
                if t and len(t) >= 20:
                    parts.append(f"{prefix}: {t}")

        add_all("h1", "H1")
        add_all("h2", "H2")
        add_all("h3", "H3")
        add_all("p", "P")

        text = "\n".join(parts)

        # Final trim
        text = text[:max_chars]

        return {
            "ok": True,
            "status_code": status,
            "title": title,
            "text": text,
            "error": None
        }

    except requests.exceptions.RequestException as e:
        return {
            "ok": False,
            "status_code": None,
            "title": None,
            "text": "",
            "error": str(e)
        }
