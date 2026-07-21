# -*- coding: utf-8 -*-
"""Approved day layout preview (Egyptian day-01)."""
from __future__ import annotations

from pathlib import Path

from compose import BOOK, render_meal_day, render_weeks_index

DAY = BOOK / "part-05-8-week-program" / "week-01" / "days" / "day-01.md"
PREVIEW = BOOK / "export" / "day-layout-preview.html"


def main() -> None:
    day_html = render_meal_day(DAY.read_text(encoding="utf-8"), DAY)
    weeks = render_weeks_index()
    doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>معاينة · الشكل الاحترافي المعتمد</title>
  <link rel="stylesheet" href="../../styles/book.css" />
  <style>
    body.book {{
      max-width: 920px;
      padding: 1.25rem 1.5rem 2rem;
      background: #f0f1f3;
    }}
    .preview-intro {{
      background: #eef7f2;
      border: 1px solid #d9ebe1;
      border-radius: 12px;
      padding: 0.85rem 1rem;
      margin-bottom: 1.25rem;
      font-size: 0.9rem;
      color: #2a4738;
      line-height: 1.55;
    }}
  </style>
</head>
<body class="book composed-manuscript digital-handbook" data-design="day-preview-pro">
  <p class="preview-intro">
    الشكل المعتمد + يوم مصري نموذجي · فهرس أسابيع · مكونات مرتبطة بدليل السعرات · بدون صورة.
  </p>
  <main id="manuscript">
{weeks}
{day_html}
  </main>
</body>
</html>
"""
    PREVIEW.parent.mkdir(parents=True, exist_ok=True)
    PREVIEW.write_text(doc, encoding="utf-8")
    print(f"Wrote {PREVIEW}")


if __name__ == "__main__":
    main()
