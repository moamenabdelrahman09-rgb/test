# -*- coding: utf-8 -*-
"""Phase 2 — reader-facing cleanup helpers for the composer."""
from __future__ import annotations

import re

from names import normalize_display_ar, servings_label  # noqa: F401 — re-exported

INTERNAL_LINE_PATTERNS = [
    r"(?i)\bDraft\b",
    r"(?i)\bPASS\b",
    r"(?i)\bFAIL\b",
    r"(?i)\bFROZEN\b",
    r"(?i)\bQA\b",
    r"(?i)production\s*lock",
    r"(?i)architecture",
    r"dictionary/",
    r"MASTER\.md",
    r"recipe-index\.md",
    r"EXPORT_ORDER",
    r"LAYOUT_STANDARD",
    r"Phase\s*[0-9]",
    r"Library:\s*Recipe Library",
    r"تحقق الفهرس",
    r"DAY QA",
    r"WEEK_QA",
    r"Source of truth",
    r"CONDITIONAL",
    r"\[PLACEHOLDER\]",
    r"PLACEHOLDER",
    r"r-\d{3}-[a-z0-9\-]+\.md",
    r"`architecture\.md`",
]


def scrub_text(text: str) -> str:
    if not text:
        return text
    lines = []
    for ln in text.split("\n"):
        if any(re.search(p, ln) for p in INTERNAL_LINE_PATTERNS):
            # Keep line only if it is mostly Arabic reader content with a minor token —
            # otherwise drop. For checklist "PASS" style ops lines: drop.
            if re.search(r"(?i)\b(Draft|PASS|FAIL|FROZEN|QA|PLACEHOLDER|architecture|dictionary/)\b", ln):
                continue
            if re.search(r"r-\d{3}-[a-z0-9\-]+\.md|Library:|تحقق الفهرس|DAY QA", ln):
                continue
        lines.append(ln)
    out = "\n".join(lines)
    out = re.sub(r"\[PLACEHOLDER\]", "", out)
    out = re.sub(r"dictionary/MASTER\.md", "", out)
    out = re.sub(r"\*\*المصدر:\*\*\s*", "", out)
    return out


def humanize_ingredient_name(cell: str) -> str:
    """Dictionary ID → Arabic MASTER name (reader-facing)."""
    from names import ingredient_display_name

    return ingredient_display_name(cell)


def state_ar(state: str) -> str:
    m = {
        "Raw": "نيء",
        "RTE": "جاهز",
        "Cooked": "مطبوخ",
        "Dry": "جاف",
    }
    return m.get(state.strip(), state)


def toc_href_to_anchor(href: str) -> str:
    """Map manuscript relative links to in-document anchors where possible."""
    h = href.strip()
    if h.startswith("#"):
        return h
    # cover
    if "01-cover" in h:
        return "#fm-cover"
    if "03-toc" in h:
        return "#fm-toc"
    if "02-copyright" in h:
        return "#00-front-matter-02-copyright-chapter"
    if "04-welcome" in h:
        return "#00-front-matter-04-welcome-chapter"
    if "05-how-to-use" in h:
        return "#00-front-matter-05-how-to-use-chapter"
    # recipes category
    m = re.search(r"part-04-recipes/([a-z0-9\-]+)/architecture", h)
    if m:
        return f"#cat-{m.group(1)}"
    # chapter paths …/06-profile-goals/chapter.md
    m = re.search(r"(part-\d+-[a-z\-]+)/(\d{2}-[a-z0-9\-]+)/chapter\.md", h)
    if m:
        return f"#{m.group(1)}-{m.group(2)}-chapter"
    m = re.search(r"(part-0[67]-[a-z\-]+)/([a-z\-]+)/chapter\.md", h)
    if m:
        return f"#{m.group(1)}-{m.group(2)}-chapter"
    m = re.search(r"99-back-matter/([a-z\-]+)/chapter\.md", h)
    if m:
        return f"#99-back-matter-{m.group(1)}-chapter"
    m = re.search(r"week-(\d{2})/README", h)
    if m:
        return f"#part-05-8-week-program-week-{m.group(1)}-README"
    if "part-05-8-week-program/README" in h:
        return "#part-05-8-week-program-README"
    if "recipe-index" in h:
        return "#bm-recipe-index"
    # strip .md visibility — still jump top if unknown
    return "#manuscript"


def cover_personal_ar(text: str) -> str:
    if not text:
        return "مخصص لمؤمن"
    if "Moamen" in text or "Personalized" in text:
        return "مخصص لمؤمن"
    return text


def cover_subtitle_ar(text: str) -> str:
    if not text:
        return "دليل عملي مبني على الأدلة"
    if "Practical" in text or "Evidence" in text:
        return "دليل عملي مبني على الأدلة"
    return text
