# -*- coding: utf-8 -*-
from pathlib import Path
import http.server
import os
import socketserver
import threading
import time

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "book" / "export" / "_print-debug"


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    os.chdir(ROOT)
    httpd = socketserver.TCPServer(("127.0.0.1", 0), http.server.SimpleHTTPRequestHandler)
    port = httpd.server_address[1]
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    time.sleep(0.3)
    url = f"http://127.0.0.1:{port}/book/export/handbook-composed.html"
    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(channel="chrome", headless=True)
        except Exception:
            browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 794, "height": 1123})
        page.emulate_media(media="print")
        page.goto(url, wait_until="networkidle", timeout=180_000)
        page.wait_for_timeout(1200)
        page.locator("#fm-cover").screenshot(path=str(OUT / "cover.png"))
        page.locator("#section-basics").screenshot(path=str(OUT / "basics.png"))
        day = page.locator('[data-component="meal-day"]').first
        if day.count():
            day.screenshot(path=str(OUT / "day01.png"))
        rec = page.locator('[data-component="recipe-card"]').first
        if rec.count():
            rec.screenshot(path=str(OUT / "recipe01.png"))
        metrics = page.evaluate(
            """() => {
              const img = document.querySelector('.cover-hero-img');
              const hero = document.querySelector('.cover-hero');
              const overlay = document.querySelector('.cover-overlay');
              const csImg = img ? getComputedStyle(img) : null;
              const csOverlay = overlay ? getComputedStyle(overlay) : null;
              return {
                imgDisplay: csImg && csImg.display,
                imgOpacity: csImg && csImg.opacity,
                imgPos: csImg && csImg.position,
                imgH: img && img.getBoundingClientRect().height,
                heroH: hero && hero.getBoundingClientRect().height,
                overlayH: overlay && overlay.getBoundingClientRect().height,
                overlayPos: csOverlay && csOverlay.position,
                overlayMinH: csOverlay && csOverlay.minHeight,
                coverH: document.querySelector('#fm-cover')?.getBoundingClientRect().height,
              };
            }"""
        )
        print(metrics)
        browser.close()
    httpd.shutdown()


if __name__ == "__main__":
    main()
