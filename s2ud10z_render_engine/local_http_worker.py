import json
import os
import subprocess
import tempfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path


class StudioRenderHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path not in ("/render", "/"):
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b'{"error":"not_found"}')
            return

        content_len = int(self.headers.get("Content-Length", "0"))
        raw_body = self.rfile.read(content_len) if content_len > 0 else b"{}"

        try:
            payload = json.loads(raw_body.decode("utf-8"))
        except Exception as exc:
            self.send_response(400)
            self.end_headers()
            self.wfile.write(json.dumps({"error": f"invalid_json: {exc}"}).encode("utf-8"))
            return

        job = payload.get("job") if isinstance(payload, dict) else {}
        job = job if isinstance(job, dict) else {}
        job_id = str(job.get("job_id", "rsn_local_job"))
        title = str(job.get("title", "R3DPR1NT S2UD10Z Render"))
        media_type = str(job.get("media_type", "studio"))

        with tempfile.TemporaryDirectory(prefix="s2ud10z_http_") as tmpdir:
            out_mp4 = Path(tmpdir) / f"{job_id}.mp4"
            label = f"R3DPR1NT S2UD10Z | {media_type.upper()} | {job_id}"
            safe_text = label.replace(":", "\\:").replace("'", "")

            cmd = [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "color=c=0x10141d:s=1280x720:r=24:d=4",
                "-vf",
                f"drawtext=text='{safe_text}':fontcolor=white:fontsize=28:x=(w-text_w)/2:y=(h-text_h)/2",
                "-c:v",
                "libx264",
                "-pix_fmt",
                "yuv420p",
                str(out_mp4),
            ]

            res = subprocess.run(cmd, capture_output=True, text=True)
            if res.returncode != 0 or not out_mp4.exists():
                fallback_cmd = [
                    "ffmpeg",
                    "-y",
                    "-f",
                    "lavfi",
                    "-i",
                    "color=c=0x10141d:s=1280x720:r=24:d=4",
                    "-c:v",
                    "libx264",
                    "-pix_fmt",
                    "yuv420p",
                    str(out_mp4),
                ]
                subprocess.run(fallback_cmd, check=True, capture_output=True)

            video_bytes = out_mp4.read_bytes()

        self.send_response(200)
        self.send_header("Content-Type", "video/mp4")
        self.send_header("Content-Length", str(len(video_bytes)))
        self.send_header("X-Studio-Worker", "R3DPR1NT-S2UD10Z-HTTP")
        self.send_header("X-Job-Id", job_id)
        self.send_header("X-Title", title)
        self.end_headers()
        self.wfile.write(video_bytes)

    def log_message(self, fmt, *args):
        print(f"[R3DPR1NT-HTTP] {self.address_string()} - {fmt % args}", flush=True)


def main():
    host = os.environ.get("S2UD10Z_HTTP_HOST", "127.0.0.1")
    port = int(os.environ.get("S2UD10Z_HTTP_PORT", "8787"))
    server = ThreadingHTTPServer((host, port), StudioRenderHandler)
    print(f"[R3DPR1NT-HTTP] Listening on http://{host}:{port}/render", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
