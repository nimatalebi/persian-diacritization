# Persian Diacritization | اعراب‌گذاری فارسی

[English](README.en.md) · [راهنمای اجرا](skills/persian-diacritization/references/workflow.md) · [تغییرات](CHANGELOG.md) · [مشارکت](CONTRIBUTING.md)

![Tests](https://github.com/nimatalebi/persian-diacritization/actions/workflows/test.yml/badge.svg)
![MIT](https://img.shields.io/badge/license-MIT-166651)

A Persian vocalization skill for AI coding assistants. It guides a language model through contextual readings, ezafe and spoken Persian. The optional Python checker verifies text preservation offline.

برای گویندگی، تمرین خواندن و آماده‌سازی متن فارسی برای تبدیل به گفتار. مدل با توجه به جمله حرکت‌ها را انتخاب می‌کند. ابزار پایتون فقط تغییرات نویسه‌ها را می‌سنجد.

| ورودی | خروجی نمونه |
|---|---|
| بارتون رو تحویل گرفتید؟ | بارِتُون رُو تَحْویل گِرِفْتید؟ |
| در خانه را ببند | دَرِ خانِه را بِبَنْد |
| در خانه بمان | دَر خانِه بِمان |

## اجرای محلی بدون سرویس خارجی

برای نصب نسخه پایتون از ریشه مخزن در یک محیط مجازی اجرا کنید.

```sh
python -m pip install .
persian-diacritization examples/input.txt --mode tts --report
persian-diacritization examples/input.txt --context shipping --dictionary examples/shipping.json
```

```python
from persian_diacritization import diacritize

print(diacritize("بارتون رو تحویل گرفتید؟", mode="tts"))
```

اسکیل برای مدل زبانی [۱۴ حالت](skills/persian-diacritization/references/profiles.md) تعریف می‌کند. ابزار پایتون فقط عبارت‌های ثبت‌شده، واژه‌های فرهنگ و قرینه‌های نزدیک را می‌سنجد. در حالت minimal فقط قرینه‌ها و فرهنگ کاربر اعمال می‌شوند. سایر حالت‌ها فعلا در پایتون از قواعد مشترک استفاده می‌کنند. این ابزار صدا تولید نمی‌کند.

- گزینه `--report` واژه‌های حل‌نشده فرهنگ چندخوانشی را در جریان خطا می‌نویسد. گزینه `-o` فقط فایل جدید می‌سازد.
- گزینه `--normalize-numbers` در فایل متنی عددهای مستقل تا ۹ رقم، اعشار و درصد را به حروف تبدیل می‌کند. این گزینه متن را تغییر می‌دهد. برای شماره‌ها و کدهای چندبخشی استفاده نکنید.
- پردازش فایل آزمایشی است. در JSON رشته‌های مقدار بدون نویسه فرار، در CSV تمام سلول‌های متنی معمولی از جمله سرستون و در DOCX فقط متن هر بخش از بدنه پردازش می‌شود. در زیرنویس از قالب متعارف SRT یا VTT استفاده کنید. در Markdown و HTML و XML و SSML محافظت از کد و برچسب‌ها مبتنی بر الگو است. خروجی فایل پیچیده و شناسه‌ها را بازبینی کنید.
- برای اجرای [دموی محلی](demo/index.html) از ریشه مخزن `python -m http.server 8000 --bind 127.0.0.1` را اجرا کنید و [صفحه دمو](http://127.0.0.1:8000/demo/) را باز کنید. دمو فقط واژه‌ها و عبارت‌های ثابت را نمایش می‌دهد.

## ارزیابی

فرهنگ نسخه ۱.۲ شامل [۳۰۱ مدخل و ۶۴۱ خوانش](skills/persian-diacritization/scripts/homographs.json) است. برای ۴۳ پایه، ۷۷۴ صورت جمع با دو شیوه نگارش پشتیبانی می‌شود. در «کشتی در دریا» خوانش «کَشْتی» و در «کشتی فرنگی» خوانش «کُشْتی» است.

برای آزمون واژه هدف، از ریشه مخزن `python homograph_eval.py` را اجرا کنید. در [مجموعه برگرفته از HomoRich](datasets/README.md) تعداد ۱۴۹٬۵۷۱ پنجره آموزشی و ۱۱٬۶۶۰ پنجره آزمون داریم. منظور از پنجره، واژه هدف با حداکثر چهار واژه در هر سمت است. فقط همان واژه برچسب دارد.

در حالت حداقلی، از ۱۱٬۶۶۰ نمونه آزمون، ۷٬۳۲۹ پاسخ درست و ۶۷۲ پاسخ نادرست بود. برای ۳٬۶۵۹ مورد خوانشی انتخاب نشد. در نتیجه پوشش ۶۸٫۶۲٪ و دقت میان پاسخ‌های انتخاب‌شده ۹۱٫۶۰٪ بود. این آزمون تلفظ صوتی، اعراب کل جمله یا همه صورت‌های جمع را نمی‌سنجد.

با `python benchmark.py` نمونه‌های [مجموعه کوچک آزمون](datasets/smoke.jsonl) را بسنجید. برای سنجش خروجی خودتان در هر سطر فیلد prediction را به یک نسخه از فایل اضافه کنید و مسیر نسخه جدید را به برنامه بدهید. DER سهم حروف با مجموعه حرکت متفاوت و WER سهم واژه‌های فارسی با خوانش متفاوت است. برای هر نمونه یک مرجع داریم. نمونه‌ها با فرهنگ هم‌پوشانی دارند و برای تخمین دقت عمومی کافی نیستند.

## نصب از مارکت‌پلیس

فقط یکی از روش‌های زیر را انتخاب کنید. دو دستور مربوط به ابزار خود را به‌ترتیب در ترمینال اجرا کنید. نام مارکت‌پلیس `nimatalebi-skills` است.

### نصب با دستور `codex plugin`

```sh
codex plugin marketplace add https://github.com/nimatalebi/persian-diacritization.git
codex plugin add persian-diacritization@nimatalebi-skills
```

### نصب با Claude Code

```sh
claude plugin marketplace add https://github.com/nimatalebi/persian-diacritization.git
claude plugin install persian-diacritization@nimatalebi-skills
```

پس از نصب، در یک گفت‌وگوی تازه بنویسید «این جمله را برای گویندگی اعراب‌گذاری کن» و در سطر بعدی «بارتون رو تحویل گرفتید؟» را وارد کنید. اگر مارکت‌پلیس را قبلا اضافه کرده‌اید، فقط دستور دوم را اجرا کنید.

## نصب دستی در پروژه

از ریشه این مخزن، پوشه [persian-diacritization](skills/persian-diacritization/) را همراه زیرپوشه‌ها در مسیر ابزار خود کپی کنید. اگر نسخه قبلی دارید، ابتدا تغییرات محلی را بررسی کنید.

| محل نصب | مسیر نهایی در پروژه مقصد |
|---|---|
| مسیر عمومی اسکیل‌ها | `.agents/skills/persian-diacritization/SKILL.md` |
| Claude Code | `.claude/skills/persian-diacritization/SKILL.md` |

نمونه نصب در PowerShell در پروژه‌ای به نام my-project کنار این مخزن

```powershell
$dest = '../my-project/.agents/skills/persian-diacritization'
if (Test-Path $dest) { throw 'Skill already installed' }
New-Item -ItemType Directory -Path $dest
Copy-Item -Path './skills/persian-diacritization/*' -Destination $dest -Recurse
```

برای Claude Code در دستور بالا به جای `.agents` از `.claude` استفاده کنید. در پروژه مقصد گفت‌وگوی تازه‌ای باز کنید و یکی از درخواست‌های زیر را امتحان کنید.

```text
$persian-diacritization این جمله را برای گویندگی اعراب‌گذاری کن
بارتون رو تحویل گرفتید؟
```

```text
/persian-diacritization فقط ابهام خوانش را برطرف کن
کودک در گل فرو رفت.
```

## چه زمانی باید پرسید؟

اگر «کرم» را به‌تنهایی بدهید، مدل باید درباره تلفظ بپرسد. اگر بنویسید «کرم خاکی»، بافت برای انتخاب «کِرْم» کافی است. در حالت معمول خروجی فقط متن است. می‌توانید اعراب حداقلی یا کامل بخواهید و تلفظ نام‌ها را از پیش مشخص کنید.

## بررسی محلی

برای استفاده از دستورهای اسکیل به پایتون نیاز ندارید. برای بررسی دو فایل UTF-8 با Python 3.9 یا جدیدتر، از ریشه مخزن اجرا کنید.

```sh
python skills/persian-diacritization/scripts/check.py input.txt output.txt
python -m unittest discover -s tests -v
```

کد خروج ۰ یعنی ساختار پذیرفته شده، ۱ یعنی تغییر نامعتبر و ۲ یعنی خطای ورودی یا خواندن فایل. محل خطا از صفر و بر اساس نویسه یونیکد محاسبه می‌شود. ابزار فایل‌ها را تغییر نمی‌دهد.

**محدودیت‌ها**  
ابزار می‌تواند تغییر حرف، حذف حرکت قبلی و ناسازگاری حرکت‌های افزوده را پیدا کند. متن بدون تغییر هم پذیرفته می‌شود. ابزار درستی تلفظ، میزان پوشش اعراب، معنای جمله یا مرز کد و نشانی را تشخیص نمی‌دهد. برای مثال هر دو صورت «گُل» و «گِل» از نظر ساختاری معتبرند. نتیجه صوتی به موتور و صدا بستگی دارد.

## ارزیابی و مشارکت

[آزمون‌های رفتاری](tests/behavior.md) را برای بررسی مدل اجرا کنید. برای گزارش خطا، متن ساختگی کوتاه، تلفظ مورد انتظار، خروجی واقعی و قرینه انتخاب خوانش را بنویسید. داده شخصی یا متن محرمانه نفرستید. تغییر قواعد را با یک نمونه مثبت و یک نمونه مشابه با خوانش متفاوت همراه کنید.

## License

[MIT](LICENSE) © 2026 nimatalebi
