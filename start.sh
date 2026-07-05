#!/bin/bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

if [ -f ".venv/bin/activate" ]; then
  # shellcheck disable=SC1091
  source ".venv/bin/activate"
fi

if ! pgrep -f "ollama serve" >/dev/null 2>&1; then
  echo "Starting Ollama service..."
  nohup ollama serve > .ollama.log 2>&1 &

  for _ in $(seq 1 20); do
    if curl -s http://127.0.0.1:11434/ >/dev/null 2>&1; then
      echo "Ollama is ready."
      break
    fi
    sleep 1
  done
else
  echo "Ollama is already running."
fi

echo "Starting bot..."
exec python main.py
