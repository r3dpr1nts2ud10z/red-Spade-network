#!/usr/bin/env bash
set -e
cd ~

mkdir -p ~/incoming ~/redspade_videos/optimized ~/media

# Move any MP4s dropped into ~/incoming into ~/redspade_videos
for f in ~/incoming/*.mp4; do
  [ -e "$f" ] || continue
  mv -f "$f" ~/redspade_videos/
done

# Optimize every MP4 into ~/media (<80 MB + faststart for instant streaming)
for f in ~/redspade_videos/*.mp4; do
  [ -e "$f" ] || continue
  base=$(basename "$f")
  out="$HOME/media/$base"
  sz_mb=$(du -m "$f" | cut -f1)
  if [ "$sz_mb" -gt 75 ]; then
    echo "Optimizing & compressing ($sz_mb MB): $base"
    ffmpeg -y -i "$f" -c:v libx264 -preset fast -crf 25 -vf "scale='min(1280,iw)':-2" -c:a aac -b:a 128k -movflags +faststart "$out"
  else
    echo "Applying faststart: $base"
    ffmpeg -y -i "$f" -c:v libx264 -preset veryfast -crf 22 -vf "scale='min(1280,iw)':-2" -c:a aac -b:a 128k -movflags +faststart "$out"
  fi
done

# Build lineup.json from up to 12 MP4s in ~/media
python3 - << 'PY'
import json, subprocess
from pathlib import Path

mp4s = sorted(Path.home().joinpath("media").glob("*.mp4"))[:12]
items = []
for i, mp4 in enumerate(mp4s, 1):
    slot = f"{i:02d}"
    clean_title = mp4.stem.replace("_", " ").replace("-", " ").strip()
    dur = 180
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(mp4)],
            text=True,
        ).strip()
        dur = max(15, int(float(out)))
    except Exception:
        pass
    items.append({
        "id": f"rsn-{slot}",
        "slot": slot,
        "title": f"{slot} • {clean_title}",
        "category": "01 • Main Broadcast" if i == 1 else ("02 • Live Rotation" if i <= 4 else "03 • On-Demand Vault"),
        "format": "MP4",
        "url": f"media/{mp4.name}",
        "durationSec": dur,
        "monetization": {
            "adBreakAfter": i % 3 == 0,
            "sponsorshipSlot": f"RSN_SLOT_{slot}"
        }
    })

manifest = {
    "network": "RED SPADE NETWORK",
    "mode": "24_7_ROTATING_LINEUP",
    "vastTagUrl": "",
    "items": items
}
Path.home().joinpath("lineup.json").write_text(json.dumps(manifest, indent=2))
print(f"Built lineup.json with {len(items)} video(s).")
PY

# Verify no file in ~/media is >= 95 MB
find ~/media -type f -exec ls -lh {} +
OVERSIZED=$(find ~/media -type f -size +95M | wc -l)
if [ "$OVERSIZED" -gt 0 ]; then
  echo "WARNING: One or more files in ~/media exceed 95 MB. Re-encode with higher CRF before pushing."
  exit 1
fi

# Sync cleanly with origin/main and push current branch
git fetch origin main
git merge origin/main --no-edit || true
git add lineup.json media/
git commit -m "Update 12-video Red Spade Network lineup.json and media" || true
BRANCH=$(git rev-parse --abbrev-ref HEAD)
git push -u origin "$BRANCH"
