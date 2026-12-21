from ascii_art_projector.scraper import ArtworkError, parse_artwork, sanitize_art


def test_sanitize_preserves_indentation_and_normalizes_newlines():
    source = "\n  /\\\r\n |  |\r\n\x00tail   \r\n\n"
    assert sanitize_art(source) == "  /\\\n |  |\ntail\n"


def test_sanitize_rejects_empty_art():
    try:
        sanitize_art(" \n\t\n")
    except ArtworkError as exc:
        assert "printable ASCII art" in str(exc)
    else:
        raise AssertionError("expected ArtworkError")


def test_parse_artwork_extracts_title_and_preformatted_art():
    html = """
    <html><head><title>Page title</title></head>
    <body>
      <h1>Jack-o'-lantern</h1>
      <nav>Navigation that should not be included</nav>
      <pre>
          ,_   .-.
          \\ `\\/'` 
       _.--"|  |"--._
      </pre>
    </body></html>
    """
    artwork = parse_artwork(html, "https://asciiart.website/art/12345")

    assert artwork.title == "Jack-o'-lantern"
    assert artwork.artwork_id == "12345"
    assert artwork.text.startswith("          ,_")
    assert "Navigation" not in artwork.text


def test_parse_artwork_reports_missing_art_block():
    html = "<html><body><h1>Nothing here</h1><p>Just text.</p></body></html>"
    try:
        parse_artwork(html, "https://asciiart.website/random.php")
    except ArtworkError as exc:
        assert "Could not find an artwork block" in str(exc)
    else:
        raise AssertionError("expected ArtworkError")
