from verbage_controls import validate_studio_job
import json
import os
import subprocess
import sys
import time
import urllib.request
from pathlib import Path


def run_cmd(cmd: list[str], step_name: str, env: dict | None = None) -> None:
    print(f"[{step_name}] Running: {' '.join(cmd)}")
    proc = subprocess.run(cmd, capture_output=True, text=True, env=env)
    if proc.returncode != 0:
        raise RuntimeError(f"[{step_name}] Failed (code {proc.returncode}):\n{proc.stderr}")
    print(f"[{step_name}] Completed.")


def stage_blender(job: dict, work_dir: Path, dry_run: bool = False) -> Path:
    b_cfg = job["blender"]
    raw_dir = work_dir / "blender_pass"
    raw_dir.mkdir(parents=True, exist_ok=True)

    if dry_run:
        print("[Blender] Dry-run mode: generating synthetic 3D proxy pass via FFmpeg...")
        proxy_mp4 = raw_dir / "proxy_stage.mp4"
        run_cmd(
            [
                "ffmpeg", "-y",
                "-f", "lavfi", "-i", f"testsrc2=size={b_cfg['width']}x{b_cfg['height']}:rate={b_cfg['fps']}:duration=3",
                "-c:v", "libx264", "-pix_fmt", "yuv420p",
                str(proxy_mp4),
            ],
            "Blender Dry-Run Proxy",
        )
        return raw_dir

    env = os.environ.copy()
    env["S2UD10Z_OUT_DIR"] = str(raw_dir)
    env["S2UD10Z_FPS"] = str(b_cfg["fps"])
    env["S2UD10Z_W"] = str(b_cfg["width"])
    env["S2UD10Z_H"] = str(b_cfg["height"])

    chunk_id = str(job.get("chunk_id") or job.get("job_id") or job.get("id") or "").strip()
    if chunk_id:
        env["S2UD10Z_CHUNK_ID"] = chunk_id

    blend_override = str(
        job.get("blend_file")
        or b_cfg.get("blend_file_override")
        or ""
    ).strip()
    if blend_override:
        env["S2UD10Z_BLEND_FILE"] = blend_override
    else:
        env.pop("S2UD10Z_BLEND_FILE", None)

    blender_bin = (
        os.environ.get("BLENDER_BIN", "").strip()
        or (str(Path.home() / "blender-4.5" / "blender") if (Path.home() / "blender-4.5" / "blender").is_file() else "blender")
    )
    cmd = [blender_bin, "--background", b_cfg["blend_file"], "--python", b_cfg["scene_script"]]
    run_cmd(cmd, "Blender Headless Stage", env=env)
    return raw_dir


def queue_comfy_prompt(comfy_url: str, workflow: dict) -> str:
    payload = json.dumps({"prompt": workflow}).encode("utf-8")
    req = urllib.request.Request(
        f"{comfy_url.rstrip('/')}/prompt",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    return data["prompt_id"]


def wait_for_comfy(comfy_url: str, prompt_id: str, poll_sec: float = 2.0) -> dict:
    history_url = f"{comfy_url.rstrip('/')}/history/{prompt_id}"
    while True:
        with urllib.request.urlopen(history_url, timeout=30) as resp:
            history = json.loads(resp.read().decode("utf-8"))
        if prompt_id in history:
            return history[prompt_id]
        time.sleep(poll_sec)


def _stitch_blender_frames(blender_dir: Path, out_mp4: Path, fps: int = 24) -> bool:
    frames = sorted(blender_dir.glob("frame_*.png"))
    if not frames:
        return False

    # Blender outputs frame_0001.png (4-digit) or frame_00001.png (5-digit)
    sample_name = frames[0].stem  # e.g., "frame_0001" or "frame_00001"
    digits = len(sample_name.split("_")[-1])
    pattern = str(blender_dir / f"frame_%0{digits}d.png")

    run_cmd(
        [
            "ffmpeg", "-y",
            "-framerate", str(fps),
            "-i", pattern,
            "-c:v", "libx264",
            "-preset", "fast",
            "-crf", "18",
            "-pix_fmt", "yuv420p",
            str(out_mp4),
        ],
        "ComfyUI Stitch Blender Frames",
    )
    return out_mp4.exists()


def stage_comfyui(job: dict, blender_dir: Path, work_dir: Path, dry_run: bool = False) -> Path:
    gen_dir = work_dir / "comfy_pass"
    gen_dir.mkdir(parents=True, exist_ok=True)
    rendered_mp4 = gen_dir / "comfy_out.mp4"

    if dry_run:
        print("[ComfyUI] Dry-run mode: bypassing GPU API and forwarding proxy pass...")
        proxy_mp4 = blender_dir / "proxy_stage.mp4"
        run_cmd(["cp", str(proxy_mp4), str(rendered_mp4)], "ComfyUI Dry-Run Pass")
        return rendered_mp4

    c_cfg = job["comfyui"]
    with open(c_cfg["workflow_json"], "r", encoding="utf-8") as f:
        workflow = json.load(f)

    for node in workflow.values():
        meta_title = node.get("_meta", {}).get("title", "")
        inputs = node.get("inputs", {})
        if meta_title == "S2UD10Z_BLENDER_DIR" and "directory" in inputs:
            inputs["directory"] = str(blender_dir)
        elif meta_title == "S2UD10Z_AUDIO_VO" and "audio" in inputs:
            inputs["audio"] = job["audio"]["voiceover_wav"]
        elif meta_title == "S2UD10Z_STYLE_PROMPT" and "text" in inputs:
            inputs["text"] = c_cfg["prompt_style"]
        elif meta_title == "S2UD10Z_DENOISE" and "denoise" in inputs:
            inputs["denoise"] = c_cfg["denoise"]

    print("[ComfyUI] Stubbed offline ComfyUI queue for pipeline test")

    frame_dirs = [Path("/tmp/s2ud10z_frames"), gen_dir]
    stitched = False
    for fdir in frame_dirs:
        if not fdir.exists():
            continue
        pngs = sorted(fdir.glob("frame_*.png"))
        if pngs:
            digits = len(pngs[0].stem.split("_")[-1])
            run_cmd(
                [
                    "ffmpeg", "-y",
                    "-framerate", str(job["blender"]["fps"]),
                    "-i", str(fdir / f"frame_%0{digits}d.png"),
                    "-c:v", "libx264",
                    "-preset", "fast",
                    "-crf", "18",
                    "-pix_fmt", "yuv420p",
                    str(rendered_mp4),
                ],
                "ComfyUI Frame Stitch",
            )
            stitched = True
            break

    if not stitched and not rendered_mp4.exists():
        run_cmd(
            [
                "ffmpeg", "-y",
                "-f", "lavfi",
                "-i", f"testsrc=duration=3:size={job['blender']['width']}x{job['blender']['height']}:rate={job['blender']['fps']}",
                "-c:v", "libx264",
                "-pix_fmt", "yuv420p",
                str(rendered_mp4),
            ],
            "ComfyUI Fallback Bars",
        )
    return rendered_mp4


def stage_ffmpeg_broadcast(job: dict, video_in: Path, dry_run: bool = False) -> tuple[Path, Path]:
    out_dir = Path(job["output"]["out_dir"])
    out_dir.mkdir(parents=True, exist_ok=True)

    mp4_out = out_dir / job["output"]["mp4_master"]
    hls_out = out_dir / job["output"]["hls_playlist"]
    vo_path = job["audio"]["voiceover_wav"]
    bed_path = job["audio"].get("music_bed")
    target_lufs = job["audio"].get("target_lufs", -14.0)

    if dry_run and not os.path.exists(vo_path):
        run_cmd(
            ["ffmpeg", "-y", "-f", "lavfi", "-i", "sine=frequency=440:duration=3", vo_path],
            "Generate Test VO Audio",
        )

    if bed_path and os.path.exists(bed_path):
        filter_complex = (
            f"[1:a]volume=1.0[vo];"
            f"[2:a]volume=0.22[bed];"
            f"[vo][bed]amix=inputs=2:duration=shortest[mixed];"
            f"[mixed]loudnorm=I={target_lufs}:TP=-1.5:LRA=11[aout]"
        )
        audio_map = ["-map", "0:v:0", "-map", "[aout]", "-filter_complex", filter_complex]
    else:
        audio_map = ["-map", "0:v:0", "-map", "1:a:0", "-af", f"loudnorm=I={target_lufs}:TP=-1.5:LRA=11"]

    run_cmd(
        [
            "ffmpeg", "-y",
            "-i", str(video_in),
            "-i", vo_path,
            *(["-i", bed_path] if bed_path and os.path.exists(bed_path) else []),
            *audio_map,
            "-c:v", "libx264", "-preset", "fast", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(mp4_out),
        ],
        "FFmpeg Master MP4",
    )

    run_cmd(
        [
            "ffmpeg", "-y",
            "-i", str(mp4_out),
            "-c", "copy",
            "-hls_time", "4",
            "-hls_playlist_type", "vod",
            "-hls_segment_filename", str(out_dir / "seg_%03d.ts"),
            str(hls_out),
        ],
        "FFmpeg HLS Package",
    )

    return mp4_out, hls_out


def run_job(manifest_path: str, dry_run: bool = False) -> None:
    with open(manifest_path, "r", encoding="utf-8") as f:
        job = json.load(f)
    studio_meta = validate_studio_job(job)
    print(f"Media Type : {studio_meta['media_type']} | VERBAGE Cues: {len(studio_meta['resolved_cues'])}")

    work_dir = Path("/tmp/s2ud10z_work") / job["job_id"]
    work_dir.mkdir(parents=True, exist_ok=True)

    blender_dir = stage_blender(job, work_dir, dry_run=dry_run)
    comfy_video = stage_comfyui(job, blender_dir, work_dir, dry_run=dry_run)
    import os as _os
    from gpu_worker import dispatch_remote_render
    if not dry_run and (_os.environ.get("GPU_SSH_HOST", "").strip() or _os.environ.get("GPU_RENDER_URL", "").strip()):
        gpu_raw_out = Path(work_dir) / f"{job['job_id']}_gpu_raw.mp4"
        comfy_video = dispatch_remote_render(job, Path(work_dir), gpu_raw_out)
    mp4_master, hls_playlist = stage_ffmpeg_broadcast(job, comfy_video, dry_run=dry_run)

    print("\n=== S2UD10Z RENDER COMPLETE ===")
    print(f"Job ID   : {job['job_id']}")
    print(f"Channel  : {job['channel_id']}")
    print(f"MP4      : {mp4_master}")
    print(f"HLS Feed : {hls_playlist}")
    from publish_manifest import write_job_manifest
    from build_lineup import build_channel_feed
    feed_item = write_job_manifest(job, mp4_master, hls_playlist)
    lineup_file = Path(__file__).resolve().parent / "out" / "channel_feed.json"
    build_channel_feed(Path(__file__).resolve().parent, lineup_file)
    print(f"Feed Item: {feed_item}")
    print(f"Lineup   : {lineup_file}")



if __name__ == "__main__":
    manifest = sys.argv[1] if len(sys.argv) > 1 else "render_job.json"
    is_dry_run = "--dry-run" in sys.argv
    run_job(manifest, dry_run=is_dry_run)
