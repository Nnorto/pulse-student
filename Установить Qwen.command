#!/bin/zsh
set -e
cd "$(dirname "$0")"
python3.11 model_setup.py
exec ./Запуск.command
