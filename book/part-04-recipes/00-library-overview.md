# الجزء الرابع — مكتبة الوصفات (بنية المكتبة)

مرجع الهيكل قبل كتابة أي وصفة. لا تُولد الوصفات عشوائيًا؛ كل فئة لها قواعدها ثم تُكتب وصفةً وصفة داخل فئتها فقط.

---

## ترتيب الفئات (قراءة وتنفيذ)

1. الإفطار  
2. الغداء  
3. العشاء  
4. السناك  
5. اللفائف  
6. الشوربات  
7. القلاية الهوائية  
8. المشويات  
9. وصفات مصرية صحية  
10. وصفات سعودية صحية  
11. صلصات صحية  
12. حلويات صحية  
13. آيس كريم صحي  
14. مشروبات بروتين  

كل فئة لها ملف: `architecture.md` داخل مجلدها.

---

## الحد الأدنى (RECIPE_STANDARD)

| الفئة | الحد الأدنى |
|------|-------------|
| Breakfast | 30 |
| Lunch | 40 |
| Dinner | 40 |
| Snacks | 30 |
| Wraps | 20 |
| Soups | 15 |
| Air Fryer | 25 |
| Grill | 20 |
| Egyptian | 30 |
| Saudi | 20 |
| Sauces | 20 |
| Desserts | 40 |
| Ice Cream | 20 |
| Protein Drinks | 15 |

---

## اتفاقية التسمية العامة

- **معرّف الوصفة:** `CAT-NNN` (مثال: `BRK-001`)  
- **ملف Markdown:** `r-NNN-slug-en.md` داخل مجلد الفئة  
- **الاسم العربي:** عنوان وصفي فريد — لا «وصفة دجاج 1»  
- **المكونات:** أسماء قاموسية من `INGREDIENTS.md` + وزن بالجرام  
- **الوسوم:** من `INGREDIENT_TAGS.md` فقط  

### بادئات الفئات

| الفئة | البادئة |
|------|---------|
| Breakfast | `BRK` |
| Lunch | `LUN` |
| Dinner | `DIN` |
| Snacks | `SNK` |
| Wraps | `WRP` |
| Soups | `SOP` |
| Air Fryer | `ARF` |
| Grill | `GRL` |
| Egyptian | `EGY` |
| Saudi | `SAU` |
| Sauces | `SAUCE` |
| Desserts | `DST` |
| Ice Cream | `ICE` |
| Protein Drinks | `PRD` |

---

## قالب بطاقة الوصفة (ثابت لكل الفئات)

1. صورة Hero (placeholder حتى توفر صورة مرخّصة)  
2. الاسم  
3. وصف قصير + لماذا ستعجبك  
4. حقائق سريعة (تحضير · طبخ · حصص · صعوبة)  
5. المكونات (غرام · نيء/مطبوخ)  
6. الأدوات  
7. الخطوات  
8. القيم الغذائية  
9. نصائح الشيف  
10. التخزين  
11. إعادة التسخين  
12. تجهيز مسبق  
13. بدائل  
14. أخطاء شائعة  
15. وصفات ذات صلة  

---

## سير العمل

1. إكمال `architecture.md` لكل فئة ← **تم**  
2. كتابة فئة كاملة حتى حدها الأدنى  
3. QA للفئة (`QA_GATE` / قائمة الفئة)  
4. الانتقال تلقائيًا للفئة التالية — لا تُكتب كل الفئات دفعة واحدة  

### Production lock

من الآن (ARF → PRD): التغذية **محسوبة من القاموس فقط** — انظر [`../../PRODUCTION_RULES.md`](../../PRODUCTION_RULES.md) و [`../../dictionary/MASTER.md`](../../dictionary/MASTER.md).  
ممنوع التقدير. أضف المكوّن للقاموس قبل استخدامه.

### تقدّم الوصفات

| الفئة | الحد | المكتوب | QA تغذية |
|------|------|---------|----------|
| Breakfast | 30 | 30 | Legacy estimates → recal later |
| Lunch | 40 | 40 | Legacy estimates → recal later |
| Dinner | 40 | 40 | Legacy estimates → recal later |
| Snacks | 30 | 30 | Legacy estimates → recal later |
| Wraps | 20 | 20 | Legacy estimates → recal later |
| Soups | 15 | 15 | Legacy estimates → recal later |
| Air Fryer | 25 | 25 | PASS (dictionary calc) |
| Grill | 20 | 20 | PASS (dictionary calc) |
| Egyptian | 30 | 30 | PASS (dictionary calc) |
| Saudi | 20 | 20 | PASS (dictionary calc) |
| Sauces | 20 | 20 | PASS (dictionary calc) |
| Desserts | 40 | 40 | PASS (dictionary calc) |
| Ice Cream | 20 | 20 | PASS (dictionary calc) |
| Protein Drinks | 15 | 15 | PASS (dictionary calc) |

---

## فهرس ملفات البنية

- [الإفطار](./breakfast/architecture.md)  
- [الغداء](./lunch/architecture.md)  
- [العشاء](./dinner/architecture.md)  
- [السناك](./snacks/architecture.md)  
- [اللفائف](./wraps/architecture.md)  
- [الشوربات](./soups/architecture.md)  
- [القلاية الهوائية](./air-fryer/architecture.md)  
- [المشويات](./grill/architecture.md)  
- [مصرية](./egyptian/architecture.md)  
- [سعودية](./saudi/architecture.md)  
- [صلصات](./sauces/architecture.md)  
- [حلويات](./desserts/architecture.md)  
- [آيس كريم](./ice-cream/architecture.md)  
- [مشروبات بروتين](./protein-drinks/architecture.md)  
