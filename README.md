<p align="center">
  <h1 align="center">🛡️ FastKeep</h1>
  <p align="center"><strong>Self-Healing ASGI Process Manager for cPanel & Shared Hosts</strong></p>
</p>

<p align="center">
  <a href="https://github.com/OandONE/FastKeep/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-yellow" alt="License: MIT"></a>
  <a href="https://www.python.org/"><img src="https://img.shields.io/badge/Python-3.8%20%7C%203.9%20%7C%203.10%20%7C%203.11%20%7C%203.12%20%7C%203.13%20%7C%203.14-blue" alt="Python 3.8-3.14"></a>
</p>

---

## 🤔 The Problem

You built a FastAPI app. Works perfectly on your laptop.

Then you deploy to **cPanel shared hosting** — and nothing works:

- ❌ `uvicorn` gets killed after minutes
- ❌ `nohup` processes are terminated
- ❌ No SSH to restart manually
- ❌ ASGI not supported (only WSGI)

Your API goes down. Clients complain. You're locked out.

---

## ✅ The Solution

**FastKeep** is a **two-layer self-healing watchdog** for ASGI apps on shared hosting.

```
Cron (every 1 minute)
    └─ runner.sh
           ├─ fastkeep.py alive? → do nothing
           └─ dead? → nohup fastkeep.py &
                         │
                         ▼
                 fastkeep.py (every 1 second)
                         ├─ uvicorn alive? → do nothing
                         └─ dead? → nohup uvicorn &
```

**Maximum downtime: 1 minute + 1 second.**

---

## ✨ Features

- 🔄 **Self-healing** — auto-restarts crashed uvicorn
- 👁️ **Double watchdog** — cron guards fastkeep, fastkeep guards uvicorn
- 📝 **Logging** — events saved to `fastkeep.log`
- ⚙️ **Configurable** — port, host, check interval, app module
- 🪶 **Zero dependencies** — pure Python stdlib
- 📦 **cPanel ready** — works where ASGI fails
- 🧹 **Log rotation** — auto-cleans old logs

---

## 📁 Project Structure

```
FastKeep/
├── README.md
├── README_FA.md
│
└── fastkeep/
    ├── fastkeep.py           # 🔧 KeepAlive engine (checks every second)
    ├── runner.sh             # 🏃 Cron entry point
    ├── crontab               # 📅 Sample cron job
    ├── config.json           # ⚙️ Configuration
    └── app_example.py        # 📦 Sample FastAPI app
```

---

## 🐍 How Each File Works

### `fastkeep/fastkeep.py` — Core Engine

The main watchdog. Runs in an infinite loop:

1. Reads `config.json`
2. Checks if uvicorn is alive (by PID stored in `.fastkeep_uvicorn.pid`)
3. If uvicorn is dead → starts it with `nohup`
4. Logs all events to `fastkeep/fastkeep.log`
5. Cleans old logs periodically

> **Runs every N seconds** (configurable via `check_interval`).

---

### `fastkeep/runner.sh` — Cron Entry Point

Called by cron every minute:

1. Checks if `fastkeep.py` is running (via `.fastkeep.pid`)
2. If dead → starts `fastkeep.py` with `nohup`
3. If alive → does nothing

> This ensures fastkeep itself is always running.

---

### `fastkeep/crontab` — Sample Cron Job

```bash
* * * * * /home/youruser/FastKeep/fastkeep/runner.sh
```

Copy this to your cPanel **Cron Jobs** section.

---

### `fastkeep/config.json` — Configuration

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

| Key | Description | Default |
|---|---|---|
| `app_module` | Your ASGI app (`module:variable`) | `"app_example:app"` |
| `host` | Bind address | `"0.0.0.0"` |
| `port` | Port to listen on | `443` |
| `check_interval` | Seconds between uvicorn health checks | `1` |
| `uvicorn_path` | Path to uvicorn binary | `"uvicorn"` |
| `log_retention` | Days to keep log files | `7` |

---

### `fastkeep/app_example.py` — Sample App

A minimal FastAPI app for testing:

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

## 📦 Installation

### 1. Upload

Upload the `FastKeep/` folder to your shared host:

```
/home/youruser/FastKeep/
```

### 2. Install dependencies

```bash
pip install uvicorn fastapi
```

### 3. Add your app

Drop your FastAPI app file inside `fastkeep/`, then update `config.json`:

```json
{
    "app_module": "my_app:app"
}
```

### 4. Set up cron job

Copy the content of `fastkeep/crontab` to cPanel **Cron Jobs**:

```bash
* * * * * /home/youruser/FastKeep/fastkeep/runner.sh
```

### 5. Done!

FastKeep starts automatically on the next cron tick (max 1 minute).

Or start manually:

```bash
cd /home/youruser/FastKeep/fastkeep
python fastkeep.py &
```

### 6. Test

```bash
curl http://your-server:443/ping
# → {"pong":true}
```

---

## 🔄 Recovery Time

| Scenario | Downtime |
|---|---|
| Only uvicorn dies | ~1 second |
| uvicorn + fastkeep die | ~1 minute |
| Everything dies | ~1 minute |

---

## ❓ FAQ

**Q: Why not use systemd or supervisord?**
A: Shared hosting doesn't give you systemd. You only have cron.

**Q: What if the host kills all processes?**
A: Cron restarts `fastkeep.py`, which restarts uvicorn. Max downtime: 1 minute.

**Q: Does this support WebSocket?**
A: Yes! Uvicorn handles WebSocket natively.

**Q: Can I use this for Flask/WSGI?**
A: Yes. Replace uvicorn with gunicorn in config.

---

## 📄 License

MIT © [Seyyed Mohamad Hosein Moosavi Raja (OandONE)](https://github.com/OandONE)

---

## 🤝 Contributing

Pull requests are welcome.  
Found a bug? Open an issue.  
Got an idea? Fork it.
