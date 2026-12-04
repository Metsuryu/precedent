#!/usr/bin/env bash
# Record the box X display to an MP4 (background ffmpeg x11grab, PID file).
#   scripts/record-screen.sh start docs/video/clips/scene-3.mp4   # returns immediately
#   scripts/record-screen.sh stop                                  # finalises the MP4 (graceful, waits)
#   scripts/record-screen.sh status
# Env: REC_DISPLAY (default: auto = Chrome's display, currently :2; fallback :1),
#      RECORD_SIZE=WxH (default: display minus 40 px taskbar, i.e. 1920x1160; e.g. 1920x1080 grabs the top-left 1920x1080),
#      RECORD_OFFSET=x,y (default 0,0), FPS (default 30), PIDFILE (default /tmp/record-screen.pid)
set -euo pipefail
# Default display = the one the box Chrome runs on (computer-use browser; it reports 1280x800 screenshots,
# which are a 2/3 downscale of the real 1920x1200 X screen, same 16:10 frame). Override with REC_DISPLAY.
if [ -z "${REC_DISPLAY:-}" ]; then
  cp=$(pgrep -o -f '/opt/google/chrome/chrome' || true)
  REC_DISPLAY=$( [ -n "$cp" ] && tr '\0' '\n' < /proc/$cp/environ 2>/dev/null | sed -n 's/^DISPLAY=//p' | head -1 )
  [ -n "$REC_DISPLAY" ] || REC_DISPLAY=$(ls /tmp/chrome:*.log 2>/dev/null | sed -n 's#.*/chrome\(:[0-9]*\)\.log#\1#p' | head -1)
  REC_DISPLAY=${REC_DISPLAY:-:1}
fi
export DISPLAY=$REC_DISPLAY
PIDFILE=${PIDFILE:-/tmp/record-screen.pid}
FPS=${FPS:-30}
cmd=${1:-}
case "$cmd" in
  start)
    out=${2:?usage: record-screen.sh start OUT.mp4}
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then
      echo "already recording (pid $(cat "$PIDFILE")); run stop first" >&2; exit 1
    fi
    mkdir -p "$(dirname "$out")"
    full=$(xdpyinfo -display "$DISPLAY" | awk '/dimensions:/{print $2}')
    # default: whole width, minus the 40 px desktop taskbar at the bottom
    size=${RECORD_SIZE:-${full%x*}x$(( ${full#*x} - 40 ))}
    off=${RECORD_OFFSET:-0,0}
    log=${out%.mp4}.ffmpeg.log
    # yuv420p + faststart: plays everywhere. Even dimensions required by libx264.
    nohup ffmpeg -hide_banner -y -f x11grab -framerate "$FPS" -video_size "$size" \
      -i "$DISPLAY+$off" -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p \
      -movflags +faststart "$out" >"$log" 2>&1 </dev/null &
    echo $! >"$PIDFILE"
    echo "$out" >"$PIDFILE.out"
    sleep 1
    kill -0 "$(cat "$PIDFILE")" 2>/dev/null || { echo "ffmpeg failed to start, see $log" >&2; exit 1; }
    echo "recording $DISPLAY ($size) -> $out (pid $(cat "$PIDFILE"))"
    ;;
  stop)
    [ -f "$PIDFILE" ] || { echo "not recording"; exit 0; }
    pid=$(cat "$PIDFILE")
    if kill -0 "$pid" 2>/dev/null; then
      kill -INT "$pid"
      for _ in $(seq 1 50); do kill -0 "$pid" 2>/dev/null || break; sleep 0.2; done
      kill -0 "$pid" 2>/dev/null && kill -KILL "$pid" || true
    fi
    out=$(cat "$PIDFILE.out" 2>/dev/null || true)
    rm -f "$PIDFILE" "$PIDFILE.out"
    if [ -n "$out" ] && [ -s "$out" ]; then
      printf 'saved %s (%.1fs)\n' "$out" "$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")"
    else
      echo "no output file produced" >&2; exit 1
    fi
    ;;
  status)
    if [ -f "$PIDFILE" ] && kill -0 "$(cat "$PIDFILE")" 2>/dev/null; then echo "recording -> $(cat "$PIDFILE.out")"; else echo "idle"; fi
    ;;
  *) echo "usage: $0 start OUT.mp4 | stop | status" >&2; exit 2 ;;
esac
