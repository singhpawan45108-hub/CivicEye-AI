#!/usr/bin/env bash
# ─────────────────────────────────────────────────────────────────────────────
# CivicEye AI — one-command demo bootstrap
#
#   bash scripts/bootstrap_demo.sh
#
# 1. seeds the in-memory store with 46 Pune complaints
# 2. builds/refreshes the civic photo corpus (assets/samples)
# 3. embeds every seeded complaint with the live AI engine (512-d CLIP + pHash)
# 4. copies photos into server/uploads so images resolve in the UI
#
# Requires: node >= 18, python3, AI engine running on :8000 (or run step 3 later)
# ─────────────────────────────────────────────────────────────────────────────
set -euo pipefail
cd "$(dirname "$0")/.."

echo "▸ 1/4 seeding database…"
node server/src/store/seed.js >/dev/null
echo "  ✓ 46 complaints, 7 users (4 department officers), auto-assigned"

echo "▸ 2/4 building photo corpus…"
if [ -d assets/samples ]; then
  echo "  ✓ corpus present ($(find assets/samples -name '*.jpg' | wc -l) photos)"
else
  python3 ml/scripts/build_demo_corpus.py
fi

echo "▸ 3/4 embedding seeded complaints (AI engine :8000)…"
if curl -sf http://127.0.0.1:8000/v1/health >/dev/null; then
  python3 ml/scripts/build_demo_corpus.py >/dev/null
  python3 ml/scripts/attach_corpus.py
else
  echo "  ! AI engine offline — starting it in background…"
  (cd ai-engine && nohup python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --log-level warning >/tmp/civiceye-ai.log 2>&1 &)
  for i in $(seq 1 30); do curl -sf http://127.0.0.1:8000/v1/health >/dev/null && break; sleep 1; done
  python3 ml/scripts/build_demo_corpus.py >/dev/null
  python3 ml/scripts/attach_corpus.py
fi

echo "▸ 4/4 copying photos into server/uploads…"
mkdir -p server/uploads
find assets/samples -name '*.jpg' -exec cp {} server/uploads/ \;
echo "  ✓ $(ls server/uploads | wc -l) images ready"

echo ""
echo "✅ Demo data ready.  Start the stack with:  npm run dev"
echo "   Citizen  citizen@civiceye.in / citizen123"
echo "   Officer  road@civiceye.in    / officer123"
echo "   Admin    admin@civiceye.in   / admin123"
