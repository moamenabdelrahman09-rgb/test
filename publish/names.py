# -*- coding: utf-8 -*-
"""Arabic display names for recipes + ingredients (dictionary MASTER)."""
from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MASTER = ROOT / "dictionary" / "MASTER.md"
INDEX = ROOT / "book" / "recipe-index.md"

TAG_AR = {
    "Breakfast": "إفطار",
    "Lunch": "غداء",
    "Dinner": "عشاء",
    "Snack": "سناك",
    "High Protein": "بروتين عالي",
    "Quick": "سريع",
    "No Cook": "بدون طبخ",
    "Meal Prep": "تجهيز مسبق",
    "Office Friendly": "مناسب للمكتب",
    "Halal": "حلال",
    "Budget": "اقتصادي",
    "Contains Dairy": "يحتوي ألبان",
    "Contains Eggs": "يحتوي بيض",
    "Stovetop": "موقد",
    "Oven": "فرن",
    "Grill": "شواء",
    "Blender": "خلاط",
    "Emergency Meal": "وجبة طوارئ",
    "Pantry Meal": "من المخزون",
    "Cold Meal": "وجبة باردة",
    "Freezer Friendly": "مجمّد",
    "High Fiber": "ألياف عالية",
    "Lower Carb Option": "كارب أقل",
    "Moderate Cost": "تكلفة متوسطة",
    "Leftover Friendly": "بقايا مناسبة",
    "Comfort Meal": "وجبة مريحة",
    "Beginner": "مبتدئ",
    "Batch Cook": "طبخ دفعات",
    "Omega Rich": "غني بأوميغا",
    "Middle Eastern Inspired": "مستوحى شرق أوسطي",
}


@lru_cache(maxsize=1)
def ingredient_ar_by_id() -> dict[str, str]:
    out: dict[str, str] = {}
    if not MASTER.is_file():
        return out
    for ln in MASTER.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 3:
            continue
        iid, _en, ar = cells[0], cells[1], cells[2]
        if re.match(r"^[A-Z]{2}\d{3}$", iid) and ar and ar != "AR":
            out[iid] = ar
    return out


@lru_cache(maxsize=1)
def recipe_ar_by_id() -> dict[str, str]:
    out: dict[str, str] = {}
    if not INDEX.is_file():
        return out
    for ln in INDEX.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 2:
            continue
        rid, name = cells[0], cells[1]
        if re.match(r"^[A-Z]{2,5}-\d{3}$", rid):
            out[rid] = name
    return out


@lru_cache(maxsize=1)
def recipe_macros_by_id() -> dict[str, tuple[str, str]]:
    """Frozen recipe-index kcal / protein for display fallback only."""
    out: dict[str, tuple[str, str]] = {}
    if not INDEX.is_file():
        return out
    for ln in INDEX.read_text(encoding="utf-8").splitlines():
        if not ln.startswith("|"):
            continue
        cells = [c.strip() for c in ln.strip("|").split("|")]
        if len(cells) < 5:
            continue
        rid = cells[0]
        if re.match(r"^[A-Z]{2,5}-\d{3}$", rid):
            out[rid] = (cells[3], cells[4])
    return out


def expand_dict_codes(text: str) -> str:
    """Replace dictionary / recipe IDs with Arabic reader names (presentation)."""
    if not text:
        return text
    ing = ingredient_ar_by_id()
    recipes = recipe_ar_by_id()

    def ing_qty(m: re.Match) -> str:
        iid, qty = m.group(1), m.group(2)
        name = ing.get(iid, iid)
        return f"{name} ({qty} جم)"

    def ing_bare(m: re.Match) -> str:
        return ing.get(m.group(1), m.group(1))

    def recipe_ref(m: re.Match) -> str:
        return recipes.get(m.group(1), m.group(1))

    out = text
    # ID + grams (+ optional trailing غ): VG009 50 غ → فطر أبيض نيء (50 جم)
    out = re.sub(r"\b([A-Z]{2}\d{3})\s+(\d+(?:\.\d+)?)\s*غ?\b", ing_qty, out)
    out = re.sub(r"\b([A-Z]{2}\d{3})\b", ing_bare, out)
    out = re.sub(r"\b([A-Z]{2,5}-\d{3})\b", recipe_ref, out)
    # Clean leftovers: "(50 جم) غ" / duplicated Arabic name around the expansion
    out = re.sub(r"\((\d+(?:\.\d+)?) جم\)\s*غ\b", r"(\1 جم)", out)
    for name in sorted({n for n in ing.values() if n}, key=len, reverse=True):
        esc_n = re.escape(name)
        out = re.sub(rf"{esc_n}\s+({esc_n}\s*\(\d+(?:\.\d+)? جم\))", r"\1", out)
        out = re.sub(rf"({esc_n}\s*\(\d+(?:\.\d+)? جم\))\s*{esc_n}", r"\1", out)
    out = re.sub(r"(\b[\u0600-\u06FF]{2,})\s+\1\b", r"\1", out)
    return out


def normalize_display_ar(text: str) -> str:
    """Presentation-only Arabic cleanup (source manuscript unchanged)."""
    if not text:
        return text
    out = expand_dict_codes(text)
    out = out.replace("چ", "ش").replace("گ", "ج").replace("پ", "ب").replace("ژ", "ج")
    out = re.sub(r"\bsparingly\b", "بحذر", out, flags=re.I)
    out = re.sub(r"\bOffice-friendly\b", "مناسب للمكتب", out, flags=re.I)
    out = re.sub(r"\bHigh Protein\b", "بروتين عالي", out, flags=re.I)
    out = re.sub(r"\bMeal Prep\b", "تجهيز مسبق", out, flags=re.I)
    out = re.sub(r"\bNo Cook\b", "من غير سوا", out, flags=re.I)
    out = re.sub(r"بدون طبخ|بدون طهي", "من غير سوا", out)
    out = re.sub(r"\bBreakfast\b", "فطار", out, flags=re.I)
    out = re.sub(r"\bLunch\b", "غدا", out, flags=re.I)
    out = re.sub(r"\bDinner\b", "عشا", out, flags=re.I)
    out = re.sub(r"\bSnacks?\b", "سناك", out, flags=re.I)
    out = re.sub(r"\bLegacy estimates\s*→\s*recal later\b", "—", out, flags=re.I)
    out = re.sub(r"(?<!\d)1\s*حصص", "تكفي واحد", out)
    out = re.sub(r"·\s*1\s*حصص", "· تكفي واحد", out)
    out = re.sub(r"^سهل$", "سهلة", out)
    out = re.sub(r"^صعب$", "محتاجة تركيز", out)
    return out


def servings_label(n: str) -> str:
    s = (n or "1").strip()
    if s == "1":
        return "تكفي واحد"
    if s == "2":
        return "تكفي اتنين"
    return f"تكفي {s}"


def difficulty_eg(text: str) -> str:
    """Egyptian tone for difficulty chips."""
    t = (text or "").strip()
    mapping = {
        "سهل": "سهلة",
        "سهلة": "سهلة",
        "متوسط": "متوسطة",
        "متوسطة": "متوسطة",
        "صعب": "محتاجة تركيز",
        "صعبة": "محتاجة تركيز",
        "—": "—",
    }
    return mapping.get(t, t or "—")


def ingredient_display_name(cell: str) -> str:
    """Map ingredient cell like 'DY001 Greek yogurt…' → Arabic master name."""
    s = (cell or "").strip()
    m = re.match(r"^([A-Z]{2}\d{3})\s*(.*)$", s)
    if m:
        iid, rest = m.group(1), m.group(2).strip()
        ar = ingredient_ar_by_id().get(iid)
        if ar:
            return normalize_display_ar(ar)
        # fallback: strip ID, drop proxy notes
        rest = re.sub(r"\s*\([^)]*proxy[^)]*\)", "", rest, flags=re.I).strip()
        return normalize_display_ar(rest or iid)
    return normalize_display_ar(s)


def recipe_display_name(rid: str) -> str:
    return normalize_display_ar(recipe_ar_by_id().get(rid, rid))


def tag_ar(tag: str) -> str:
    return normalize_display_ar(TAG_AR.get(tag, tag))
