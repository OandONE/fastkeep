"""FastKeep - Keep ASGI apps alive on cPanel/shared hosts"""

import json
import os
import subprocess
import time
from datetime import datetime
from pathlib import Path

BASE_DIR = Path(__file__).parent
CONFIG_FILE = BASE_DIR / "config.json"
PID_FILE = BASE_DIR / ".fastkeep_uvicorn.pid"
LOG_FILE = BASE_DIR / "fastkeep.log"

DEFAULT_CONFIG = {
    "app_module": "app:app",        # مسیر FastAPI app
    "host": "0.0.0.0",
    "port": 443,
    "check_interval": 1,            # فاصله بین چک‌ها (ثانیه)
    "uvicorn_path": "uvicorn",      # مسیر uvicorn
    "log_retention": 7,             # چند روز لاگ نگه داره
}


def log(msg: str):
    """ثبت لاگ با timestamp"""
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{now}] {msg}"
    print(line)
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    except:
        pass


def load_config() -> dict:
    if CONFIG_FILE.exists():
        with open(CONFIG_FILE, encoding="utf-8") as f:
            return json.load(f)
    return DEFAULT_CONFIG


def is_uvicorn_running(pid: int) -> bool:
    """چک کن uvicorn با این PID زنده‌ست یا نه"""
    try:
        os.kill(pid, 0)
        return True
    except (OSError, ProcessLookupError):
        return False


def get_stored_pid() -> int | None:
    """PID ذخیره‌شده رو بخون"""
    if PID_FILE.exists():
        try:
            return int(PID_FILE.read_text().strip())
        except:
            pass
    return None


def start_uvicorn(config: dict):
    """اجرای uvicorn در بک‌گراند"""
    app_module = config["app_module"]
    host = config["host"]
    port = config["port"]
    uvicorn_path = config.get("uvicorn_path", "uvicorn")
    
    log(f"🚀 Starting uvicorn: {app_module} on {host}:{port}")
    
    try:
        proc = subprocess.Popen(
            [uvicorn_path, app_module, "--host", host, "--port", str(port)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
        
        PID_FILE.write_text(str(proc.pid))
        log(f"✅ Uvicorn started with PID: {proc.pid}")
        return proc.pid
    
    except FileNotFoundError:
        log("❌ uvicorn not found. Install it: pip install uvicorn")
        return None
    except Exception as e:
        log(f"❌ Failed to start uvicorn: {e}")
        return None


def cleanup_logs(config: dict):
    """پاک کردن لاگ‌های قدیمی"""
    retention = config.get("log_retention", 7)
    if not LOG_FILE.exists():
        return
    
    cutoff = time.time() - (retention * 86400)
    if LOG_FILE.stat().st_mtime < cutoff:
        LOG_FILE.unlink()


def main():
    config = load_config()
    check_interval = config.get("check_interval", 1)
    
    log("🟢 FastKeep started")
    
    pid = get_stored_pid()
    if not pid or not is_uvicorn_running(pid):
        log("⚠️ Uvicorn not running. Starting...")
        start_uvicorn(config)
    else:
        log(f"✅ Uvicorn already running (PID: {pid})")
    
    while True:
        try:
            pid = get_stored_pid()
            
            if not pid or not is_uvicorn_running(pid):
                log("🔴 Uvicorn is DOWN! Restarting...")
                start_uvicorn(config)
            
            if int(time.time()) % 100 == 0:
                cleanup_logs(config)
            
            time.sleep(check_interval)
        
        except KeyboardInterrupt:
            log("👋 FastKeep stopped")
            break
        except Exception as e:
            log(f"⚠️ Error in keepalive loop: {e}")
            time.sleep(check_interval)


if __name__ == "__main__":
    main()
