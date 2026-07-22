# دليل خسارة الدهون الذكي — قرارات معتمدة (مقفولة)

> **تحذير:** التصميم أدناه **نهائي ومقفول**. لا يُغيَّر من Agent الموبايل ولا من أي تنفيذ إلا بنقطة صريحة من المستخدم.

## الأقسام (4 فقط)
1. البداية السريعة
2. خطة الأيام (فهرس أسابيع + 56 يوم + قوائم شراء)
3. مكتبة الوصفات
4. دليل المكونات والبدائل

## تصميم صفحة اليوم (نهائي — لا تغيّر)
- المرجع: `assets/diet-handbook/mockup-day-final.png`
- الشكل: A3 Timeline (نفس الهيكل السابق)
- **الألوان = نفس ألوان خطة 56 يوم** (تيل Modern Calm موحّد):
  - Accent: `#0F766E`
  - تمييز فاتح (خلفيات الأيام/شرائط): `#CCFBF1`
  - خلفية الصفحة: `#F6F7F9`
  - سطح/بطاقات: `#FFFFFF`
  - نص: `#1A1D21` / ثانوي `#5C6570`
  - حدود: `#E4E7EC`
- العنوان: `الأسبوع X  ·  اليوم Y`
- ماكروز مضغوطة أفقية
- وجبات بتايملاين + جرامات
- **محذوف:** التاريخ · «يومك خطوة نحو هدفك» · أهداف · مياه · ملاحظات

> تم توحيد صفحة اليوم على ألوان فهرس الأسابيع (خطة 56 يوم) بدل Forest Mist الأخضر.

## طلبات الأسبوع (نهائي)
- في فهرس الأسابيع: خانة أخيرة → قائمة شراء ذلك الأسبوع
- مرجع فهرس: `assets/diet-handbook/mockup-weeks-shopping.png`
- مرجع شراء: `assets/diet-handbook/mockup-shopping-week01.png`

## مكتبة الوصفات (`book/recipe-library/`) — بدون تعديل المحتوى
| ملف | قسم | عدد |
|-----|-----|-----|
| breakfast_light_recipes_ar.md | فطار | 25 |
| chicken_light_recipes_ar.md | فراخ | 25 |
| pasta_light_recipe_library_ar.md | مكرونة | 25 |
| rice_oriental_light_recipe_library_ar.md | أرز وشرقي | 25 |
| meat_recipe_library_light_ar.md | لحوم | 25 |
| sandwiches_fast_food_light_ar_detailed.md | ساندوتشات | 25 |
| soups_salads_sauces_light_ar_FULL.md | شوربات/سلطات/صوصات | 20 |
| desserts_light_ar_FULL.md | حلويات | 24 |
| juices_smoothies_icecream_light_ar_FULL.md | عصاير/سموذي/آيس كريم | 24 |
| marinades_library_ar_FULL.md | تتبيلات | 25 |

**المجموع:** 243 وصفة

## ملفات العمل الأساسية
- `book/export/Diet.html` — المصدر الحالي
- `publish/print_diet.py` — تصدير PDF
- `publish/rebuild_diet_modern_calm.py` / `publish/build_diet_modern.py` — البناء
- `styles/modern-calm.css` / `styles/modern-calm-handbook.css` — الثيم
- `assets/cover/cover-professional.png` — الغلاف

## لسه متنفّذش (من الكمبيوتر فقط)
- بناء HTML بالقالب النهائي لكل الأيام
- استيراد الوصفات + ربط الروابط
- تصدير PDF ومراجعة
