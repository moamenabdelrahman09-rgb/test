# -*- coding: utf-8 -*-
"""Phase 3 — typeset sample HTML with Paged.js → SAMPLE_PUBLICATION.pdf."""
from __future__ import annotations

import http.server
import socketserver
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "book" / "export" / "sample-publication.html"
PDF = ROOT / "book" / "export" / "SAMPLE_PUBLICATION.pdf"
PORT = 8777


def main() -> None:
    if not HTML.is_file():
        raise SystemExit(f"Missing {HTML} — run compose_sample.py first")

    handler = http.server.SimpleHTTPRequestHandler
    httpd = socketserver.TCPServer(("127.0.0.1", PORT), handler)
    httpd.allow_reuse_address = True

    # Serve from project root so ../../styles resolves
    import os

    os.chdir(ROOT)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.4)

    url = f"http://127.0.0.1:{PORT}/book/export/sample-publication.html"
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        httpd.shutdown()
        raise SystemExit("playwright not installed") from e

    with sync_playwright() as p:
        # Prefer full Chrome if available for font + print fidelity
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        page.goto(url, wait_until="load", timeout=120_000)
        page.wait_for_timeout(500)
        # Wait for Paged.js to finish pagination
        try:
            page.wait_for_function(
                """() => {
                  const pages = document.querySelector('.pagedjs_pages');
                  return !!pages && pages.children.length > 0;
                }""",
                timeout=120_000,
            )
            page.wait_for_timeout(2000)
        except Exception as err:
            print("Paged.js wait warning:", err)
            page.wait_for_timeout(5000)
        PDF.parent.mkdir(parents=True, exist_ok=True)
        page.pdf(
            path=str(PDF),
            format="A4",
            print_background=True,
            prefer_css_page_size=True,
            margin={"top": "0", "right": "0", "bottom": "0", "left": "0"},
        )
        browser.close()

    httpd.shutdown()
    print(f"Wrote {PDF} ({PDF.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
