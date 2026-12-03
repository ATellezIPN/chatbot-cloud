#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
sudo apt-get update
sudo apt-get install -y python3 python3-venv nginx
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
if [[ ! -f .env ]]; then
  (umask 077; cp .env.example .env)
fi
chmod 600 .env
printf '\nDependencias instaladas. Configura .env y sigue README.md para Gunicorn y Nginx.\n'
