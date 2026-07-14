from __future__ import annotations

import json
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import uuid
from pathlib import Path

import imageio_ffmpeg
from werkzeug.serving import make_server

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from app import create_app


def multipart_body(path: Path) -> tuple[bytes, str]:
    boundary = f"----video-to-gif-{uuid.uuid4().hex}"
    body = bytearray()
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(b'Content-Disposition: form-data; name="video"; filename="smoke.mp4"\r\n')
    body.extend(b"Content-Type: video/mp4\r\n\r\n")
    body.extend(path.read_bytes())
    body.extend(f"\r\n--{boundary}--\r\n".encode())
    return bytes(body), boundary


def request_json(url: str, method: str = "GET", data: bytes | None = None, headers: dict | None = None):
    request = urllib.request.Request(url, method=method, data=data, headers=headers or {})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.status, json.loads(response.read())


def main() -> None:
    with tempfile.TemporaryDirectory() as temporary:
        root = Path(temporary)
        source = root / "smoke.mp4"
        subprocess.run(
            [
                imageio_ffmpeg.get_ffmpeg_exe(),
                "-y",
                "-f",
                "lavfi",
                "-i",
                "testsrc2=size=320x180:rate=15",
                "-t",
                "1.5",
                "-pix_fmt",
                "yuv420p",
                str(source),
            ],
            check=True,
            capture_output=True,
        )

        app = create_app({"WORK_ROOT": root / "jobs", "TESTING": True})
        server = make_server("127.0.0.1", 0, app)
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            body, boundary = multipart_body(source)
            status, upload = request_json(
                f"{base}/api/uploads",
                method="POST",
                data=body,
                headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
            )
            assert status == 201
            job_id = upload["job"]["id"]
            settings = json.dumps(
                {"start": 0, "end": 1.2, "width": 320, "fps": 10, "quality": "balanced"}
            ).encode()
            status, _started = request_json(
                f"{base}/api/jobs/{job_id}/convert",
                method="POST",
                data=settings,
                headers={"Content-Type": "application/json"},
            )
            assert status == 202

            result = None
            for _ in range(150):
                _status, payload = request_json(f"{base}/api/jobs/{job_id}")
                result = payload["job"]
                if result["status"] in {"complete", "failed"}:
                    break
                time.sleep(0.1)
            assert result and result["status"] == "complete", result
            with urllib.request.urlopen(f"{base}{result['download_url']}", timeout=30) as response:
                gif = response.read()
            assert gif[:6] in {b"GIF87a", b"GIF89a"}
            print(
                json.dumps(
                    {
                        "status": "ok",
                        "job": job_id,
                        "gif_bytes": len(gif),
                        "metadata": upload["job"]["metadata"],
                    },
                    ensure_ascii=False,
                )
            )
        finally:
            server.shutdown()
            app.extensions["job_manager"].close()


if __name__ == "__main__":
    main()
