#!/usr/bin/env bash
# Re-download the CLIP ONNX models and tokenizer that are excluded from the
# workspace snapshot (580 MB — too large to keep).
#
#   bash scripts/fetch_models.sh
#
set -euo pipefail
cd "$(dirname "$0")/.."
DEST="ai-engine/models"
mkdir -p "$DEST"

BASE_CLIP="https://huggingface.co/Xenova/clip-vit-base-patch32/resolve/main"
BASE_TOK="https://huggingface.co/openai/clip-vit-base-patch32/resolve/main"

need() { [ -s "$DEST/$1" ] || return 0; return 1; }

if [ -s "$DEST/vision_model.onnx" ] && [ -s "$DEST/text_model.onnx" ]; then
  echo "✓ models already present"
else
  echo "→ vision_model.onnx (352 MB)"
  curl -L --retry 3 -o "$DEST/vision_model.onnx" "$BASE_CLIP/onnx/vision_model.onnx"
  echo "→ text_model.onnx (254 MB)"
  curl -L --retry 3 -o "$DEST/text_model.onnx" "$BASE_CLIP/onnx/text_model.onnx"
fi

for f in vocab.json merges.txt; do
  if [ ! -s "$DEST/$f" ]; then
    echo "→ $f"
    curl -L --retry 3 -o "$DEST/$f" "$BASE_TOK/$f"
  fi
done

echo "✓ model artefacts ready in $DEST"
du -sh "$DEST"
