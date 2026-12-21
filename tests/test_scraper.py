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


def test_parse_current_asciiart_website_artwork_markup():
    # Mirrors the current page structure used by asciiart.website/art/2840.
    html = """<!doctype html>
    <html lang="en">
      <head><title>Burning The Candle At Both Ends - ASCII Art Collection</title></head>
      <body>
        <div class="main-content">
          <h1>Burning The Candle At Both Ends</h1>
          <div class="art-display">
            <div class="art-container">
              <pre class="art-pre art-dark-on-light"
                   id="artwork-pre-2840"
                   role="img"
                   aria-label="ASCII art depicting burning the candle">
                                                             (
   (                                                         )\\
   )\\                                                       / |
  / |                                                      |  |
 |  |                                                     .&#39;   \\
.&#39;   \\                                                    |   `|
|   `|                                                    \\ `   |
\\`   |  ________________________________________________   |  .&#39;
 |  .&#39;/ ---------._  `.:======-----===---...........--.-.\\ ( .&#39;
 ( .&#39;/.&#39;  ._____..__._..___.`&#39;:_.._::::::=========&#39;&#39;===&#39;. |.&#39;
  `-&quot;| _.-=...:&#39;---------.==..&#39; - ----...=_.===---....__.&#39;|
      \\.-&#39;.____.--......----.____.`-.___..----&#39;&#39;``````--._.&#39; LGB</pre>
              <div class="art-actions"><button>Copy</button></div>
            </div>
          </div>
        </div>
      </body>
    </html>
    """
    artwork = parse_artwork(html, "https://asciiart.website/art/2840")

    assert artwork.title == "Burning The Candle At Both Ends"
    assert artwork.artwork_id == "2840"
    assert artwork.text.startswith("                                                             (")
    assert "&#39;" not in artwork.text
    assert "Copy" not in artwork.text
    assert artwork.text.endswith("\n")


def test_artwork_id_can_be_read_from_element_after_random_redirect():
    html = """
    <html><body>
      <h1>Redirected artwork</h1>
      <pre class="art-pre" id="artwork-pre-9876">
          /\\
         /  \\
        </pre>
    </body></html>
    """
    artwork = parse_artwork(html, "https://asciiart.website/art/9876")
    assert artwork.artwork_id == "9876"


def test_parse_artwork_reports_missing_art_block():
    html = "<html><body><h1>Nothing here</h1><p>Just text.</p></body></html>"
    try:
        parse_artwork(html, "https://asciiart.website/random.php")
    except ArtworkError as exc:
        assert "Could not find an artwork block" in str(exc)
    else:
        raise AssertionError("expected ArtworkError")
