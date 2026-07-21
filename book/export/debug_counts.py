from pathlib import Path
import re
t = Path(r"c:\Users\mom46\Downloads\diet-handbook-egyptian-expanded-v6 (1).html").read_text(encoding="utf-8")
print("steps steps-detailed:", t.count("steps steps-detailed"))
blocks = list(re.finditer(r'<ol[^>]*steps-detailed[^>]*>(.*?)</ol>', t, re.DOTALL))
print("ol blocks:", len(blocks))
lis = sum(len(re.findall(r"<li", b.group(1))) for b in blocks)
print("li in blocks:", lis)
# expanded only
exp = t[t.find("expanded-recipes"):]
blocks2 = list(re.finditer(r'<ol[^>]*steps-detailed[^>]*>(.*?)</ol>', exp, re.DOTALL))
print("expanded ol blocks:", len(blocks2))
print("expanded li:", sum(len(re.findall(r"<li", b.group(1))) for b in blocks2))
# week links
wi = re.search(r'id="weeks-index".*?</article>', t, re.DOTALL)
if wi:
    print("week-day-link:", wi.group().count("week-day-link"))
    print("p5-w links:", len(re.findall(r"#p5-w\d\d-d\d\d", wi.group())))
