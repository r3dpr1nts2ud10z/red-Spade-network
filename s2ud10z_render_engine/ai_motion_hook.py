#!/usr/bin/env python3
"""
Pluggable I2V / V2V pre-pass hook for s2ud10z_render_engine.
Env vars:
  RSN_MODE        : direct (default) | i2v | v2v
  RSN_AI_ENDPOINT : HTTP endpoint for your I2V/V2V worker (Replicate, Fal, ComfyUI, Runway, etc.)
  RSN_AI_API_KEY  : Bearer token for RSN_AI_ENDPOINT
  RSN_PROMPT      : Motion / style prompt (defaults to 1988-1990s NYC elevated railfanning aesthetic)
"""
import base64
import json
import os
import shutil
import sys
import urllib.request
from pathlib import Path

DEFAULT_PROMPT = (
    "1988 New York City elevated subway station railfanning footage, "
    "R42 silver stainless steel train rolling along elevated tracks, "
    "handheld VHS camcorder look, warm sodium lights, subtle film grain"
)

def main():
    if len(sys.argv) < 3:
        sys.exit("Usage: ai_motion_hook.py <input_media> <output_mp4>")

    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    mode = os.environ.get("RSN_MODE", "direct").strip().lower()
    endpoint = os.environ.get("RSN_AI_ENDPOINT", "").strip()
    api_key = os.environ.get("RSN_AI_API_KEY", "").strip()
    prompt = os.environ.get("RSN_PROMPT", DEFAULT_PROMPT).strip()

    if mode not in {"i2v", "v2v"} or not endpoint:
        if src.resolve() != dst.resolve():
            shutil.copy2(src, dst)
        print(f"[ai_motion_hook] passthrough mode={mode}")
        return

    payload = {
        "mode": mode,
        "prompt": prompt,
        "filename": src.name,
        "media_b64": base64.b64encode(src.read_bytes()).decode("ascii"),
    }
    headers = {"Content-Type": "application/json"}
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        body = json.loads(resp.read().decode("utf-8"))

    if "video_url" in body:
        urllib.request.urlretrieve(body["video_url"], dst)
    elif "video_b64" in body:
        dst.write_bytes(base64.b64decode(body["video_b64"]))
    else:
        raise RuntimeError(f"Unexpected I2V/V2V response keys: {list(body.keys())}")

    print(f"[ai_motion_hook] generated {mode} -> {dst}")

if __name__ == "__main__":
    main()
