#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
VENV_DIR="$ROOT_DIR/.venv_sys"

if [[ ! -d "$VENV_DIR" ]]; then
  /usr/bin/python3 -m venv "$VENV_DIR"
fi

# shellcheck source=/dev/null
source "$VENV_DIR/bin/activate"

python - <<'PY'
import importlib.util
import subprocess
import sys

required = ["requests", "dotenv", "Crypto"]
missing = [m for m in required if importlib.util.find_spec(m) is None]
if missing:
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "python-dotenv", "pycryptodome"])
PY

cmd="${1:-latest}"
shift || true

case "$cmd" in
  latest)
    python "$ROOT_DIR/latest.py" "$@"
    ;;
  send)
    python "$ROOT_DIR/send.py" "$@"
    ;;
  pingpong)
    python "$ROOT_DIR/pingpong.py" "$@"
    ;;
  *)
    echo "Usage: $0 {latest|send|pingpong} [args...]" >&2
    exit 1
    ;;
esac
