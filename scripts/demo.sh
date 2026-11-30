#!/usr/bin/env bash
set -euo pipefail

# One-command DRISHTIQ presentation demo.
# Usage: ./scripts/demo.sh [path-to-video]
# Default clip: data/raw/short_film_36s.mp4

cd "$(dirname "$0")/.."
CLIP="${1:-data/raw/short_film_36s.mp4}"

echo "DRISHTIQ demo clip: $CLIP"
echo "Step 1/2: analyze ROI + build conventional and DRISHTIQ chunks..."
uv run --no-sync python - "$CLIP" <<'PY'
from pathlib import Path
import sys
from drishtiq.demo.helpers import ensure_encoded_assets

clip = Path(sys.argv[1]).resolve()
ensure_encoded_assets(clip, preset="veryfast", workers=4)
print(f"Ready: {clip.name}")
PY

echo "Step 2/2: launching Streamlit..."
echo "In the app, choose the same clip, then press D (drop to 300 kbps) and R (recover 3 Mbps)."
exec uv run --no-sync streamlit run src/drishtiq/demo/app.py --server.headless true
