#!/bin/zsh
set -euo pipefail
cd "$(dirname "$0")"
export PATH="$HOME/.local/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
PG_BIN="${EDUSPHERE_PG_BIN:-/opt/homebrew/opt/postgresql@18/bin}"
PORT="${EDUSPHERE_PORT:-3105}"
if [[ ! -f .env.local ]]; then
  print -u2 'Missing .env.local. Configure DATABASE_URL and the model API credentials.'
  exit 1
fi
if [[ -d data/postgres ]] && ! "$PG_BIN/pg_ctl" -D data/postgres status >/dev/null 2>&1; then
  "$PG_BIN/pg_ctl" -D data/postgres -l data/postgres.log -o '-h 127.0.0.1 -p 55432' start
fi
if ! curl -fsS --max-time 2 http://127.0.0.1:31416/health >/dev/null 2>&1; then
  if command -v whisper >/dev/null && command -v ffmpeg >/dev/null; then
    mkdir -p data
    nohup python3 scripts/edusphere-whisper.py >data/whisper.log 2>&1 &
  else
    print -u2 'Local dictation requires Whisper and FFmpeg. Install with brew install openai-whisper ffmpeg.'
  fi
fi
if curl -fsS --max-time 4 "http://127.0.0.1:$PORT/api/health" >/dev/null 2>&1; then
  open "http://127.0.0.1:$PORT"
  exit 0
fi
if [[ -f .next/BUILD_ID ]]; then
  print "Starting EduSphere AI at http://127.0.0.1:$PORT"
  open "http://127.0.0.1:$PORT"
  exec node_modules/.bin/next start --hostname 127.0.0.1 --port "$PORT"
fi
print "Starting EduSphere AI development server at http://127.0.0.1:$PORT"
open "http://127.0.0.1:$PORT"
exec node_modules/.bin/next dev --hostname 127.0.0.1 --port "$PORT"
