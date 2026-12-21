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
    """Normalize line endings and remove unsafe control characters.

    Leading spaces are significant in ASCII art and are deliberately kept.
    """
    value = value.replace("\r\n", "\n").replace("\r", "\n")
    value = value.replace("\u00a0", " ").replace("\u200b", "")
    cleaned_lines = []
    for line in value.split("\n"):
        line = "".join(
            char
            for char in line
            if char in "\t" or unicodedata.category(char) != "Cc"
        )
        cleaned_lines.append(line.rstrip())

    while cleaned_lines and not cleaned_lines[0].strip():
        cleaned_lines.pop(0)
    while cleaned_lines and not cleaned_lines[-1].strip():
        cleaned_lines.pop()

    if not cleaned_lines or not any(line.strip() for line in cleaned_lines):
        raise ArtworkError("The page did not contain any printable ASCII art.")

    return "\n".join(cleaned_lines) + "\n"


def _art_candidate(soup: BeautifulSoup) -> Tag:
    """Find the most likely artwork element without including page metadata."""
    selectors = (
        "pre",
        "code",
        "#artwork",
        ".artwork",
        ".ascii-art",
        "[class*='ascii-art']",
        "[id*='artwork']",
    )
    candidates: list[Tag] = []
    seen: set[int] = set()

    for selector in selectors:
        for element in soup.select(selector):
            if id(element) not in seen:
                seen.add(id(element))
                candidates.append(element)

    candidates = [
        element
        for element in candidates
        if len(element.get_text()) >= 20
        and len(element.get_text().splitlines()) >= 2
    ]
    if not candidates:
        raise ArtworkError(
            "Could not find an artwork block in the page. "
            "The source website may have changed its HTML."
        )

    return max(
        candidates,
        key=lambda element: (element.name == "pre", len(element.get_text())),
    )


def parse_artwork(html: str, source_url: str) -> Artwork:
    """Extract the title, artwork ID, source URL, and art from an HTML page."""
    soup = BeautifulSoup(html, "html.parser")
    title_element = soup.find("h1")
    if title_element is None:
        title_element = soup.find("title")
    title = title_element.get_text(" ", strip=True) if title_element else "Untitled"

    candidate = _art_candidate(soup)
    art_text = sanitize_art(candidate.get_text())

    path = urlparse(source_url).path
    match = re.search(r"/art/(\d+)(?:/|$)", path)
    artwork_id = match.group(1) if match else None

    return Artwork(
        title=title,
        artwork_id=artwork_id,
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
            return parse_artwork(response.text, response.url)
        except ArtworkError as exc:
            raise ArtworkError(f"Could not extract artwork from {response.url}: {exc}") from exc
