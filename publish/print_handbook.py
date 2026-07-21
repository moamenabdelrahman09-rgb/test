# -*- coding: utf-8 -*-
"""Final premium print — Chromium CSS PDF with embedded fonts + outline."""
from __future__ import annotations

import http.server
import os
import socketserver
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML = ROOT / "book" / "export" / "handbook-composed.html"
PDF = ROOT / "book" / "export" / "handbook-digital.pdf"
PDF_AR = ROOT / "book" / "export" / "دليل-خسارة-الدهون-الذكي-رقمي.pdf"
PDF_FINAL = ROOT / "book" / "export" / "handbook-final.pdf"


def main() -> None:
    if not HTML.is_file():
        raise SystemExit(f"Missing {HTML} — run compose.py first")

    handler = http.server.SimpleHTTPRequestHandler
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]

    os.chdir(ROOT)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.4)

    url = f"http://127.0.0.1:{port}/book/export/handbook-composed.html"
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        httpd.shutdown()
        raise SystemExit("playwright not installed") from e

    header = """
    <div style="width:100%;font-size:8px;color:#888;font-family:'IBM Plex Sans Arabic',Tahoma,sans-serif;
                padding:0 12mm;direction:rtl;text-align:right;">
      <span>دليل خسارة الدهون الذكي</span>
    </div>
    """
    footer = """
    <div style="width:100%;font-size:8px;color:#888;font-family:'IBM Plex Sans Arabic',Tahoma,sans-serif;
                padding:0 12mm;text-align:center;">
      <span class="pageNumber"></span>
    </div>
    """

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1200, "height": 1600})
        print(f"Loading {url}")
        page.goto(url, wait_until="networkidle", timeout=300_000)

        # Wait until self-hosted fonts are ready
        try:
            page.wait_for_function(
                "() => document.fonts && document.fonts.status === 'loaded'",
                timeout=60_000,
            )
        except Exception as err:
            print("Font wait warning:", err)
        page.wait_for_timeout(1500)

        n_cards = page.evaluate(
            "() => document.querySelectorAll('[data-component=\"recipe-card\"]').length"
        )
        n_days = page.evaluate(
            "() => document.querySelectorAll('[data-component=\"meal-day\"]').length"
        )
        font_ok = page.evaluate(
            """() => {
              const f = [...document.fonts].find(x => x.family.includes('IBM Plex'));
              return f ? {family: f.family, status: f.status, weight: f.weight} : null;
            }"""
        )
        print(f"Rendered recipe-cards={n_cards} meal-days={n_days} font={font_ok}")

        PDF.parent.mkdir(parents=True, exist_ok=True)
        print(f"Writing PDF: {PDF.name}")
        # Margins only here (not stacked with @page) so Chromium layout stays stable.
        page.pdf(
            path=str(PDF),
            format="A4",
            print_background=True,
            prefer_css_page_size=False,
            display_header_footer=True,
            header_template=header,
            footer_template=footer,
            margin={
                "top": "14mm",
                "right": "10mm",
                "bottom": "14mm",
                "left": "10mm",
            },
            outline=True,
            tagged=True,
        )
        browser.close()

    httpd.shutdown()

    size = PDF.stat().st_size
    print(f"Wrote {PDF} ({size} bytes)")
    PDF_FINAL.write_bytes(PDF.read_bytes())
    print(f"Wrote {PDF_FINAL} ({PDF_FINAL.stat().st_size} bytes)")
    try:
        PDF_AR.write_bytes(PDF.read_bytes())
        print(f"Wrote Arabic-named copy ({PDF_AR.stat().st_size} bytes)")
    except Exception as err:
        print("Arabic filename copy skipped:", err)


if __name__ == "__main__":
    main()
