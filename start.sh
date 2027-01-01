#!/usr/bin/env sh
# ==============================================================================
# [AI_ARCHITECTURE_NOTE] Universal POSIX Launcher (Linux, macOS, Android/Termux)
# Delegates to `start.py` (standard Python `configparser` for `start.ini`):
# - Existing HTML UI (`Container-Hub.html` or assigned UI): starts background
#   HTTP bridge (<1s bind, 0 log locks) and opens browser on GUI sessions.
# - No HTML UI on disk (or `--chat` / `launch_mode = terminal` / headless):
#   runs Interactive Terminal Chat directly!
# ==============================================================================
set -e
SCRIPT_DIR=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)

PY_BIN=""
for cand in \
    "$HOME/miniconda3/envs/MaiOmni/bin/python3" \
    "$HOME/miniforge3/envs/MaiOmni/bin/python3" \
    "$HOME/anaconda3/envs/MaiOmni/bin/python3" \
    "/opt/homebrew/Caskroom/miniconda/base/envs/MaiOmni/bin/python3" \
    "/opt/conda/envs/MaiOmni/bin/python3" \
    "${PREFIX:-/nonexistent}/bin/python3"
do
    if [ -x "$cand" ]; then
        PY_BIN="$cand"
        break
    fi
done
[ -z "$PY_BIN" ] && PY_BIN=$(command -v python3 || command -v python)

cd "${TMPDIR:-/tmp}"
exec "$PY_BIN" "$SCRIPT_DIR/start.py" "$@"
