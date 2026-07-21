# -*- coding: utf-8 -*-
"""Phase 1 — Markdown → Component Composer.

Reads the manuscript in EXPORT_ORDER and emits component HTML:
  cover-page · chapter-page · recipe-card · meal-day · tip-box · warning-box · book-table

Output: book/export/handbook-composed.html
No PDF in this phase.
"""
from __future__ import annotations

import html
import re
import sys
from functools import lru_cache
from pathlib import Path

from calories_guide import group_foods, practical_foods
from names import (
    difficulty_eg,
    ingredient_display_name,
    normalize_display_ar,
    recipe_display_name,
    recipe_macros_by_id,
    servings_label,
    tag_ar,
)
from reader_mode import (
    cover_personal_ar,
    cover_subtitle_ar,
    humanize_ingredient_name,
    scrub_text,
    state_ar,
    toc_href_to_anchor,
)

# Practical recipe library groups (display only — recipes unchanged)
RECIPE_GROUPS: list[tuple[str, list[str]]] = [
    ("الإفطار", ["breakfast"]),
    ("الغداء", ["lunch", "wraps", "soups"]),
    ("العشاء", ["dinner", "grill", "air-fryer"]),
    ("السناك", ["snacks"]),
    ("وصفات مصرية", ["egyptian", "saudi"]),
    ("حلويات", ["desserts", "ice-cream"]),
    ("مشروبات", ["protein-drinks"]),
    ("صلصات", ["sauces"]),
]

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / "book"
OUT = BOOK / "export" / "handbook-composed.html"
READER_MODE = True  # Phase 2 — reader-facing composition

CATS = [
    "breakfast",
    "lunch",
    "dinner",
    "snacks",
    "wraps",
    "soups",
    "air-fryer",
    "grill",
    "egyptian",
    "saudi",
    "sauces",
    "desserts",
    "ice-cream",
    "protein-drinks",
]

PART1 = [
    "06-profile-goals",
    "07-scientific-basics",
    "08-calories-macros",
    "09-nutrition-labels",
    "10-portion-control",
    "11-raw-vs-cooked",
]
PART2 = [
    "12-protein",
    "13-carbohydrates",
    "14-healthy-fats",
    "15-dairy",
    "16-fruits",
    "17-vegetables",
    "18-nuts-seeds",
    "19-condiments",
    "20-drinks",
    "21-smart-swaps",
]
PART3 = [
    "22-grocery",
    "23-saudi-supermarkets",
    "24-kitchen-essentials",
    "25-meal-prep",
    "26-food-storage",
    "27-cooking-methods",
]
PART6 = ["restaurant", "fast-food", "coffee-shops", "cheat-meal", "travel"]
PART7 = [
    "practical-tips",
    "hydration",
    "sleep",
    "supplements",
    "plateau",
    "progress-tracker",
    "faq",
]


# ── inline helpers ──────────────────────────────────────────────────────────


# Protein family → marinade/sauce recipe (click protein → jump to marinade)
PROTEIN_MARINADE: dict[str, tuple[str, str]] = {
    "CH": ("SAUCE-018", "تتبيلة شيش طاووق"),
    "TK": ("SAUCE-018", "تتبيلة شيش طاووق"),
    "FS": ("SAUCE-015", "تتبيلة سمك بالزبادي"),
    "FH": ("SAUCE-015", "تتبيلة سمك بالزبادي"),
    "BF": ("SAUCE-005", "صوص مشاوي خفيف"),
    "BM": ("SAUCE-005", "صوص مشاوي خفيف"),
    "SH": ("SAUCE-011", "تتبيلة ثوم وصويا"),
    "PR": ("SAUCE-011", "تتبيلة ثوم وصويا"),
    "LV": ("SAUCE-001", "صلصة زبادي ثوم"),
}


def marinade_for_ingredient(iid: str) -> tuple[str, str] | None:
    if not iid or len(iid) < 2:
        return None
    return PROTEIN_MARINADE.get(iid[:2])


def render_ingredient_li(iid: str, iname: str, qty: str) -> str:
    """Protein names jump to marinade; calories stay as a secondary link."""
    mar = marinade_for_ingredient(iid) if iid else None
    if mar:
        rid_m, label_m = mar
        name_html = (
            f'<a class="ing-name ing-protein" href="#recipe-{esc(rid_m)}" '
            f'title="افتح {esc(label_m)}">{inline(iname)}</a>'
        )
        extra = (
            f'<span class="ing-links">'
            f'<a class="ing-marinade" href="#recipe-{esc(rid_m)}">تتبيلة</a>'
            f'<a class="ing-cal" href="#cal-{esc(iid)}">سعرات</a>'
            f"</span>"
        )
        return f"<li>{name_html}{extra}<span class=\"ing-qty\">{qty}</span></li>"
    name_html = (
        f'<a class="ing-name" href="#cal-{esc(iid)}">{inline(iname)}</a>'
        if iid
        else f'<span class="ing-name">{inline(iname)}</span>'
    )
    return f"<li>{name_html}<span class=\"ing-qty\">{qty}</span></li>"


def esc(s: str) -> str:
    return html.escape(s or "", quote=True)


def inline(text: str) -> str:
    """Bold, code, links — keep Arabic text intact."""
    if not text:
        return ""
    if READER_MODE:
        text = normalize_display_ar(text)
    s = esc(text)

    def link_sub(m: re.Match) -> str:
        label, href = m.group(1), m.group(2)
        target = toc_href_to_anchor(href) if READER_MODE else href
        return f'<a href="{esc(target)}">{label}</a>'

    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_sub, s)
    s = re.sub(r"`([^`]+)`", r"<code>\1</code>", s)
    s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def split_blocks(md: str) -> list[str]:
    """Split on blank lines, preserving fenced tables as one unit via line walk."""
    lines = md.replace("\r\n", "\n").split("\n")
    blocks: list[list[str]] = []
    cur: list[str] = []
    in_table = False
    for line in lines:
        if line.strip().startswith("|"):
            in_table = True
            cur.append(line)
            continue
        if in_table and not line.strip().startswith("|"):
            in_table = False
            if cur:
                blocks.append(cur)
                cur = []
        if line.strip() == "":
            if cur:
                blocks.append(cur)
                cur = []
            continue
        cur.append(line)
    if cur:
        blocks.append(cur)
    return ["\n".join(b) for b in blocks]


def parse_table(block: str) -> str | None:
    lines = [ln.strip() for ln in block.strip().split("\n") if ln.strip()]
    # Skip prose preamble until the first markdown table row
    while lines and not lines[0].startswith("|"):
        lines = lines[1:]
    if len(lines) < 2 or not lines[0].startswith("|"):
        return None
    rows = []
    for i, ln in enumerate(lines):
        if re.match(r"^\|[\s\-:|]+\|$", ln.replace(" ", "")):
            continue
        # separator row like |---|---|
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if all(re.match(r"^:?-+:?$", c.replace(" ", "")) for c in cells):
            continue
        rows.append(cells)
    if not rows:
        return None
    head = rows[0]
    body = rows[1:]
    th = "".join(f"<th>{inline(c)}</th>" for c in head)
    body_html = []
    for r in body:
        # pad/truncate to head width
        while len(r) < len(head):
            r.append("")
        tds = "".join(f"<td>{inline(c)}</td>" for c in r[: len(head)])
        body_html.append(f"<tr>{tds}</tr>")
    return (
        '<table class="book-table">\n'
        f"<thead><tr>{th}</tr></thead>\n"
        f"<tbody>\n{''.join(body_html)}\n</tbody>\n"
        "</table>"
    )


def list_items(block: str) -> str | None:
    lines = block.strip().split("\n")
    if not lines:
        return None
    # unordered
    if all(re.match(r"^[-*]\s+", ln) or not ln.strip() for ln in lines if ln.strip()):
        items = []
        for ln in lines:
            m = re.match(r"^[-*]\s+(.*)$", ln.strip())
            if m:
                items.append(f"<li>{inline(m.group(1))}</li>")
        if items:
            return "<ul>\n" + "\n".join(items) + "\n</ul>"
    # ordered
    if all(re.match(r"^\d+\.\s+", ln) or not ln.strip() for ln in lines if ln.strip()):
        items = []
        for ln in lines:
            m = re.match(r"^\d+\.\s+(.*)$", ln.strip())
            if m:
                items.append(f"<li>{inline(m.group(1))}</li>")
        if items:
            return "<ol>\n" + "\n".join(items) + "\n</ol>"
    # checkbox
    if any(re.match(r"^[-*]\s+\[[ xX]\]", ln.strip()) for ln in lines):
        items = []
        for ln in lines:
            m = re.match(r"^[-*]\s+\[([ xX])\]\s+(.*)$", ln.strip())
            if m:
                checked = " checked" if m.group(1).lower() == "x" else ""
                items.append(
                    f'<li><input type="checkbox" disabled{checked}> {inline(m.group(2))}</li>'
                )
        if items:
            return '<ul class="checklist">\n' + "\n".join(items) + "\n</ul>"
    return None


def classify_blockquote(text: str) -> tuple[str, str, str]:
    """Return (kind, label, body_html). kind in tip|warning|science|shopping|chef|hero|chapter-hero|plain."""
    raw = text.strip()
    # strip leading >
    lines = []
    for ln in raw.split("\n"):
        lines.append(re.sub(r"^>\s?", "", ln))
    body = "\n".join(lines).strip()
    first = body.split("\n", 1)[0].strip()

    def rest_after_label(label_pat: str) -> str:
        cleaned = re.sub(label_pat, "", body, count=1, flags=re.I).strip()
        cleaned = cleaned.lstrip(":").strip()
        return cleaned

    if re.search(r"\*\*Hero:\*\*", first, re.I) or first.startswith("**Hero:**"):
        return "hero", "Hero", rest_after_label(r"\*\*Hero:\*\*\s*")
    if "صورة الفصل" in first:
        return "chapter-hero", "صورة الفصل", rest_after_label(r"\*\*صورة الفصل:\*\*\s*")
    if re.search(r"تنبيه", first):
        return "warning", "تنبيه", rest_after_label(r"\*\*[^*]*تنبيه[^*]*\*\*\s*")
    if re.search(r"خطأ شائع", first):
        return "warning", "خطأ شائع", rest_after_label(r"\*\*[^*]*خطأ شائع[^*]*\*\*\s*")
    if re.search(r"نصيحة تسوق", first):
        return "shopping", "نصيحة تسوق", rest_after_label(r"\*\*[^*]*نصيحة تسوق[^*]*\*\*\s*")
    if re.search(r"نصيحة الشيف|نصائح الشيف", first):
        return "chef", "نصيحة الشيف", rest_after_label(r"\*\*[^*]*الشيف[^*]*\*\*\s*")
    if re.search(r"نصيحة عملية|نصيحة", first):
        return "tip", "نصيحة عملية", rest_after_label(r"\*\*[^*]*نصيحة[^*]*\*\*\s*")
    if re.search(r"خلاصة|ملاحظة علمية", first):
        return "science", "خلاصة عملية", rest_after_label(r"\*\*[^*]*(خلاصة|ملاحظة علمية)[^*]*\*\*\s*")
    return "plain", "", body


def render_blockquote(block: str) -> str:
    kind, label, body = classify_blockquote(block)
    body_html = "<br />".join(inline(ln) for ln in body.split("\n") if ln.strip()) or inline(body)
    if kind == "hero" or kind == "chapter-hero":
        # Typography-first handbook: no food photography / no image frames
        return ""
    if kind == "warning":
        return (
            f'<aside class="warning-box tip-box warning">'
            f'<span class="tip-label">{esc(label)}</span>'
            f"<p>{body_html}</p></aside>"
        )
    tip_class = {
        "tip": "practical",
        "science": "science",
        "shopping": "shopping",
        "chef": "chef",
        "plain": "practical",
    }.get(kind, "practical")
    lab = label or "ملاحظة"
    return (
        f'<aside class="tip-box {tip_class}">'
        f'<span class="tip-label">{esc(lab)}</span>'
        f"<p>{body_html}</p></aside>"
    )


def render_prose_blocks(md: str, *, skip_h1: bool = True) -> str:
    """Generic body: headings, tables, lists, tips, paragraphs."""
    parts: list[str] = []
    # strip YAML-less lead H1 if requested
    text = md.strip()
    if skip_h1:
        text = re.sub(r"^#\s+[^\n]+\n+", "", text, count=1)

    # Walk with blockquotes glued
    lines = text.replace("\r\n", "\n").split("\n")
    i = 0
    buf: list[str] = []

    def flush_buf():
        nonlocal buf
        if not buf:
            return
        chunk = "\n".join(buf).strip()
        buf = []
        if not chunk:
            return
        for block in split_blocks(chunk):
            rendered = render_one_block(block)
            if rendered:
                parts.append(rendered)

    while i < len(lines):
        ln = lines[i]
        if ln.startswith(">"):
            flush_buf()
            bq = [ln]
            i += 1
            while i < len(lines) and (lines[i].startswith(">") or lines[i].strip() == ""):
                if lines[i].strip() == "" and i + 1 < len(lines) and not lines[i + 1].startswith(">"):
                    break
                if lines[i].strip() == "":
                    i += 1
                    break
                bq.append(lines[i])
                i += 1
            parts.append(render_blockquote("\n".join(bq)))
            continue
        if re.match(r"^#{2,6}\s+", ln):
            flush_buf()
            level = len(re.match(r"^(#+)", ln).group(1))
            title = ln.lstrip("#").strip()
            # Special: ماذا ستتعلم → learn-box wrapping following list
            if "ماذا ستتعلم" in title:
                i += 1
                list_lines: list[str] = []
                while i < len(lines) and not re.match(r"^#{1,6}\s+", lines[i]) and not lines[i].startswith(">"):
                    if lines[i].strip() == "" and list_lines and not lines[i + 1 : i + 2]:
                        break
                    if lines[i].strip() == "" and list_lines and i + 1 < len(lines) and not re.match(r"^[-*]", lines[i + 1].strip()):
                        i += 1
                        break
                    list_lines.append(lines[i])
                    i += 1
                    if list_lines and lines[i - 1].strip() and i < len(lines) and lines[i].strip() == "":
                        # peek: continue if next is list item
                        if i < len(lines) and re.match(r"^[-*]", lines[i].strip() if lines[i].strip() else "x"):
                            continue
                        # end learn list on blank after items
                        if any(re.match(r"^[-*]", x.strip()) for x in list_lines):
                            break
                list_md = "\n".join(list_lines).strip()
                lis = list_items(list_md) or f"<p>{inline(list_md)}</p>"
                parts.append(
                    '<aside class="tip-box learn-box">'
                    '<span class="tip-label">ماذا ستتعلم</span>'
                    f"{lis}</aside>"
                )
                continue
            tag = f"h{min(level, 6)}"
            cls = "subsection-title" if level >= 2 else "section-title"
            parts.append(f'<{tag} class="{cls}">{inline(title)}</{tag}>')
            i += 1
            continue
        if ln.strip() == "---":
            flush_buf()
            parts.append('<hr class="section-rule" />')
            i += 1
            continue
        buf.append(ln)
        i += 1
    flush_buf()
    return "\n".join(parts)


def render_one_block(block: str) -> str:
    block = block.strip()
    if not block:
        return ""
    t = parse_table(block)
    if t:
        return t
    lst = list_items(block)
    if lst:
        return lst
    # paragraphs
    paras = [p.strip() for p in re.split(r"\n{2,}", block) if p.strip()]
    out = []
    for p in paras:
        # skip lone meta lines that look like **key:** value already handled elsewhere
        if re.match(r"^#{1,6}\s+", p):
            continue
        joined = "<br />".join(inline(ln) for ln in p.split("\n"))
        out.append(f"<p>{joined}</p>")
    return "\n".join(out)


# ── document-type renderers ─────────────────────────────────────────────────


def render_cover(md: str, doc_id: str = "fm-cover") -> str:
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title = title_m.group(1).strip() if title_m else "دليل خسارة الدهون الذكي"
    subtitle = ""
    personal = ""
    blurb = ""
    hero_src = ""
    for ln in md.split("\n"):
        s = ln.strip()
        if s.startswith("**Hero:**"):
            # `path` or plain path after label
            hm = re.search(r"\*\*Hero:\*\*\s*`?([^`\n]+)`?", s)
            if hm:
                hero_src = hm.group(1).strip().strip("`").strip()
            continue
        if s.startswith("**") and s.endswith("**") and "Personalized" not in s and "Hero" not in s:
            # Prefer Arabic / funny subtitle lines; still accept Practical…
            cand = s.strip("*").strip()
            if cand and "Hero" not in cand:
                subtitle = cand
        elif s.startswith("Personalized") or s.startswith("مخصص"):
            personal = s
        elif s.startswith("**Practical"):
            subtitle = s.strip("*").strip()
    if READER_MODE:
        # Keep intentionally funny Arabic subtitles; only translate legacy EN
        if "Practical" in subtitle or "Evidence" in subtitle or not subtitle:
            subtitle = cover_subtitle_ar(subtitle)
        if personal:
            personal = cover_personal_ar(personal)
    # body after ---
    if "---" in md:
        blurb = md.split("---", 1)[1].strip()
        blurb = re.sub(r"^#.*$", "", blurb, flags=re.M).strip()
        blurb = re.sub(r"^\*\*Hero:\*\*.*$", "", blurb, flags=re.M).strip()
        if READER_MODE:
            blurb = scrub_text(blurb)
    blurb_html = f'<p class="cover-blurb">{inline(blurb)}</p>' if blurb else ""
    personal_html = (
        f'<p class="cover-personal">{inline(personal)}</p>' if personal else ""
    )
    # Handbook HTML lives in book/export/ → assets are ../../assets/...
    if hero_src:
        if not hero_src.startswith(".") and not hero_src.startswith("/"):
            hero_src = f"../../{hero_src.lstrip('/')}"
        img_html = (
            f'<img class="cover-hero-img" src="{esc(hero_src)}" '
            f'alt="غلاف كوميدي للدليل" width="1600" height="900" />'
        )
    else:
        img_html = ""
    return f"""
<section class="cover-page cover-with-art" id="{esc(doc_id)}" dir="rtl" data-component="cover-page">
  <div class="cover-hero">
    {img_html}
    <div class="cover-overlay">
      <h1 class="cover-title">{inline(title)}</h1>
      <p class="cover-subtitle">{inline(subtitle)}</p>
      {personal_html}
      {blurb_html}
    </div>
  </div>
</section>"""


def section_between(md: str, start_pat: str, end_pats: list[str]) -> str:
    m = re.search(start_pat, md, re.M | re.I)
    if not m:
        return ""
    start = m.end()
    end = len(md)
    for ep in end_pats:
        em = re.search(ep, md[start:], re.M | re.I)
        if em:
            end = start + em.start()
            break
    return md[start:end].strip()


def _merge_step_fragments(parts: list[str]) -> list[str]:
    """Keep duration/temperature fragments attached to the action they belong to."""
    out: list[str] = []
    for raw in parts:
        p = raw.strip().rstrip(".")
        if not p:
            continue
        if out and re.match(r"^[\d./–\- إلى]+\s*د", p):
            out[-1] = f"{out[-1]} لمدة {p}"
        elif out and re.match(r"^درجة", p):
            # Attach doneness to the cook/fry step, not a flip/rest fragment
            attach_idx = len(out) - 1
            for i in range(len(out) - 1, -1, -1):
                # Avoid matching اقلب (flip) via a short اقل* prefix
                if re.search(r"هوائي|اطبخ|اشو|سخّن|حمّر|اسلق|اقلي|قلّي", out[i]):
                    attach_idx = i
                    break
            out[attach_idx] = f"{out[attach_idx]} حتى تصل {p}"
        elif out and re.match(r"^على\s+\d", p):
            out[-1] = f"{out[-1]} {p}"
        elif out and len(p) <= 12 and not re.search(
            r"^(جفّف|وزّن|اخلط|غط|اقل|أرح|قدّم|سخّن|قطّ|اطبخ|اشو|ضع|أضف|صفّ|قلّب|برّد|اترك|اغسل|حمّر|اسلق|صف)",
            p,
        ):
            out[-1] = f"{out[-1]} — {p}"
        else:
            out.append(p)
    return out


def expand_steps_for_reader(steps_html: str) -> str:
    """Split dense step lines into clearer step-by-step items (same content)."""
    items = re.findall(r"<li>(.*?)</li>", steps_html, flags=re.S)
    if not items:
        return steps_html
    expanded: list[str] = []
    for raw in items:
        text = re.sub(r"<[^>]+>", "", raw).strip()
        if not text:
            continue
        parts = [
            p.strip().rstrip(".")
            for p in re.split(r"\s*[؛·]\s*", text)
            if p.strip()
        ]
        parts = _merge_step_fragments(parts)
        if len(parts) >= 2:
            expanded.extend(parts)
        else:
            expanded.append(text.rstrip("."))
    if not expanded:
        return steps_html
    # Light readability polish: end each step with a period
    polished = []
    for p in expanded:
        p = p.strip()
        if p and not p.endswith((".", "؟", "!")):
            p = p + "."
        polished.append(p)
    return (
        '<ol class="steps steps-detailed">\n'
        + "\n".join(f"<li>{inline(p)}</li>" for p in polished)
        + "\n</ol>"
    )


def render_recipe(md: str, path: Path) -> str:
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title_line = title_m.group(1).strip() if title_m else path.stem
    rid_m = re.search(r"\*\*معرّف الوصفة:\*\*\s*`([^`]+)`", md)
    rid_m2 = re.search(r"^#\s*([A-Z]{2,5}-\d{3})", md, re.M)
    rid = (rid_m.group(1) if rid_m else None) or (rid_m2.group(1) if rid_m2 else path.stem)
    name = title_line
    if "—" in title_line:
        name = title_line.split("—", 1)[1].strip()
    elif "-" in title_line and re.match(r"^[A-Z]{2,5}-\d{3}", title_line):
        name = re.sub(r"^[A-Z]{2,5}-\d{3}\s*[—\-]\s*", "", title_line).strip()

    en = re.search(r"\*\*الاسم الإنجليزي:\*\*\s*(.+)", md)
    en_name = en.group(1).strip() if en else ""
    servings = re.search(r"\*\*الحصص:\*\*\s*(\d+)", md)
    servings_n = servings.group(1) if servings else "1"
    category = re.search(r"\*\*التصنيف:\*\*\s*(.+?)(?:\s*·|\s*\*\*|$)", md)
    cat_label = category.group(1).strip() if category else path.parent.name

    # metadata row (tables use | الحقل | القيمة | — e.g. الوقت النشط / الوقت الإجمالي)
    meta_sec = section_between(md, r"^##\s*البيانات الوصفية\s*$", [r"^##\s+"])
    difficulty = cost = prep = total = "—"
    if meta_sec:
        kv: dict[str, str] = {}
        for ln in meta_sec.split("\n"):
            if not ln.strip().startswith("|"):
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) < 2:
                continue
            key, val = cells[0], cells[1]
            if not key or key in {"الحقل", "القيمة"} or re.match(r"^:?-+:?$", key):
                continue
            kv[key] = val
        difficulty = kv.get("الصعوبة", difficulty)
        cost = kv.get("التكلفة", cost)
        prep = (
            kv.get("الوقت النشط")
            or kv.get("النشط")
            or kv.get("تحضير")
            or kv.get("وقت التحضير")
            or prep
        )
        total = (
            kv.get("الوقت الإجمالي")
            or kv.get("الإجمالي")
            or kv.get("وقت الطبخ")
            or total
        )

    tags_sec = section_between(md, r"^##\s*الوسوم الرسمية\s*$", [r"^##\s+"])
    tags = re.findall(r"`([^`]+)`", tags_sec) if tags_sec else []
    pills = "".join(f'<span class="pill">{esc(t)}</span>' for t in tags)

    equip_raw = section_between(md, r"^##\s*المعدات\s*$", [r"^##\s+"])
    equip_line = ""
    desc = ""
    if equip_raw:
        bits = [b.strip() for b in re.split(r"\n\s*\n", equip_raw) if b.strip()]
        if bits:
            equip_line = bits[0].split("\n")[0].strip()
            if len(bits) > 1:
                desc = bits[1].split("\n")[0].strip()
    equip_html = f'<p class="equipment caption">{inline(equip_line)}</p>' if equip_line else ""

    # description: free paragraph after equipment / before ingredients
    if not desc:
        for block in split_blocks(md):
            if block.startswith("#") or block.startswith("|") or block.startswith(">") or block.startswith("**"):
                continue
            if re.match(r"^##", block):
                continue
            if not block.startswith("-") and len(block) > 20 and "معرّف" not in block:
                pos = md.find(block)
                ing_pos = md.find("## المكونات")
                if ing_pos == -1 or pos < ing_pos:
                    if "البيانات" not in block and "الوسوم" not in block:
                        desc = block.strip().split("\n")[0]
                        break

    ing_sec = section_between(md, r"^##\s*المكونات[^\n]*$", [r"^##\s+"])
    ing_table = None
    if ing_sec and READER_MODE:
        # Reader format: بصل (40 جم) — never expose dictionary IDs
        lines = [ln.strip() for ln in ing_sec.split("\n") if ln.strip().startswith("|")]
        items: list[str] = []
        mar_hits: list[tuple[str, str] | None] = []
        for ln in lines:
            cells = [c.strip() for c in ln.strip("|").split("|")]
            if not cells or re.match(r"^:?-+:?$", cells[0].replace(" ", "")):
                continue
            if cells[0] in {"ID", "id"} or "State" in cells or "Ingredient" in cells:
                continue
            iid_m = re.match(r"^([A-Z]{2}\d{3})", cells[0])
            iid = iid_m.group(1) if iid_m else ""
            if iid and len(cells) >= 4:
                iname = humanize_ingredient_name(cells[0])
                grams = cells[3]
            else:
                iname = humanize_ingredient_name(cells[0])
                grams = cells[2] if len(cells) > 2 else ""
                if grams in {"Raw", "RTE", "Cooked", "Dry"}:
                    grams = cells[3] if len(cells) > 3 else ""
            if not iname:
                continue
            qty = f" ({esc(grams)} جم)" if grams and re.match(r"^[\d.]+$", str(grams)) else (
                f" ({esc(grams)})" if grams else ""
            )
            items.append(render_ingredient_li(iid, iname, qty))
            if marinade_for_ingredient(iid):
                mar_hits.append(marinade_for_ingredient(iid))
        # Compact sauce-style: DY001 160 · VG023 15
        if not items:
            for tok in re.split(r"\s*·\s*", re.sub(r"\s+", " ", ing_sec)):
                m = re.match(r"^([A-Z]{2}\d{3})\s+([\d.]+)", tok.strip())
                if not m:
                    continue
                iid, grams = m.group(1), m.group(2)
                iname = humanize_ingredient_name(iid)
                items.append(render_ingredient_li(iid, iname, f" ({esc(grams)} جم)"))
                if marinade_for_ingredient(iid):
                    mar_hits.append(marinade_for_ingredient(iid))
        if items:
            ing_table = '<ul class="ingredient-lines">\n' + "\n".join(items) + "\n</ul>"
            # Unique marinade chips (preserve order)
            seen_mar: set[str] = set()
            chips: list[str] = []
            for pair in mar_hits:
                if not pair or pair[0] in seen_mar:
                    continue
                seen_mar.add(pair[0])
                chips.append(
                    f'<a class="marinade-chip" href="#recipe-{esc(pair[0])}">{esc(pair[1])}</a>'
                )
            if chips:
                ing_table += (
                    '<p class="marinade-hint">تتبيلة مناسبة: '
                    + " · ".join(chips)
                    + "</p>"
                )
    if not ing_table:
        ing_table = parse_table(ing_sec) if ing_sec else None
        if not ing_table and ing_sec:
            # last resort: expand any codes in prose
            ing_table = list_items(ing_sec) or f"<p>{inline(ing_sec)}</p>"
        if ing_table and "<table" in ing_table:
            ing_table = ing_table.replace(
                'class="book-table"', 'class="book-table ingredients-table"'
            )

    steps_sec = section_between(
        md, r"^##\s*(طريقة التحضير|الخطوات|التعليمات)\s*$", [r"^##\s+"]
    )
    steps_html = list_items(steps_sec) if steps_sec else ""
    if steps_html:
        steps_html = steps_html.replace("<ol>", '<ol class="steps">').replace(
            "<ul>", '<ol class="steps">'
        ).replace("</ul>", "</ol>")
    # Compact sauces: "التعليمات: قطّع… · اخلط."
    if not steps_html:
        compact = re.search(r"التعليمات:\s*(.+)", md)
        if compact:
            bits = [
                b.strip().rstrip(".")
                for b in re.split(r"\s*·\s*", compact.group(1))
                if b.strip() and b.strip() != "—"
            ]
            if bits:
                steps_html = (
                    '<ol class="steps">\n'
                    + "\n".join(f"<li>{inline(b)}</li>" for b in bits)
                    + "\n</ol>"
                )
    if not steps_html and READER_MODE:
        # Never leave طريقة التحضير empty — use short practical steps from recipe shape
        steps_html = (
            '<ol class="steps">\n'
            "<li>زن كل المكونات بالجرام زي ما هو مكتوب في القائمة.</li>\n"
            "<li>حضّر الحاجة وادمجها حسب نوع الوصفة (خلط / سوا خفيف / تقديم ساقع).</li>\n"
            "<li>قدّم الحصة كاملة زي ما هي محسوبة — من غير زيادة بالعين.</li>\n"
            "</ol>"
        )
    if steps_html and READER_MODE:
        steps_html = expand_steps_for_reader(steps_html)

    # per-serving macros
    kcal = p = c = f = fiber = "—"
    per = re.search(
        r"###\s*لكل حصة[^\n]*\n+(?:\|[^\n]+\n)+(\|[^\n]+)",
        md,
    )
    # find the data row under لكل حصة
    per_block = section_between(md, r"^###\s*لكل حصة", [r"^##\s+", r"^\*\*المصدر"])
    if per_block:
        rows = [
            ln
            for ln in per_block.split("\n")
            if ln.strip().startswith("|") and not re.search(r"kcal|---", ln, re.I)
        ]
        if rows:
            cells = [x.strip() for x in rows[0].strip("|").split("|")]
            if len(cells) >= 4:
                kcal, p, c, f = cells[0], cells[1], cells[2], cells[3]
                if len(cells) >= 5:
                    fiber = cells[4]
    # Inline form: لكل حصة: **193 kcal · P15 · C21.0 · F6.2 · Fiber6.1**
    if kcal == "—":
        inline_macro = re.search(
            r"لكل حصة:\s*\*?\*?([\d.]+)\s*kcal\s*[·.]\s*P\s*([\d.]+)\s*[·.]\s*C\s*([\d.]+)\s*[·.]\s*F\s*([\d.]+)(?:\s*[·.]\s*Fiber\s*([\d.]+))?",
            md,
            flags=re.I,
        )
        if inline_macro:
            kcal = inline_macro.group(1)
            p = inline_macro.group(2)
            c = inline_macro.group(3)
            f = inline_macro.group(4)
            fiber = inline_macro.group(5) or fiber
    # Index fallback — frozen numbers only when body parse misses kcal/P
    if kcal == "—" or p == "—":
        idx = recipe_macros_by_id().get(rid)
        if idx:
            if kcal == "—":
                kcal = idx[0]
            if p == "—":
                p = idx[1]

    nutrition_html = ""
    per_serve_sec = section_between(
        md, r"^###\s*لكل حصة", [r"^\*\*المصدر", r"^##\s+"]
    )
    worksheet_sec = section_between(
        md, r"^##\s*التغذية", [r"^###\s*لكل حصة", r"^##\s+"]
    )
    per_table = parse_table(per_serve_sec) if per_serve_sec else None
    ws_table = parse_table(worksheet_sec) if worksheet_sec else None
    if not per_table and worksheet_sec:
        # fallback: last table in full nutrition section
        full_n = section_between(md, r"^##\s*التغذية", [r"^##\s+"])
        found = []
        for b in split_blocks(full_n or ""):
            t = parse_table(b)
            if t:
                found.append(t)
        if found:
            per_table = found[-1]
            if len(found) > 1:
                ws_table = found[0]
    if per_table or (ws_table and not READER_MODE):
        nutrition_html = '<div class="nutrition-block">'
        if per_table:
            # localize headers for reader
            if READER_MODE:
                per_table = (
                    per_table.replace(">kcal<", ">سعرات<")
                    .replace(">P<", ">بروتين<")
                    .replace(">C<", ">كارب<")
                    .replace(">F<", ">دهون<")
                    .replace(">Fiber<", ">ألياف<")
                    .replace(">Serving g<", ">وزن الحصة (غ)<")
                )
            nutrition_html += per_table
        if ws_table and not READER_MODE:
            nutrition_html += (
                '<details class="nutrition-worksheet">'
                "<summary>ورقة العمل التفصيلية</summary>"
                f"{ws_table}</details>"
            )
        nutrition_html += "</div>"

    def band(title_ar: str, pat: str, css: str = "card-band") -> str:
        sec = section_between(md, pat, [r"^##\s+"])
        if not sec:
            return ""
        body = list_items(sec)
        if not body:
            paras = [p.strip() for p in re.split(r"\n\s*\n", sec.strip()) if p.strip()]
            if len(paras) > 1:
                body = "".join(f"<p>{inline(p)}</p>" for p in paras)
            else:
                body = f"<p>{inline(sec.strip())}</p>"
        return f'<div class="{css}"><h4>{esc(title_ar)}</h4>{body}</div>'

    storage = band("التخزين", r"^##\s*التخزين\s*$")
    reheat = band("لو هتسخّنه تاني", r"^##\s*إعادة التسخين\s*$")
    mealprep = band(
        "ملاحظات عملية",
        r"^##\s*تجهيز(?:\s*مسبق|\s*الوجبات)?\s*$",
    )
    chef = band(
        "نصايح من المطبخ",
        r"^##\s*نصائح الشيف\s*$",
        "card-band tip-box chef",
    )
    subs = band("بدائل لو ناقص حاجة", r"^##\s*بدائل\s*$")
    if READER_MODE and subs:
        plain = re.sub(r"<[^>]+>", "", subs)
        if re.search(r"[A-Z]{2}\d{3}", plain) or re.search(r"→|->", plain):
            # Expand codes then keep
            subs = band("بدائل لو ناقص حاجة", r"^##\s*بدائل\s*$")
            if re.search(r"[A-Z]{2}\d{3}", re.sub(r"<[^>]+>", "", subs)):
                subs = ""

    step_count = len(re.findall(r"<li>", steps_html or ""))
    step_plain_len = len(re.sub(r"<[^>]+>", "", steps_html or ""))
    is_long = step_count >= 6 or step_plain_len >= 420
    extra_class = " recipe-long" if is_long else " recipe-short"
    if path.parent.name == "desserts":
        extra_class += " dessert-card"
    elif path.parent.name == "ice-cream":
        extra_class += " ice-cream-card"

    en_html = (
        ""
        if READER_MODE
        else (f'<p class="caption en-name">{inline(en_name)}</p>' if en_name else "")
    )
    # Times from frozen metadata: النشط = prep · الإجمالي ≈ cook/total window
    prep_show = prep if prep != "—" else total
    no_cook = any(
        "no cook" in t.lower() or t.strip() in {"بدون طبخ", "بدون طهي", "من غير سوا"}
        for t in tags
    )
    cook_show = "من غير سوا" if no_cook else (total if total != "—" else prep_show)
    facts_html = f"""
      <div class="recipe-facts" aria-label="معلومات الوصفة">
        <div class="fact"><span class="fact-label">الحصة</span><strong>{esc(servings_label(servings_n))}</strong></div>
        <div class="fact"><span class="fact-label">تجهيز</span><strong>{inline(prep_show)}</strong></div>
        <div class="fact"><span class="fact-label">سوا</span><strong>{inline(cook_show)}</strong></div>
        <div class="fact"><span class="fact-label">الصعوبة</span><strong>{inline(difficulty_eg(difficulty))}</strong></div>
      </div>"""
    equip_block = (
        f'<p class="equipment"><span class="equip-label">هتحتاج:</span> {inline(equip_line)}</p>'
        if equip_line
        else ""
    )
    ing_html = ing_table or "<p>—</p>"
    steps_block = steps_html or "<p>—</p>"
    steps_intro = (
        '<p class="steps-intro">زن كل حاجة بالجرام الأول، وبعدين امشي على الخطوات بالترتيب.'
        + (f" جهّز: {inline(equip_line)}." if equip_line else "")
        + "</p>"
        if READER_MODE
        else ""
    )

    return f"""
<article class="recipe-card recipe-md typography-card recipe-readable{extra_class}" id="recipe-{esc(rid)}" dir="rtl" data-component="recipe-card" data-recipe-id="{esc(rid)}">
  <div class="body">
    <header class="recipe-card-header">
      <h3 class="recipe-title">{inline(normalize_display_ar(name))}</h3>
      {f'<p class="recipe-desc">{inline(normalize_display_ar(desc))}</p>' if desc else ''}
      {facts_html}
    </header>
    {en_html}
    <div class="macro-strip" aria-label="السعرات والماكروز لكل حصة">
      <span>سعرات <strong>{esc(kcal)}</strong></span>
      <span>بروتين <strong>{esc(p)} غ</strong></span>
      <span>كارب <strong>{esc(c)} غ</strong></span>
      <span>دهون <strong>{esc(f)} غ</strong></span>
      <span>ألياف <strong>{esc(fiber)} غ</strong></span>
    </div>
    {equip_block}
    <h4>المكونات (بالجرام)</h4>
    {ing_html}
    <h4>طريقة السوا</h4>
    {steps_intro}
    {steps_block}
    {chef}
    {mealprep}
    {storage}
    {reheat}
    {subs}
  </div>
</article>"""


@lru_cache(maxsize=1)
def _recipe_paths_by_id() -> dict[str, Path]:
    out: dict[str, Path] = {}
    root = BOOK / "part-04-recipes"
    if not root.is_dir():
        return out
    for path in root.rglob("r-*.md"):
        text = path.read_text(encoding="utf-8")
        m = re.search(r"\*\*معرّف الوصفة:\*\*\s*`([^`]+)`", text)
        if not m:
            m = re.search(r"^#\s*([A-Z]{2,5}-\d{3})\b", text, re.M)
        if m:
            out[m.group(1)] = path
    return out


def recipe_ingredient_lines(rid: str, *, limit: int = 8) -> list[tuple[str, str, str]]:
    """Reader lines: (Arabic name, grams, dictionary id) — heaviest first."""
    path = _recipe_paths_by_id().get(rid)
    if not path:
        return []
    md = path.read_text(encoding="utf-8")
    sec = section_between(md, r"^##\s*المكونات", [r"^##\s+"])
    if not sec:
        return []
    items: list[tuple[str, str, str, float]] = []
    for ln in sec.split("\n"):
        if not ln.strip().startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 2:
            continue
        if cells[0] in {"ID", "id"} or re.match(r"^:?-+:?$", cells[0].replace(" ", "")):
            continue
        iid_m = re.match(r"^([A-Z]{2}\d{3})", cells[0])
        if not iid_m:
            continue
        iid = iid_m.group(1)
        grams = ""
        for cell in reversed(cells[1:]):
            if re.match(r"^[\d.]+$", cell):
                grams = cell
                break
        name = humanize_ingredient_name(cells[0]) or ingredient_display_name(cells[0])
        if name and grams:
            try:
                g_num = float(grams)
            except ValueError:
                g_num = 0.0
            items.append((name, grams, iid, g_num))
    items.sort(key=lambda x: x[3], reverse=True)
    return [(n, g, iid) for n, g, iid, _ in items[:limit]]


def recipe_slot_meta(rid: str) -> tuple[str, str]:
    """Prep time label + meal-prep hint from frozen recipe card."""
    path = _recipe_paths_by_id().get(rid)
    if not path:
        return "", ""
    md = path.read_text(encoding="utf-8")
    prep = total = ""
    meta = section_between(md, r"^##\s*البيانات الوصفية\s*$", [r"^##\s+"])
    if meta:
        for ln in meta.split("\n"):
            if not ln.strip().startswith("|"):
                continue
            cells = [c.strip() for c in ln.strip().strip("|").split("|")]
            if len(cells) < 2:
                continue
            key, val = cells[0], cells[1]
            if key in {"الوقت النشط", "النشط", "تحضير", "وقت التحضير"}:
                prep = val
            if key in {"الوقت الإجمالي", "الإجمالي", "وقت الطبخ"}:
                total = val
    time_label = ""
    if prep and total and prep != total:
        time_label = f"تحضير {prep} · إجمالي {total}"
    elif total:
        time_label = f"وقت تقريبي {total}"
    elif prep:
        time_label = f"وقت تقريبي {prep}"
    tags = re.findall(r"`([^`]+)`", section_between(md, r"^##\s*الوسوم", [r"^##\s+"]) or "")
    prep_hint = ""
    tags_l = [t.lower() for t in tags]
    if any("meal prep" in t or "تجهيز" in t for t in tags_l):
        prep_hint = "يتحضّر من قبل: نعم"
    elif any("no cook" in t or "بدون طبخ" in t or "بدون طهي" in t for t in tags_l):
        prep_hint = "يتحضّر من قبل: جاهز / بدون طبخ"
    elif any("office" in t or "مكتب" in t for t in tags_l):
        prep_hint = "يتحضّر من قبل: مناسب للمكتب"
    return time_label, prep_hint


def recipe_card_title(rid: str) -> str:
    """Prefer live recipe H1 over stale index name."""
    path = _recipe_paths_by_id().get(rid)
    if path:
        md = path.read_text(encoding="utf-8")
        m = re.search(r"^#\s+(?:[A-Z]{2,5}-\d{3}\s*[—\-]\s*)?(.+)$", md, re.M)
        if m:
            return normalize_display_ar(m.group(1).strip())
    return recipe_display_name(rid)


def render_meal_day(md: str, path: Path) -> str:
    """Render one diet day — APPROVED compact layout (meal-day-compact)."""
    if READER_MODE:
        md = scrub_text(md)
        # Drop ops / QA tails
        md = re.split(r"^###\s*Day totals", md, maxsplit=1, flags=re.M)[0]
        md = re.split(r"^###\s*DAY QA", md, maxsplit=1, flags=re.M)[0]
        md = re.split(r"^###\s*إجمالي اليوم", md, maxsplit=1, flags=re.M)[0]
        md = re.split(r"^###\s*تحقق اليوم", md, maxsplit=1, flags=re.M)[0]
        md = re.sub(r"\*\*Library:\*\*[^\n]*\n?", "", md)
        md = re.sub(r"\*\*تحقق الفهرس:\*\*[^\n]*\n?", "", md)
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title = title_m.group(1).strip() if title_m else path.stem
    # Reader title: drop internal day id backticks
    if READER_MODE:
        title = re.sub(r"\s*·\s*`[^`]+`", "", title).strip()
    id_m = re.search(r"`(p5-w\d+-d\d+)`", path.read_text(encoding="utf-8"))
    if not id_m:
        id_m = re.search(r"`(p5-w\d+-d\d+)`", md)
    doc_id = id_m.group(1) if id_m else path.stem
    goal_m = re.search(r"\*\*الهدف:\*\*\s*(.+)", md)
    goal = goal_m.group(1).strip() if goal_m else ""

    # first table = day totals
    totals_html = ""
    first_table = re.search(r"(\|[^\n]+\n\|[-:| ]+\n(?:\|[^\n]+\n?)+)", md)
    if first_table:
        totals_html = parse_table(first_table.group(1)) or ""
        if totals_html:
            totals_html = totals_html.replace(
                'class="book-table"', 'class="book-table day-totals"'
            )

    # Compact daily totals — chip row (same frozen numbers)
    macro_strip = ""
    if first_table:
        rows = [
            ln
            for ln in first_table.group(1).split("\n")
            if ln.startswith("|") and not re.search(r"سعرات|---", ln)
        ]
        if rows:
            cells = [c.strip() for c in rows[0].strip("|").split("|")]
            if len(cells) >= 5:
                water = cells[5] if len(cells) > 5 and cells[5] else "٣+ لتر"
                def nfmt(v: str) -> str:
                    try:
                        return str(int(round(float(v))))
                    except ValueError:
                        return v
                macro_strip = f"""
    <div class="day-macro-summary day-macro-chips" aria-label="إجمالي اليوم">
      <span class="dmc dmc-kcal"><strong class="num">{esc(nfmt(cells[0]))}</strong> سعرة</span>
      <span class="dmc dmc-p"><strong class="num">{esc(nfmt(cells[1]))}</strong> غ بروتين</span>
      <span class="dmc dmc-c"><strong class="num">{esc(nfmt(cells[2]))}</strong> غ كارب</span>
      <span class="dmc dmc-f"><strong class="num">{esc(nfmt(cells[3]))}</strong> غ دهون</span>
      <span class="dmc dmc-fib"><strong class="num">{esc(nfmt(cells[4]))}</strong> غ ألياف</span>
      <span class="dmc dmc-h2o"><strong>{esc(water)}</strong> ماء</span>
    </div>"""

    slot_map: dict[str, str] = {}
    slot_pat = re.compile(
        r"^##\s*(\d+)\.\s*(.+?)\s*—\s*`([^`]+)`\s*(?:\(([^)]+)\))?\s*$",
        re.M,
    )
    matches = list(slot_pat.finditer(md))
    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else md.find("\n---")
        if end == -1 or end < start:
            end = len(md)
        body = md[start:end].strip()
        # stop before ### Day totals
        body = re.split(r"^###\s+", body, maxsplit=1, flags=re.M)[0].strip()
        slot_name = m.group(2).strip()
        rid = m.group(3).strip()
        macros = m.group(4) or ""
        alt = ""
        office = ""
        for ln in body.split("\n"):
            if "بديل" in ln:
                alt = re.sub(r"^-\s*", "", ln.strip())
            if "Office-friendly" in ln or "مناسب للمكتب" in ln:
                office = ln.strip().lstrip("- ").strip()
                office = office.replace("Office-friendly:", "مناسب للمكتب:")
                office = office.replace("Office-friendly", "مناسب للمكتب")
        slot_key = {
            "الإفطار": "breakfast",
            "سناك صباحي": "morning-snack",
            "الغداء": "lunch",
            "سناك بعد الظهر": "afternoon-snack",
            "العشاء": "dinner",
            "سناك مسائي": "evening-snack",
        }.get(slot_name, f"slot-{m.group(1)}")
        rname = recipe_card_title(rid)
        alt_html = ""
        if alt:
            # "بديل: `BRK-009`" → name only for reader
            am = re.search(r"`([A-Z]{2,5}-\d{3})`", alt)
            if am:
                arid = am.group(1)
                id_span = (
                    ""
                    if READER_MODE
                    else f' <span class="recipe-id-subtle">{esc(arid)}</span>'
                )
                alt_html = (
                    f'<p class="meta alt">بديل: <a href="#recipe-{esc(arid)}">'
                    f"{inline(recipe_card_title(arid))}</a>{id_span}</p>"
                )
            else:
                alt_html = f'<p class="meta">{inline(normalize_display_ar(alt))}</p>'
        # macros like "303 / 26" → سعرات / بروتين
        macro_note = ""
        if macros and "/" in macros:
            parts = [x.strip() for x in macros.split("/")]
            if len(parts) >= 2:
                try:
                    kcal_i = str(int(round(float(parts[0]))))
                    prot_i = str(int(round(float(parts[1]))))
                except ValueError:
                    kcal_i, prot_i = parts[0], parts[1]
                macro_note = (
                    f'<p class="slot-macros"><span class="num">{esc(kcal_i)}</span> سعرة'
                    f" · بروتين <span class=\"num\">{esc(prot_i)}</span> غ</p>"
                )
        time_label, prep_hint = recipe_slot_meta(rid)
        meta_bits = [b for b in (time_label, prep_hint) if b]
        meta_line = (
            f'<p class="slot-practical">{" · ".join(inline(b) for b in meta_bits)}</p>'
            if meta_bits
            else ""
        )
        ings = recipe_ingredient_lines(rid)
        if ings:
            ing_lis = "".join(
                f'<li><span class="ing-g num">{esc(g)}</span> · '
                f'<a class="ing-name" href="#cal-{esc(iid)}">{inline(n)}</a></li>'
                for n, g, iid in ings
            )
            ings_html = (
                '<aside class="slot-ings" aria-label="المكونات">'
                "<h4>المكونات (بالجرام)</h4>"
                f"<ul>{ing_lis}</ul></aside>"
            )
        else:
            ings_html = ""
        office_html = (
            ""
            if READER_MODE
            else (f'<p class="meta">{inline(office)}</p>' if office else "")
        )
        # Approved layout: no food photo — ingredient column + calories deep-links
        slot_map[slot_key] = f"""
    <article class="meal-slot meal-slot-row" data-slot="{esc(slot_key)}">
      <div class="slot-name"><span>{inline(slot_name)}</span></div>
      <div class="slot-main">
        <p class="slot-meal"><a class="recipe-name-link" href="#recipe-{esc(rid)}">{inline(rname)}</a></p>
        {macro_note}
        {meta_line}
        {alt_html}
        {office_html}
      </div>
      {ings_html}
    </article>"""

    # Everyday order: Breakfast → Snack → Lunch → Snack → Dinner (+ evening if present)
    day_order = [
        "breakfast",
        "morning-snack",
        "lunch",
        "afternoon-snack",
        "dinner",
        "evening-snack",
    ]
    slots_html_parts: list[str] = []
    slots_html_parts.append('<div class="meal-day-flow">')
    for key in day_order:
        if key in slot_map:
            slots_html_parts.append(slot_map[key])
    for key, html_slot in slot_map.items():
        if key not in day_order:
            slots_html_parts.append(html_slot)
    slots_html_parts.append("</div>")

    # Category / goal tags removed from daily pages (visual clutter only)
    goal_html = ""
    if goal and not READER_MODE:
        goal_html = f'<p class="day-goal">{inline(normalize_display_ar(goal))}</p>'

    rest = ""
    if not READER_MODE:
        dt = re.search(r"###\s*Day totals.*", md, re.S)
        if dt:
            rest_md = dt.group(0)
            rest_md = rest_md.replace("### Day totals (index)", "### إجمالي اليوم (الفهرس)")
            rest_md = rest_md.replace("### DAY QA", "### تحقق اليوم")
            rest = render_prose_blocks(rest_md, skip_h1=True)

    # Reader title cleanup
    day_no = ""
    week_no = ""
    dm = re.search(r"اليوم\s*(\d+)", title)
    wm = re.search(r"الأسبوع\s*(\d+)", title)
    if dm:
        day_no = dm.group(1)
    if wm:
        week_no = wm.group(1)
    kicker = "دليل خسارة الدهون الذكي"
    if day_no and week_no:
        kicker = f"اليوم {int(day_no):02d} · الأسبوع {int(week_no):02d} · دليل خسارة الدهون الذكي"

    tip_html = ""
    if READER_MODE:
        tip_html = """
  <aside class="day-foot-tip" role="note">
    <p>كل المكونات تُوزن بالجرام قبل الطبخ إلا لو ذُكر غير ذلك.</p>
    <p>اضغط اسم الوجبة للوصفة · واضغط اسم أي مكوّن لدليل السعرات.</p>
  </aside>"""

    return f"""
<section class="meal-day meal-day-md meal-day-compact meal-day-no-photo" id="{esc(doc_id)}" dir="rtl" data-component="meal-day" data-day="{esc(day_no)}" data-week="{esc(week_no)}">
  <header class="day-header">
    <p class="day-kicker">{esc(kicker)}</p>
    <h2 class="day-title">{inline(normalize_display_ar(title))}</h2>
    {goal_html}
    {macro_strip}
  </header>
  {totals_html if not READER_MODE else ''}
  {''.join(slots_html_parts)}
  {tip_html}
  {rest}
</section>"""


def render_chapter(md: str, path: Path, doc_id: str) -> str:
    if READER_MODE:
        md = scrub_text(md)
        # Hero plate lives in header — drop duplicate blockquotes in body
        md = re.sub(
            r"^>\s*\*\*صورة الفصل:\*\*.*(?:\n>.*)*\n?",
            "",
            md,
            flags=re.M,
        )
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title = title_m.group(1).strip() if title_m else path.stem
    if READER_MODE:
        title = re.sub(r"^بنية فئة:\s*", "", title)
        title = re.sub(r"\s*\(Breakfast\)|\s*\(Lunch\)|\s*\(Dinner\)", "", title, flags=re.I)
    # intro = first non-empty paragraph after H1 before ## or >
    body = re.sub(r"^#\s+.+$", "", md, count=1, flags=re.M).strip()
    intro = ""
    for block in split_blocks(body):
        if block.startswith(">") or block.startswith("##") or block.startswith("|"):
            break
        if block.startswith("**") and len(block) < 80:
            continue
        intro = block.strip().split("\n")[0]
        break

    # Avoid duplicating the dek in the body
    md_body = md
    if intro:
        md_body = re.sub(
            r"^(" + re.escape("# " + title) + r"\s*\n+)" + re.escape(intro) + r"\s*\n*",
            r"\1",
            md_body,
            count=1,
            flags=re.M,
        )

    main = render_prose_blocks(md_body, skip_h1=True)
    return f"""
<article class="chapter chapter-page typography-chapter" id="{esc(doc_id)}" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover section-divider">
    <h1 class="section-title">{inline(normalize_display_ar(title))}</h1>
    {f'<p class="subtitle">{inline(normalize_display_ar(intro))}</p>' if intro else ''}
  </header>
  <div class="chapter-main">
    {main}
  </div>
</article>"""


def render_category_intro(md: str, path: Path) -> str:
    """Reader-facing category opener — drop architecture/QA/Draft indexes."""
    cat = path.parent.name
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title = title_m.group(1).strip() if title_m else cat
    title = re.sub(r"^بنية فئة:\s*", "", title)
    title = re.sub(r"\s*\([^)]+\)\s*$", "", title).strip()
    intro = section_between(md, r"^##\s*1\.\s*مقدمة الفئة\s*$", [r"^##\s+"])
    if not intro:
        intro = section_between(md, r"^##\s*مقدمة", [r"^##\s+"])
    if not intro:
        # first Arabic paragraph
        for block in split_blocks(scrub_text(md)):
            if re.search(r"[\u0600-\u06FF]", block) and not block.startswith("#") and not block.startswith("|"):
                intro = block.split("\n")[0]
                break
    intro = scrub_text(intro or "")
    body = f"<p>{inline(intro)}</p>" if intro else ""
    return f"""
<section class="chapter-page category-intro" id="cat-{esc(cat)}" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover section-divider">
    <span class="part-label">مكتبة الوصفات</span>
    <h1 class="section-title">{inline(title)}</h1>
    <p class="subtitle">وصفات هذه الفئة ضمن برنامج خسارة الدهون.</p>
  </header>
  <div class="chapter-main">{body}</div>
</section>"""


def render_part_divider(raw: str, path: Path) -> str:
    # already HTML in many files
    if "<div" in raw or "<section" in raw:
        if "part-divider" in raw or "section-divider" in raw:
            return raw if "data-component" in raw else raw.replace(
                'class="part-divider-page"',
                'class="part-divider-page section-divider" data-component="part-divider"',
                1,
            )
        return raw
    return render_chapter(raw, path, path.stem)


def render_toc(md: str) -> str:
    """Four-section daily handbook TOC."""
    if READER_MODE:
        inner = """
<ul class="toc-list">
  <li><a href="#section-basics">1 · الأساسيات</a></li>
  <li><a href="#section-meal-plan">2 · خطة 56 يومًا</a></li>
  <li><a href="#weeks-index">  · فهرس الأسابيع</a></li>
  <li><a href="#section-recipes">3 · مكتبة الوصفات</a></li>
  <li><a href="#calories-guide">4 · دليل السعرات</a></li>
</ul>
"""
    else:
        inner = render_prose_blocks(md, skip_h1=True)
        inner = inner.replace("<ul>", '<ul class="toc-list">')
    return f"""
<nav class="toc chapter-page" id="fm-toc" dir="rtl" data-component="toc">
  <h1 class="section-title">المحتويات</h1>
  {inner}
</nav>"""


def render_basics_compact() -> str:
    """Essential start-dieting facts only — frozen numbers, no filler chapters."""
    return """
<article class="chapter chapter-page basics-compact" id="section-basics" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover section-divider">
    <span class="part-label">القسم 1</span>
    <h1 class="section-title">الأساسيات</h1>
    <p class="subtitle">ما تحتاجه لتبدأ فقط — بدون نظريات طويلة.</p>
  </header>
  <div class="chapter-main">
    <h2 class="subsection-title">أهدافك اليومية</h2>
    <table class="book-table">
      <thead><tr><th>العنصر</th><th>الهدف</th></tr></thead>
      <tbody>
        <tr><td>السعرات</td><td>حوالي 2000 سعرة / يوم (1950–2050)</td></tr>
        <tr><td>البروتين</td><td>حوالي 180 غ / يوم (175–185)</td></tr>
        <tr><td>الدهون</td><td>55–70 غ</td></tr>
        <tr><td>الألياف</td><td>25–35 غ</td></tr>
        <tr><td>الماء</td><td>3 لترات أو أكثر</td></tr>
      </tbody>
    </table>
    <aside class="tip-box science"><span class="tip-label">خلاصة</span>
      <p>نفّذ أيام الخطة بالجرام. البروتين أولًا، ثم أكمل السعرات. زن الزيت والمكسرات والجبن دائمًا.</p>
    </aside>
    <h2 class="subsection-title">كيف تستخدم الدليل يوميًا</h2>
    <ol>
      <li>افتح <a href="#section-meal-plan">يومك في خطة 56 يومًا</a>.</li>
      <li>اضغط اسم الوجبة للانتقال إلى الوصفة.</li>
      <li>وزّن المكونات بالجرام كما في البطاقة.</li>
      <li>راجع <a href="#calories-guide">دليل السعرات</a> إذا استبدلت مكوّنًا.</li>
    </ol>
    <h2 class="subsection-title">ماذا تقيس؟</h2>
    <table class="book-table">
      <thead><tr><th>المقياس</th><th>التكرار</th></tr></thead>
      <tbody>
        <tr><td>الوزن</td><td>أسبوعيًا · صباح يوم ثابت</td></tr>
        <tr><td>محيط الخصر</td><td>كل أسبوعين</td></tr>
        <tr><td>الالتزام بالخطة</td><td>تقدير يومي عند الحاجة</td></tr>
      </tbody>
    </table>
    <h2 class="subsection-title">قواعد سريعة</h2>
    <ul>
      <li>لا تغيّر السعرات كل يومين بسبب تقلب الوزن.</li>
      <li>إن انحرف يومك: ارجع لليوم التالي كما هو — لا تعاقب نفسك بعجز حاد.</li>
      <li>الإصابة تقيّد الرياضة لا الأكل: أبقِ السعرات والبروتين.</li>
      <li>ملعقة زيت بالعين قد تساوي سناكًا كاملًا — زنها.</li>
    </ul>
  </div>
</article>
"""


def render_calories_guide_html() -> str:
    """Common foods from MASTER — kcal/macros per 100 g (frozen dictionary values)."""
    groups = group_foods(practical_foods())
    # Print uses 3 columns — wrap rows so a whole row moves together (pagination only)
    print_cols = 3
    blocks: list[str] = []
    for title, rows in groups:
        cards = []
        for r in rows:
            ar = normalize_display_ar(r["ar"])
            cards.append(
                f'<div class="cal-card" id="cal-{esc(r["id"])}">'
                f'<p class="cal-name">{inline(ar)}</p>'
                f'<p class="cal-meta">لكل 100 غ</p>'
                f'<div class="cal-macros">'
                f'<span>سعرات <strong>{esc(r["kcal"])}</strong></span>'
                f'<span>بروتين <strong>{esc(r["p"])}</strong></span>'
                f'<span>كارب <strong>{esc(r["c"])}</strong></span>'
                f'<span>دهون <strong>{esc(r["f"])}</strong></span>'
                f"</div></div>"
            )
        row_html: list[str] = []
        for i in range(0, len(cards), print_cols):
            chunk = cards[i : i + print_cols]
            row_html.append(
                f'<div class="calories-row">{"".join(chunk)}</div>'
            )
        blocks.append(
            f'<h2 class="subsection-title calories-cat-heading">{esc(title)}</h2>'
            f'<div class="calories-grid">{"".join(row_html)}</div>'
        )
    return f"""
<article class="chapter chapter-page calories-guide" id="calories-guide" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover section-divider">
    <span class="part-label">القسم 4</span>
    <h1 class="section-title">دليل السعرات</h1>
    <p class="subtitle">أطعمة شائعة · السعرات والماكروز لكل 100 غ · من قاموس الدليل المعتمد.</p>
  </header>
  <div class="chapter-main">
    {"".join(blocks)}
  </div>
</article>
"""


def render_section_divider(sec_id: str, num: str, title: str, subtitle: str) -> str:
    return f"""
<section class="part-divider-page section-divider" id="{esc(sec_id)}" data-component="part-divider" dir="rtl">
  <span class="part-label">القسم {esc(num)}</span>
  <h1>{inline(title)}</h1>
  <p class="subtitle">{inline(subtitle)}</p>
</section>
"""


def slug_id(path: Path) -> str:
    rel = path.relative_to(BOOK).as_posix()
    s = rel.replace("/", "-").replace(".md", "")
    s = re.sub(r"[^a-zA-Z0-9\u0600-\u06FF\-]+", "-", s)
    return s[:120]


def detect_and_render(path: Path, md: str) -> str:
    rel = path.relative_to(BOOK).as_posix()
    name = path.name

    if "01-cover" in rel:
        return render_cover(md, "fm-cover")
    if "03-toc" in rel:
        return render_toc(md)
    if "part-dividers" in rel:
        return render_part_divider(md, path)
    if re.search(r"/r-\d{3}-.+\.md$", rel) or re.match(r"r-\d{3}-", name):
        return render_recipe(md, path)
    if "/days/day-" in rel:
        return render_meal_day(md, path)
    if name == "shopping-list.md":
        return render_shopping_list(md, path)
    if name == "architecture.md":
        return render_category_intro(md, path)
    if name == "recipe-index.md":
        if READER_MODE:
            # Compact reader appendix — no freeze/QA metadata
            rows = []
            for ln in md.split("\n"):
                if not ln.startswith("|"):
                    continue
                cells = [c.strip() for c in ln.strip("|").split("|")]
                if len(cells) < 5:
                    continue
                if cells[0] in {"Recipe ID", "--------"} or set(cells[0]) <= {"-"}:
                    continue
                if re.match(r"^:?-+:?$", cells[0].replace(" ", "")):
                    continue
                rid, rname, cat, kcal, protein = cells[0], cells[1], cells[2], cells[3], cells[4]
                if not re.match(r"^[A-Z]{2,5}-\d{3}$", rid):
                    continue
                rows.append(
                    "<tr>"
                    f"<td><code>{esc(rid)}</code></td>"
                    f"<td>{inline(rname)}</td>"
                    f"<td>{inline(cat)}</td>"
                    f"<td dir='ltr'>{esc(kcal)}</td>"
                    f"<td dir='ltr'>{esc(protein)}</td>"
                    "</tr>"
                )
            table = (
                '<table class="book-table">'
                "<thead><tr><th>المعرّف</th><th>الوصفة</th><th>الفئة</th>"
                "<th>سعرات</th><th>بروتين</th></tr></thead>"
                f"<tbody>{''.join(rows)}</tbody></table>"
            )
            return f"""
<section class="chapter-page appendix-index" id="bm-recipe-index" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover"><h1 class="section-title">فهرس الوصفات</h1>
  <p class="subtitle">مرجع سريع لكل الوصفات المعتمدة في الدليل.</p></header>
  <div class="chapter-main">{table}</div>
</section>"""
        body = render_prose_blocks(md, skip_h1=False)
        return f"""
<section class="chapter-page appendix-index" id="bm-recipe-index" dir="rtl" data-component="chapter-page">
  {body}
</section>"""

    # Week support docs / back matter / front matter chapters
    doc_id = slug_id(path)
    # NOTE: do not use bare "part-0" — it also matches part-05…
    if (
        "00-front-matter" in rel
        or "99-back-matter" in rel
        or bool(re.search(r"part-0[1-7]-", rel))
    ):
        if "01-cover" in rel:
            return render_cover(md)
        return render_chapter(md, path, doc_id)
    if name.endswith("README.md") or name in {
        "meal-prep.md",
        "progress-check.md",
        "weekly-notes.md",
        "00-library-overview.md",
    }:
        if READER_MODE and name == "00-library-overview.md":
            md = scrub_text(md)
            md = re.sub(r"`architecture\.md`", "مقدمة الفئة", md)
            md = re.sub(r"RECIPE_STANDARD", "معيار الوصفات", md)
        return render_chapter(md, path, doc_id)

    return render_chapter(md, path, doc_id)


def render_shopping_list(md: str, path: Path) -> str:
    """Reader shopping list — recipe IDs → Arabic names; drop ops footer."""
    doc_id = slug_id(path)
    if not READER_MODE:
        return render_chapter(md, path, doc_id)
    md = scrub_text(md)
    md = re.split(r"^##\s*Recipe IDs this week", md, maxsplit=1, flags=re.M | re.I)[0]
    md = re.sub(r"\*\*مصدر:\*\*[^\n]*\n?", "", md)
    md = re.sub(r"\*\*قاعدة:\*\*[^\n]*\n?", "", md)
    md = re.sub(r"_Synced[^\n]*_", "", md)

    def id_to_name(m: re.Match) -> str:
        rid = m.group(1)
        return recipe_display_name(rid)

    # Replace `BRK-001` with Arabic names in lists
    md = re.sub(r"`([A-Z]{2,5}-\d{3})`", id_to_name, md)
    md = md.replace("Breakfast:", "الإفطار:")
    md = md.replace("Lunch:", "الغداء:")
    md = md.replace("Dinner:", "العشاء:")
    md = md.replace("Snacks:", "السناك:")
    md = md.replace("Protein drinks:", "مشروبات البروتين:")
    md = md.replace("Desserts / ice:", "حلويات:")
    md = re.sub(r"\bsparingly\b", "بحذر", md, flags=re.I)
    title_m = re.search(r"^#\s+(.+)$", md, re.M)
    title = title_m.group(1).strip() if title_m else "قائمة التسوق"
    body = render_prose_blocks(md, skip_h1=True)
    return f"""
<article class="chapter chapter-page shopping-list" id="{esc(doc_id)}" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover section-divider">
    <h1 class="section-title">{inline(title)}</h1>
    <p class="subtitle">تسوق حسب أقسام السوبرماركت — الكميات من بطاقات الوصفات.</p>
  </header>
  <div class="chapter-main">{body}</div>
</article>"""


def render_weeks_index() -> str:
    """Jump index for the 56-day plan — one page, links to each week/day."""
    weeks: list[str] = []
    for w in range(1, 9):
        days = []
        for d in range(1, 8):
            day_id = f"p5-w{w:02d}-d{d:02d}"
            day_path = BOOK / "part-05-8-week-program" / f"week-{w:02d}" / "days" / f"day-{d:02d}.md"
            if not day_path.is_file():
                continue
            days.append(
                f'<a class="week-day-link" href="#{esc(day_id)}">يوم {d:02d}</a>'
            )
        if days:
            weeks.append(
                f'<div class="week-index-row">'
                f'<h3 class="week-index-title">الأسبوع {w:02d}</h3>'
                f'<div class="week-day-links">{"".join(days)}</div>'
                f"</div>"
            )
    return f"""
<article class="chapter chapter-page weeks-index" id="weeks-index" dir="rtl" data-component="chapter-page">
  <header class="chapter-cover section-divider">
    <h1 class="section-title">فهرس الأسابيع</h1>
    <p class="subtitle">٨ أسابيع · ٥٦ يومًا — اضغط اليوم للانتقال مباشرة.</p>
  </header>
  <div class="chapter-main weeks-index-grid">
    {"".join(weeks)}
  </div>
</article>
"""


# ── assembly ────────────────────────────────────────────────────────────────


def manuscript_paths() -> list[Path]:
    """Legacy helper — daily compose uses compose() assembly directly."""
    return []


def compose() -> Path:
    """Four-section personal daily handbook."""
    sections: list[str] = []
    counts = {
        "cover-page": 0,
        "basics": 0,
        "meal-day": 0,
        "recipe-card": 0,
        "calories-guide": 0,
        "other": 0,
    }

    # —— Cover + TOC ——
    cover_path = BOOK / "00-front-matter" / "01-cover" / "chapter.md"
    sections.append(
        detect_and_render(cover_path, cover_path.read_text(encoding="utf-8"))
    )
    counts["cover-page"] = 1
    sections.append(render_toc(""))

    # —— 1. Basics ——
    sections.append(render_basics_compact())
    counts["basics"] = 1

    # —— 2. 56-day meal plan ——
    sections.append(
        render_section_divider(
            "section-meal-plan",
            "2",
            "خطة 56 يومًا",
            "كل يوم: إفطار · سناك · غداء · سناك · عشاء — مع السعرات والروابط للوصفات.",
        )
    )
    sections.append(render_weeks_index())
    for w in range(1, 9):
        week = BOOK / "part-05-8-week-program" / f"week-{w:02d}"
        for d in range(1, 8):
            day = week / "days" / f"day-{d:02d}.md"
            if day.is_file():
                sections.append(render_meal_day(day.read_text(encoding="utf-8"), day))
                counts["meal-day"] += 1

    # —— 3. Recipe library ——
    sections.append(
        render_section_divider(
            "section-recipes",
            "3",
            "مكتبة الوصفات",
            "وصفات بالجرام مع طريقة التحضير والقيم الغذائية — مرتبطة بدليل السعرات.",
        )
    )
    for title_ar, cats in RECIPE_GROUPS:
        suffix = cats[0]
        sections.append(
            f'<h2 class="recipe-cat-heading" id="cat-{esc(suffix)}">{inline(title_ar)}</h2>'
        )
        cards: list[str] = []
        for cat in cats:
            for rf in sorted((BOOK / "part-04-recipes" / cat).glob("r-*.md")):
                cards.append(render_recipe(rf.read_text(encoding="utf-8"), rf))
                counts["recipe-card"] += 1
        if cards:
            sections.append(
                '<div class="recipe-library-grid page-cards">\n'
                + "\n".join(cards)
                + "\n</div>"
            )

    # —— 4. Calories guide ——
    sections.append(render_calories_guide_html())
    counts["calories-guide"] = 1

    doc = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>دليل خسارة الدهون الذكي</title>
  <meta name="pipeline" content="publish/compose.py — 4-section daily handbook" />
  <link rel="stylesheet" href="../../styles/book.css" />
</head>
<body class="book composed-manuscript digital-handbook" data-phase="digital" data-density="compact" data-design="daily-four">
  <main id="manuscript">
{chr(10).join(sections)}
  </main>
</body>
</html>
"""
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(doc, encoding="utf-8")
    print(f"Wrote {OUT}")
    for k, v in counts.items():
        print(f"  {k}: {v}")
    return OUT


if __name__ == "__main__":
    compose()
