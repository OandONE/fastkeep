SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
KEEPALIVE_PID_FILE="$SCRIPT_DIR/.fastkeep.pid"
KEEPALIVE_SCRIPT="$SCRIPT_DIR/fastkeep.py"

if [ -f "$KEEPALIVE_PID_FILE" ]; then
    OLD_PID=$(cat "$KEEPALIVE_PID_FILE")
    if kill -0 "$OLD_PID" 2>/dev/null; then
        exit 0
    fi
fi

nohup python3 "$KEEPALIVE_SCRIPT" > /dev/null 2>&1 &
echo $! > "$KEEPALIVE_PID_FILE"
