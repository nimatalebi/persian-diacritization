# Persian Diacritization | اعراب‌گذاری فارسی

A Persian vocalization skill for AI coding assistants. It guides a language model through contextual readings, ezafe and spoken Persian. The optional Python checker verifies text preservation offline.

برای گویندگی، تمرین خواندن و آماده‌سازی متن فارسی برای تبدیل به گفتار. مدل با توجه به جمله حرکت‌ها را انتخاب می‌کند. ابزار پایتون فقط تغییرات نویسه‌ها را می‌سنجد.

| ورودی | خروجی نمونه |
|---|---|
| بارتون رو تحویل گرفتید؟ | بارِتُون رُو تَحْویل گِرِفْتید؟ |
| در خانه را ببند | دَرِ خانِه را بِبَنْد |
| در خانه بمان | دَر خانِه بِمان |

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
