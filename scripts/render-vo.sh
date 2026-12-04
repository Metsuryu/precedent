#!/usr/bin/env bash
# Render docs/video/vo/scene-N.wav from scene-N.txt and print durations.
# Default engine: edge-tts (free Microsoft neural voices, no account) voice en-US-AndrewNeural.
# Fallback: ENGINE=piper (fully offline; en_US-ljspeech-high, public domain).
# Setup once: python3 -m venv /workspace/tts/venv && /workspace/tts/venv/bin/pip install edge-tts piper-tts
#   piper model: https://huggingface.co/rhasspy/piper-voices/resolve/main/en/en_US/ljspeech/high/en_US-ljspeech-high.onnx{,.json} -> /workspace/tts/voices (public-domain voice; ryan is CC BY-NC-SA, avoid)
# SCENES="docs/video/vo/scene-5.txt" renders only those. Env: ENGINE=edge|piper  VOICE=en-US-AndrewNeural  RATE=+0%   (edge-tts retries 3x, falls back to piper if the service is down)
set -euo pipefail
cd "$(dirname "$0")/.."
TTS=${TTS_DIR:-/workspace/tts}
ENGINE=${ENGINE:-edge}
VOICE=${VOICE:-en-US-AndrewNeural}
RATE=${RATE:-+0%}
MODEL=${PIPER_MODEL:-$TTS/voices/en_US-ljspeech-high.onnx}
trim='silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse,silenceremove=start_periods=1:start_threshold=-50dB:start_silence=0.05,areverse'
total=0
for f in ${SCENES:-docs/video/vo/scene-*.txt}; do
  n=$(basename "$f" .txt); out=docs/video/vo/$n.wav; eng=$ENGINE; ok=0
  if [ "$eng" = edge ]; then
    for try in 1 2 3; do
      if "$TTS/venv/bin/edge-tts" --voice "$VOICE" --rate="$RATE" --file "$f" --write-media "/tmp/$n.mp3" >/dev/null 2>&1 && [ -s "/tmp/$n.mp3" ]; then
        ffmpeg -v error -y -i "/tmp/$n.mp3" -af "$trim" -ar 24000 -ac 1 "$out"; ok=1; break
      fi; sleep 2
    done
    [ $ok = 1 ] || { echo "edge-tts failed for $n, using piper" >&2; eng=piper; }
  fi
  if [ "$eng" = piper ]; then
    "$TTS/venv/bin/python" -m piper -m "$MODEL" -f "$out" < "$f" >/dev/null 2>&1
  fi
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$out")
  printf '%s %.2fs (%s)\n' "$n" "$d" "$eng"
  total=$(python3 -c "print($total+$d)")
done
printf 'TOTAL %.2fs\n' "$total"
