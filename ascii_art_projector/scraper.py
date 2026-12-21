"""Download and extract artwork from asciiart.website."""

from __future__ import annotations

import re
import unicodedata
from dataclasses import dataclass
from urllib.parse import urlparse

import requests
from bs4 import BeautifulSoup, Tag

RANDOM_URL = "https://asciiart.website/random.php"
USER_AGENT = "ascii-art-projector/0.1 (+https://github.com/jmcausey/ascii_art_projector)"


class ArtworkError(RuntimeError):
    """Raised when artwork cannot be retrieved or extracted."""


@dataclass(frozen=True, slots=True)
class Artwork:
    """An extracted piece of ASCII art and its source metadata."""

    title: str
    artwork_id: str | None
    source_url: str
    text: str


def sanitize_art(value: str) -> str:
    """Normalize line endings and remove unsafe controls without losing layout.

    Leading spaces are significant in ASCII art and are deliberately preserved.
    """
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = value.replace("\u00a0", " ").replace("\u200b", "")
    cleaned_lines = []

    for line in value.split("\n"):
        line = "".join(
            char
            for char in line
            if char == "\t" or unicodedata.category(char) != "Cc"
        )
        cleaned_lines.append(line.rstrip())

    # Remove only empty outer lines. Never lstrip individual artwork lines.
    while cleaned_lines and not cleaned_lines[0].strip():
        cleaned_lines.pop(0)
    while cleaned_lines and not cleaned_lines[-1].strip():
        cleaned_lines.pop()

    if not cleaned_lines or not any(line.strip() for line in cleaned_lines):
        raise ArtworkError("The page did not contain any printable ASCII art.")

    return "\n".join(cleaned_lines) + "\n"


def _is_artwork_element(element: Tag) -> bool:
    """Reject empty or obviously non-art elements."""
    text = element.get_text()
    return len(text) >= 20 and len(text.splitlines()) >= 2


def _art_candidate(soup: BeautifulSoup) -> Tag:
    """Find artwork, preferring the site's current dedicated artwork element."""
    # Current asciiart.website markup:
    # <pre class="art-pre" id="artwork-pre-2840">...</pre>
    preferred_selectors = (
        "pre.art-pre",
        'pre[id^="artwork-pre-"]',
    )
    for selector in preferred_selectors:
        for element in soup.select(selector):
            if _is_artwork_element(element):
                return element

    # Compatibility fallbacks for older pages and alternate markup.
    fallback_selectors = (
        "pre",
        "code",
        "#artwork",
        ".artwork",
        ".ascii-art",
        '[class*="ascii-art"]',
        '[id*="artwork"]',
    )
    candidates: list[Tag] = []
    seen: set[int] = set()

    for selector in fallback_selectors:
        for element in soup.select(selector):
            if id(element) not in seen and _is_artwork_element(element):
                seen.add(id(element))
                candidates.append(element)

    if not candidates:
        raise ArtworkError(
            "Could not find an artwork block in the page. "
            "The source website may have changed its HTML."
        )

    return max(
        candidates,
        key=lambda element: (element.name == "pre", len(element.get_text())),
    )


def _artwork_id(element: Tag, source_url: str) -> str | None:
    """Get the ID from the artwork element, falling back to its page URL."""
    element_id = element.get("id", "")
    match = re.fullmatch(r"artwork-pre-(\d+)", element_id)
    if match:
        return match.group(1)

    match = re.search(r"/art/(\d+)(?:/|$)", urlparse(source_url).path)
    return match.group(1) if match else None


def parse_artwork(html: str, source_url: str) -> Artwork:
    """Extract title, artwork ID, source URL, and art from an HTML page."""
    soup = BeautifulSoup(html, "html.parser")

    title_element = soup.find("h1") or soup.find("title")
    title = title_element.get_text(" ", strip=True) if title_element else "Untitled"

    candidate = _art_candidate(soup)
    art_text = sanitize_art(candidate.get_text())

    return Artwork(
        title=title,
        artwork_id=_artwork_id(candidate, source_url),
        source_url=source_url,
        text=art_text,
    )


class ArtworkScraper:
    """Fetch a random artwork page and extract its printable content."""

    def __init__(self, timeout: float = 20.0, session: requests.Session | None = None):
        if timeout <= 0:
            raise ValueError("timeout must be greater than zero")
        self.timeout = timeout
        self.session = session or requests.Session()
        self.session.headers.update({"User-Agent": USER_AGENT})

    def fetch_random(self) -> Artwork:
        """Follow the random endpoint and return the selected artwork."""
        try:
            response = self.session.get(RANDOM_URL, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise ArtworkError(f"Could not retrieve random artwork: {exc}") from exc

        try:
            # requests follows the 302 from /random.php automatically; response.url
            # is therefore the final /art/<id> URL.
            return parse_artwork(response.text, response.url)
        except ArtworkError as exc:
            raise ArtworkError(
                f"Could not extract artwork from {response.url}: {exc}"
            ) from exc
