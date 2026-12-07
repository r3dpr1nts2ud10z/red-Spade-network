#!/usr/bin/env bash
set -euo pipefail

if [ "$#" -lt 3 ]; then
  echo "Usage: $0 <input_video> <job_id> <title> [channel_id]"
  echo "Example: $0 ~/videos/clip.mp4 rsn_clip_01 \"Late Night Clip\" red-spade-main"
  exit 1
fi

INPUT_VIDEO="$1"
if [ ! -f "$INPUT_VIDEO" ]; then
  echo "Error: input video not found: $INPUT_VIDEO" >&2
  exit 1
fi
JOB_ID="$2"
TITLE="$3"
CHANNEL_ID="${4:-red-spade-main}"

SRC_OUT="$HOME/s2ud10z_render_engine/out"
DOC_OUT="$HOME/docs/s2ud10z_render_engine/out"
JOB_SRC_DIR="$SRC_OUT/$JOB_ID"
JOB_DOC_DIR="$DOC_OUT/$JOB_ID"
SITE_BASE="https://r3dpr1nts2ud10z.github.io/red-Spade-network/s2ud10z_render_engine/out"

mkdir -p "$JOB_SRC_DIR" "$JOB_DOC_DIR"

# Optional I2V / V2V generative pre-pass (set RSN_MODE=i2v or RSN_MODE=v2v)
if [ "${RSN_MODE:-direct}" = "i2v" ] || [ "${RSN_MODE:-direct}" = "v2v" ]; then
  AI_GEN_VIDEO="$JOB_SRC_DIR/ai_generated.mp4"
  python3 "$HOME/s2ud10z_render_engine/ai_motion_hook.py" "$INPUT_VIDEO" "$AI_GEN_VIDEO"
  INPUT_VIDEO="$AI_GEN_VIDEO"
fi

# Optional 1988-1990s VHS camcorder post-grade + lower-right timecode (set RSN_VHS_GRADE=1)
VF_ARGS=()
if [ "${RSN_VHS_GRADE:-0}" = "1" ]; then
  VF_ARGS=(-vf "scale=1280:720:flags=bicubic,chromashift=cbh=-3:crh=3,eq=saturation=1.12:contrast=1.06:gamma=1.03,noise=alls=10:allf=t+u,drawtext=text='%{pts\:hms}':x=w-tw-48:y=h-th-36:fontsize=28:fontcolor=white@0.85:shadowcolor=black@0.85:shadowx=2:shadowy=2")
fi

ffmpeg -y -i "$INPUT_VIDEO" "${VF_ARGS[@]}" \
  -c:v libx264 -preset fast -crf 23 -pix_fmt yuv420p \
  -c:a aac -b:a 128k -movflags +faststart \
  "$JOB_SRC_DIR/episode.mp4"

ffmpeg -y -i "$JOB_SRC_DIR/episode.mp4" \
  -c:v copy -c:a copy \
  -hls_time 4 -hls_playlist_type vod \
  -hls_segment_filename "$JOB_SRC_DIR/seg_%03d.ts" \
  "$JOB_SRC_DIR/master.m3u8"

python3 - "$SRC_OUT/channel_feed.json" "$JOB_ID" "$CHANNEL_ID" "$TITLE" "$SITE_BASE" << 'PYEOF'
import datetime, json, re, sys
from pathlib import Path

feed_path = Path(sys.argv[1])
job_id, channel_id, title, site_base = sys.argv[2:6]

if feed_path.exists():
    data = json.loads(feed_path.read_text(encoding="utf-8"))
else:
    data = {"network": "RED SPADE NETWORK", "episodes": []}

def clean_url(val):
    if not isinstance(val, str):
        return val
    m = re.search(r'\((https?://[^)\s]+)\)', val)
    return m.group(1) if m else val.strip("[]")

episodes = []
for ep in data.get("episodes", []):
    for k, v in list(ep.get("streams", {}).items()):
        ep["streams"][k] = clean_url(v)
    if ep.get("job_id") != job_id:
        episodes.append(ep)

segs = sorted(p.name for p in (feed_path.parent / job_id).glob("seg_*.ts"))
base_url = f"{site_base}/{job_id}"

episodes.append({
    "job_id": job_id,
    "channel_id": channel_id,
    "title": title,
    "updated_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    "streams": {
        "hls": f"{base_url}/master.m3u8",
        "mp4": f"{base_url}/episode.mp4",
    },
    "files": {
        "playlist": "master.m3u8",
        "master": "episode.mp4",
        "segments": segs,
    },
})

data["episodes"] = episodes
feed_path.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
PYEOF

cp "$SRC_OUT/channel_feed.json" "$DOC_OUT/channel_feed.json"
rm -rf "$JOB_DOC_DIR"
cp -r "$JOB_SRC_DIR" "$JOB_DOC_DIR"

git -C "$HOME" add s2ud10z_render_engine/out docs
git -C "$HOME" commit -m "Ingest and publish $JOB_ID"
git -C "$HOME" stash push -m "publish_stream_autostash" >/dev/null 2>&1 || true
git -C "$HOME" pull --rebase origin main || (git -C "$HOME" checkout --ours docs/ && git -C "$HOME" add docs/ && git -C "$HOME" rebase --continue)
git -C "$HOME" push origin HEAD:main
git -C "$HOME" stash pop >/dev/null 2>&1 || true

echo "Published $JOB_ID -> $SITE_BASE/$JOB_ID/master.m3u8"
