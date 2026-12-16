#!/usr/bin/env bash
# Installs everything needed to render a Short. Safe to run more than once.
set -e
pip install -q kokoro-onnx soundfile pycairo numpy
K="${KOKORO_DIR:-$HOME/.cache/kokoro}"; mkdir -p "$K"
for f in kokoro-v1.0.onnx voices-v1.0.bin; do
  [ -s "$K/$f" ] || curl -sSfL -o "$K/$f" "https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.0/$f"
done
command -v ffmpeg >/dev/null || (apt-get update -qq && apt-get install -y -qq ffmpeg)
echo "setup ok"
