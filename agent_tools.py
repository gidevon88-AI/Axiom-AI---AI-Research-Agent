import re
import urllib.parse
import urllib.request
from typing import Optional


HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/120.0.0.0 Safari/537.36"
    )
}


def web_search(query: str, max_results: int = 6) -> list[dict]:
    """Search DuckDuckGo (no API key needed). Returns list of {title, url, snippet}."""
    encoded = urllib.parse.quote_plus(query)
    url = f"https://html.duckduckgo.com/html/?q={encoded}"

    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            html = resp.read().decode("utf-8", errors="ignore")
    except Exception as e:
        return [{"title": "Search error", "url": "", "snippet": str(e)}]

    results = []

    title_pattern   = re.compile(r'class="result__a"[^>]*href="([^"]+)"[^>]*>(.*?)</a>', re.S)
    snippet_pattern = re.compile(r'class="result__snippet"[^>]*>(.*?)</(?:a|span)>', re.S)

    titles   = title_pattern.findall(html)
    snippets = [re.sub(r"<[^>]+>", "", s).strip()
                for s in snippet_pattern.findall(html)]

    for i, (href, title_html) in enumerate(titles[:max_results]):
        title = re.sub(r"<[^>]+>", "", title_html).strip()
        url_  = _clean_ddg_url(href)
        snip  = snippets[i] if i < len(snippets) else ""
        if url_ and title:
            results.append({"title": title, "url": url_, "snippet": snip})

    return results


def _clean_ddg_url(href: str) -> str:
    """Extract the real destination URL from a DuckDuckGo redirect."""
    if href.startswith("//duckduckgo.com/l/?"):
        qs = urllib.parse.parse_qs(href.split("?", 1)[1])
        return qs.get("uddg", [""])[0]
    if href.startswith("http"):
        return href
    return ""


def fetch_page(url: str, max_chars: int = 4000) -> str:
    """Fetch a URL and return clean plain text (tags stripped)."""
    if not url or not url.startswith("http"):
        return "Invalid URL."
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, timeout=12) as resp:
            raw = resp.read()
            enc = resp.headers.get_content_charset() or "utf-8"
            html = raw.decode(enc, errors="ignore")
    except Exception as e:
        return f"Could not fetch page: {e}"

    text = _html_to_text(html)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text[:max_chars]


def _html_to_text(html: str) -> str:
    """Very lightweight HTML → text (no external deps)."""
    html = re.sub(r"(?i)<(script|style|nav|footer|header|aside)[^>]*>.*?</\1>",
                  "", html, flags=re.S)
    html = re.sub(r"<br\s*/?>", "\n", html, flags=re.I)
    html = re.sub(r"<p[^>]*>",  "\n", html, flags=re.I)
    html = re.sub(r"<h[1-6][^>]*>", "\n### ", html, flags=re.I)
    html = re.sub(r"<li[^>]*>", "\n• ", html, flags=re.I)
    html = re.sub(r"<[^>]+>", "", html)
    html = html.replace("&amp;", "&").replace("&lt;", "<") \
               .replace("&gt;", ">").replace("&nbsp;", " ") \
               .replace("&#39;", "'").replace("&quot;", '"')
    return html