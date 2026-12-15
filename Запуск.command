#!/bin/zsh
set -e
cd "$(dirname "$0")"
V="$HOME/.venvs/sppr5"
if [[ ! -x "$V/bin/python" ]]; then python3.11 -m venv "$V"; fi
source "$V/bin/activate"
if ! cmp -s requirements.txt "$V/lab5.lock"; then
    python -m pip install --timeout 120 -r requirements.txt
    cp requirements.txt "$V/lab5.lock"
fi
python assets.py
exec python launch.py
