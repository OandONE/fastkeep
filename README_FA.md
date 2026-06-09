<p align="center">
  <h1 align="center">🛡️ FastKeep</h1>
  <p align="center"><strong>نگهبان خودترمیم‌شونده برای ASGI روی cPanel و هاست اشتراکی</strong></p>
</p>

<p align="center">
  <a href="https://github.com/OandONE/FastKeep/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue" alt="Python 3.8-3.14"></a>
</p>

---

## 🤔 مشکل

یه اپ FastAPI نوشتی. روی لپ‌تاپ عالیه.

آپلودش می‌کنی روی **cPanel** — و هیچی کار نمی‌کنه:

- ❌ `uvicorn` بعد از چند دقیقه kill می‌شه
- ❌ `nohup` رو هاست می‌کشه
- ❌ SSH نداری که دستی restart کنی
- ❌ ASGI پشتیبانی نمی‌شه (فقط WSGI)

API می‌خوابه. کاربرا ناراضی. تو هم دست‌بسته.

---

## ✅ راه‌حل

**FastKeep** یه **نگهبان دو لایهٔ خودترمیم‌شونده** برای ASGI روی هاست اشتراکی.

```
Cron (هر ۱ دقیقه)
    └─ runner.sh
           ├─ fastkeep.py زنده‌ست؟ → هیچی
           └─ نیست؟ → nohup fastkeep.py &
                         │
                         ▼
                 fastkeep.py (هر ۱ ثانیه)
                         ├─ uvicorn زنده‌ست؟ → هیچی
                         └─ نیست؟ → nohup uvicorn &
```

**حداکثر downtime: ۱ دقیقه + ۱ ثانیه.**

---

## ✨ ویژگی‌ها

- 🔄 **خودترمیم‌شونده** — restart خودکار uvicorn
- 👁️ **نظارت دو لایه** — cron مراقب fastkeep، fastkeep مراقب uvicorn
- 📝 **لاگ‌گیری** — رویدادها توی `fastkeep.log`
- ⚙️ **تنظیم‌پذیر** — پورت، هاست، فاصلهٔ چک، ماژول اپ
- 🪶 **بدون وابستگی** — پایتون خالص
- 📦 **آماده برای cPanel** — جایی که ASGI جواب نمی‌ده
- 🧹 **پاکسازی لاگ** — خودکار

---

## 📁 ساختار پروژه

```
FastKeep/
├── README.md
├── README_FA.md
│
└── fastkeep/
    ├── fastkeep.py           # 🔧 موتور نگهبان (هر ۱ ثانیه چک)
    ├── runner.sh             # 🏃 نقطهٔ ورود cron
    ├── crontab               # 📅 نمونه کرون‌جاب
    ├── config.json           # ⚙️ تنظیمات
    └── app_example.py        # 📦 نمونه اپ FastAPI
```

---

## 🐍 توضیح فایل‌ها

### `fastkeep/fastkeep.py` — موتور اصلی

نگهبان اصلی. توی یه حلقهٔ بی‌نهایت:

1. `config.json` رو می‌خونه
2. چک می‌کنه uvicorn زنده‌ست (با PID ذخیره‌شده)
3. اگه uvicorn مرد → با `nohup` راهش می‌ندازه
4. همه رویدادها رو توی `fastkeep/fastkeep.log` ثبت می‌کنه
5. لاگ‌های قدیمی رو پاک می‌کنه

> هر N ثانیه چک می‌کنه (قابل تنظیم با `check_interval`).

---

### `fastkeep/runner.sh` — اسکریپت cron

هر ۱ دقیقه توسط cron اجرا می‌شه:

1. چک می‌کنه `fastkeep.py` زنده‌ست (با PID)
2. اگه مرد → با `nohup` راهش می‌ندازه
3. اگه زنده‌ست → هیچی

---

### `fastkeep/crontab` — نمونه کرون‌جاب

```bash
* * * * * /home/youruser/FastKeep/fastkeep/runner.sh
```

این خط رو توی **Cron Jobs** سی‌پنل وارد کن.

---

### `fastkeep/config.json` — تنظیمات

```json
{
    "app_module": "app_example:app",
    "host": "0.0.0.0",
    "port": 443,
    "check_interval": 1,
    "uvicorn_path": "uvicorn",
    "log_retention": 7
}
```

| کلید | توضیح | پیش‌فرض |
|---|---|---|
| `app_module` | مسیر اپ (`ماژول:متغیر`) | `"app_example:app"` |
| `host` | آدرس bind | `"0.0.0.0"` |
| `port` | پورت | `443` |
| `check_interval` | فاصلهٔ چک (ثانیه) | `1` |
| `uvicorn_path` | مسیر uvicorn | `"uvicorn"` |
| `log_retention` | چند روز لاگ نگه داره | `7` |

---

### `fastkeep/app_example.py` — نمونه اپ

```python
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
async def root():
    return {"status": "ok", "powered_by": "FastKeep"}

@app.get("/ping")
async def ping():
    return {"pong": True}
```

---

## 📦 نصب

### ۱. آپلود

پوشهٔ `FastKeep/` رو روی هاست آپلود کن:

```
/home/youruser/FastKeep/
```

### ۲. نصب وابستگی‌ها

```bash
pip install uvicorn fastapi
```

### ۳. اپ خودت رو بذار

فایل FastAPI خودت رو توی `fastkeep/` بذار و `config.json` رو آپدیت کن:

```json
{
    "app_module": "my_app:app"
}
```

### ۴. تنظیم cron

محتویات `fastkeep/crontab` رو توی **Cron Jobs** سی‌پنل وارد کن:

```bash
* * * * * /home/youruser/FastKeep/fastkeep/runner.sh
```

### ۵. تموم!

FastKeep خودکار روی تیک بعدی cron شروع می‌شه.

یا دستی:

```bash
cd /home/youruser/FastKeep/fastkeep
python fastkeep.py &
```

### ۶. تست

```bash
curl http://your-server:443/ping
# → {"pong":true}
```

---

## 🔄 زمان بازیابی

| سناریو | downtime |
|---|---|
| فقط uvicorn بمیره | ~۱ ثانیه |
| uvicorn + fastkeep بمیرن | ~۱ دقیقه |
| همه چی بمیره | ~۱ دقیقه |

---

## ❓ سوالات رایج

**چرا systemd یا supervisord نه؟**
اکثر هاست های اشتراکی systemd ندارن. فقط cron داری.

**اگه هاست همهٔ پروسه‌ها رو بکشه چی؟**
cron دوباره `fastkeep.py` رو راه می‌ندازه، fastkeep هم uvicorn رو. حداکثر ۱ دقیقه.

**WebSocket پشتیبانی می‌کنه؟**
بله. uvicorn خودش WebSocket رو ساپورت می‌کنه.

**برای Flask هم کار می‌کنه؟**
بله. فقط uvicorn رو با gunicorn عوض کن.

---

## 📄 مجوز

MIT © [سید محمد حسین موسوی رجا (OandONE)](https://github.com/OandONE)

---

## 🤝 مشارکت

Pull Request خوشحالمون می‌کنه.  
باگ پیدا کردی؟ Issue باز کن.  
ایده‌ای داری؟ Fork کن و بساز.
