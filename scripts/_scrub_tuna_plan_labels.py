# -*- coding: utf-8 -*-
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "book" / "part-05-8-week-program"
repl = {
    "BRK-007": "بيض بالطماطم على عيش",
    "BRK-023": "فول وجبنة قريش",
    "BRK-030": "أومليت جبنة قريش",
    "LUN-003": "بسلة بالجزر فراخ",
    "LUN-016": "مكرونة بصلصة وكفتة",
    "LUN-027": "شاورما فراخ وعاء",
    "LUN-038": "صينية بطاطس وكفتة",
    "LUN-040": "علبة مكتب دجاج وأرز",
    "SNK-005": "بيض مسلوق وطماطم",
    "SNK-030": "حمص وعيش سن",
    "DIN-040": "عشاء بيض وبطاطس",
}
for p in root.rglob("shopping-list.md"):
    t = p.read_text(encoding="utf-8")
    nt = t
    for rid, name in repl.items():
        nt = re.sub(rf"`{rid}`\s*—\s*[^\n]+", f"`{rid}` — {name}", nt)
    nt = nt.replace("سمك/تونة", "سمك").replace("تونة/سمك", "سمك")
    if nt != t:
        p.write_text(nt, encoding="utf-8")
        print("shop", p.relative_to(root))
for p in root.rglob("meal-prep.md"):
    t = p.read_text(encoding="utf-8")
    nt = (
        t.replace("سلطة مكرونة تونة", "شاورما فراخ وعاء")
        .replace("سلطة تونة باردة ليوم الاثنين المكتب", "وجبة مكتب فراخ وأرز")
        .replace("تونة درج للطوارئ", "سناك حمص وعيش للدرج")
        .replace("علبة طوارئ تونة+زبادي في الدرج", "علبة مكتب عملية (بيض/قريش/فراخ) في الدرج")
    )
    if nt != t:
        p.write_text(nt, encoding="utf-8")
        print("prep", p.relative_to(root))
print("ok")
