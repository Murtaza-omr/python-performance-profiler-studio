# استوديو أداء بايثون والبروفايلر | Python Performance Profiler Studio

**المبرمج مرتضى / Programmer Mortada**

🔗 المعاينة الحية | Live preview: https://murtaza-omr.github.io/python-performance-profiler-studio/
📦 المستودع | Repository: https://github.com/Murtaza-omr/python-performance-profiler-studio

## العربية

استوديو حقيقي لتحليل أداء برامج بايثون من مخرجات `cProfile` الفعلية — مثل أدوات SnakeViz وpy-spy الشائعة في أمريكا وأوروبا، لكن بالعربية والإنجليزية وبتحليل محلي كامل على جهازك.

### الميزات الحقيقية
- قراءة مخرجات `python3 -m cProfile -s cumulative` النصية أو JSON من الأداة المرافقة `profiler_studio.py`.
- لوحة تحكم بارزة: الوقت الكلي، الدوال، الاستدعاءات والأولية، حصة أسخن دالة ذاتياً، تركيز أعلى 5، أعمق استدعاء ذاتي، وحصة كودك من الوقت الذاتي — كلها محسوبة من بروفايلك.
- درجة صحة أداء بخصومات معلنة، أشرطة تراكمي مقابل ذاتي، توزيع وقت حسب التصنيف (كودك/مكتبة قياسية/حزم/مدمج C)، ومخطط انتشار استدعاءات مقابل وقت بمحاور لوغاريتمية.
- جدول قابل للفلترة (حصة دنيا، تصنيف، بحث) والترتيب، وتصدير CSV/JSON/Markdown.
- توصيات محسوبة من بياناتك: نقطة ساخنة، استدعاءات مفرطة، استدعاء ذاتي عميق، انتظار إدخال/إخراج، JSON وRegex ساخنة.
- مقارنة قبل/بعد بمطابقة الدوال بالملف والسطر والاسم وتعليم أي تراجع أكبر من 10% و1ms.
- مساعد صابونة AI (كرة حمراء بعينين تتبعان المؤشر) يجيب عن المشروع وعن أسخن دالة في بياناتك محلياً، والأسئلة العامة عبر موقع صابونة — دون أي مفتاح API منك.

### طريقة الاستخدام
1. افتح رابط المعاينة — ستجد نموذجاً حقيقياً ملتقطاً محللاً جاهزاً.
2. شغّل على جهازك: `python3 -m cProfile -s cumulative script.py > profile.txt`
3. الصق محتوى `profile.txt` في صندوق الإدخال أو ارفع الملف، ثم اضغط «حلّل».
4. اقرأ لوحة التحكم والتوصيات، وفلتر الجدول ورتّبه.
5. بعد أي تحسين، الصق البروفايل الجديد في قسم «مقارنة قبل/بعد» واضغط «قارن الآن» لكشف التراجعات.
6. أو استخدم الأداة المرافقة: `python3 profiler_studio.py run script.py --json profile.json` ثم ارفع الـJSON.

### أداة CLI — profiler_studio.py (مكتبة قياسية فقط)
```bash
python3 profiler_studio.py demo                          # بروفايل تجريبي حقيقي
python3 profiler_studio.py run script.py --json out.json # بروفايل سكربتك
python3 profiler_studio.py analyze profile.txt --top 15  # تحليل ملف cProfile
python3 profiler_studio.py compare before.txt after.txt  # مقارنة وكشف تراجع
```

## English

A real Python performance studio that analyzes actual `cProfile` output — in the spirit of SnakeViz/py-spy tools common in the US and Europe, fully bilingual Arabic/English, with 100% local analysis.

### Real features
- Parses `python3 -m cProfile -s cumulative` text or JSON from the companion `profiler_studio.py`.
- Prominent dashboard: total time, functions, calls and primitive calls, hottest self share, top-5 concentration, deepest recursion ratio, and your code's self-time share — all computed from your profile.
- Transparent health score with listed deductions, cumulative-vs-self bars, self-time by category (your code/stdlib/third-party/built-in C), and a log-log calls-vs-time scatter.
- Filterable/sortable table (min share, category, search) with CSV/JSON/Markdown export.
- Recommendations computed from your data: hotspots, excessive calls, deep recursion, I/O wait, hot JSON and regex.
- Before/after compare matching functions by file:line:name, flagging regressions over 10% and 1ms.
- Sabouna AI assistant (red ball, eyes follow your pointer) answering project and profile-data questions locally, general questions via the Sabouna site — no API key from you, ever.

### How to use
1. Open the live preview — a real captured sample is already analyzed.
2. On your machine run: `python3 -m cProfile -s cumulative script.py > profile.txt`
3. Paste `profile.txt` into the input box or upload the file, then press Analyze.
4. Read the dashboard and recommendations; filter and sort the table.
5. After any optimization, paste the new profile into Before/After and press Compare now to catch regressions.
6. Or use the companion CLI: `python3 profiler_studio.py run script.py --json profile.json` and upload the JSON.

## التواصل | Contact
- Instagram: [@hd34](https://instagram.com/hd34)
- Phone: [+17633422732](tel:+17633422732) · [+447576061496](tel:+447576061496)

**المبرمج مرتضى / Programmer Mortada**
