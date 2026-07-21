# -*- coding: utf-8 -*-
"""Print diet-handbook-reviewed-v4.html → PDF with stable A4 margins."""
from __future__ import annotations

import http.server
import os
import socketserver
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HTML_NAME = "diet-handbook-reviewed-v4.html"
HTML = ROOT / "book" / "export" / HTML_NAME
PDF = ROOT / "book" / "export" / "diet-handbook-reviewed-v4.pdf"
PDF_DOWNLOADS = Path.home() / "Downloads" / "diet-handbook-reviewed-v4.pdf"


def main() -> None:
    if not HTML.is_file():
        raise SystemExit(f"Missing {HTML}")

    handler = http.server.SimpleHTTPRequestHandler
    socketserver.TCPServer.allow_reuse_address = True
    httpd = socketserver.TCPServer(("127.0.0.1", 0), handler)
    port = httpd.server_address[1]

    os.chdir(ROOT)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.4)

    url = f"http://127.0.0.1:{port}/book/export/{HTML_NAME}"
    try:
        from playwright.sync_api import sync_playwright
    except ImportError as e:
        httpd.shutdown()
        raise SystemExit("playwright not installed") from e

    header = """
    <div style="width:100%;font-size:8px;color:#888;font-family:'IBM Plex Sans Arabic',Tahoma,sans-serif;
                padding:0 11mm;direction:rtl;text-align:right;">
      <span>دليل خسارة الدهون الذكي</span>
    </div>
    """
    footer = """
    <div style="width:100%;font-size:8px;color:#888;font-family:'IBM Plex Sans Arabic',Tahoma,sans-serif;
                padding:0 11mm;text-align:center;">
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

        # Avoid stacked margins: CSS @page + Chromium PDF margin.
        page.add_style_tag(
            content="""
            @page { margin: 0 !important; }
            @media print {
              body.book,
              body.book.digital-handbook,
              body.book.composed-manuscript {
                max-width: none !important;
                padding: 0 !important;
                margin: 0 !important;
              }
            }
            """
        )

        try:
            page.wait_for_function(
                "() => document.fonts && document.fonts.status === 'loaded'",
                timeout=60_000,
            )
        except Exception as err:
            print("Font wait warning:", err)
        page.wait_for_timeout(1500)

        n_days = page.evaluate(
            "() => document.querySelectorAll('[data-component=\"meal-day\"]').length"
        )
        n_cards = page.evaluate(
            "() => document.querySelectorAll('[data-component=\"recipe-card\"]').length"
        )
        css_ok = page.evaluate(
            """() => {
              const sheets = [...document.styleSheets];
              let rules = 0;
              for (const s of sheets) {
                try { rules += s.cssRules ? s.cssRules.length : 0; } catch (e) {}
              }
              return {sheets: sheets.length, rules, title: document.title};
            }"""
        )
        print(
            f"Rendered meal-days={n_days} recipe-cards={n_cards} "
            f"sheets={css_ok.get('sheets')} rules={css_ok.get('rules')}"
        )

        PDF.parent.mkdir(parents=True, exist_ok=True)
        # Match premium-polish breathing room: 14/11/16/11 mm
        margins = {
            "top": "14mm",
            "right": "11mm",
            "bottom": "16mm",
            "left": "11mm",
        }
        print(f"Writing PDF with margins {margins}")
        page.pdf(
            path=str(PDF),
            format="A4",
            print_background=True,
            prefer_css_page_size=False,
            display_header_footer=True,
            header_template=header,
            footer_template=footer,
            margin=margins,
            outline=True,
            tagged=True,
        )
        browser.close()

    httpd.shutdown()

    size = PDF.stat().st_size
    print(f"Wrote {PDF} ({size:,} bytes)")
    PDF_DOWNLOADS.write_bytes(PDF.read_bytes())
    print(f"Wrote {PDF_DOWNLOADS} ({PDF_DOWNLOADS.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
