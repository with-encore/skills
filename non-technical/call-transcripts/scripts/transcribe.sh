#!/bin/bash
# Transcribes an audio file to text using openai-whisper (pip install, CPU-only,
# no compilation required). The whisper model weights download automatically
# to ~/.cache/whisper on first use of a given model size.
#
# Usage: transcribe.sh <audio_file> [model_name]
#   model_name defaults to "base.en" — a good speed/accuracy tradeoff for
#   single-speaker voice memos. Use "small.en" for noisier multi-speaker calls.
#
# Prints the transcript text to stdout. Everything else goes to stderr.

set -euo pipefail

AUDIO_FILE="${1:?Usage: transcribe.sh <audio_file> [model_name]}"
MODEL_NAME="${2:-base.en}"

# openai-whisper and imageio-ffmpeg are installed via:
#   pip3 install --user openai-whisper imageio-ffmpeg
# Make sure the pip --user bin dir (where the `whisper` command lands) is on PATH.
USER_BIN="$(python3 -m site --user-base)/bin"
export PATH="$USER_BIN:$PATH"

if ! command -v whisper >/dev/null 2>&1; then
  echo "whisper not found. Install it with: pip3 install --user openai-whisper imageio-ffmpeg" >&2
  exit 1
fi

# openai-whisper shells out to a literal `ffmpeg` on PATH to decode audio.
# imageio-ffmpeg bundles a prebuilt ffmpeg binary but doesn't put it on PATH
# under that name, so symlink it in once.
if ! command -v ffmpeg >/dev/null 2>&1; then
  FFMPEG_BIN=$(python3 -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())" 2>/dev/null) || {
    echo "No ffmpeg found and imageio_ffmpeg isn't installed. Install it with: pip3 install --user imageio-ffmpeg" >&2
    exit 1
  }
  mkdir -p "$USER_BIN"
  ln -sf "$FFMPEG_BIN" "$USER_BIN/ffmpeg"
fi

WORKDIR=$(mktemp -d -t call-transcript)
trap 'rm -rf "$WORKDIR"' EXIT

# --condition_on_previous_text False avoids a known whisper failure mode where a single
# garbled/silent segment causes it to hallucinate a phrase, then feed that hallucination
# back into its own context for every subsequent segment — a self-reinforcing loop that
# can otherwise burn enormous compute repeating the same line hundreds of times.
whisper "$AUDIO_FILE" --model "$MODEL_NAME" --output_format txt --output_dir "$WORKDIR" \
  --fp16 False --condition_on_previous_text False >&2

OUT_BASENAME="$(basename "${AUDIO_FILE%.*}")"
cat "$WORKDIR/$OUT_BASENAME.txt"
