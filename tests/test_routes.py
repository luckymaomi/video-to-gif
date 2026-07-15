from __future__ import annotations

import io
import time

from app.converter import VideoMetadata


def test_home_renders_workspace(client):
    response = client.get("/")
    assert response.status_code == 200
    assert "视频转 GIF" in response.get_data(as_text=True)


def test_upload_rejects_missing_and_unsupported_files(client):
    missing = client.post("/api/uploads", data={})
    unsupported = client.post(
        "/api/uploads",
        data={"video": (io.BytesIO(b"not a video"), "notes.txt")},
        content_type="multipart/form-data",
    )
    assert missing.status_code == 400
    assert unsupported.status_code == 415


def test_upload_convert_status_and_download(client, monkeypatch):
    monkeypatch.setattr(
        "app.routes.probe_video",
        lambda _path: VideoMetadata(duration=90.0, width=1280, height=720, fps=30.0),
    )

    def fake_convert(_input, output, options, on_progress):
        assert options.duration == 60
        on_progress(50)
        output.write_bytes(b"GIF89a" + (b"\x00" * 32))
        on_progress(100)

    monkeypatch.setattr("app.jobs.convert_video", fake_convert)

    upload = client.post(
        "/api/uploads",
        data={"video": (io.BytesIO(b"video bytes"), "演示片段.mp4")},
        content_type="multipart/form-data",
    )
    assert upload.status_code == 201
    job = upload.get_json()["job"]
    assert job["status"] == "ready"
    assert job["name"] == "演示片段.mp4"
    assert job["metadata"]["width"] == 1280

    invalid = client.post(
        f"/api/jobs/{job['id']}/convert",
        json={"start": 3, "end": 2, "width": 480, "fps": 12, "quality": "balanced"},
    )
    assert invalid.status_code == 400

    started = client.post(
        f"/api/jobs/{job['id']}/convert",
        json={"start": 0, "end": 60, "width": 480, "fps": 12, "quality": "balanced"},
    )
    assert started.status_code == 202

    status = None
    for _ in range(50):
        status = client.get(f"/api/jobs/{job['id']}").get_json()["job"]
        if status["status"] == "complete":
            break
        time.sleep(0.01)
    assert status is not None
    assert status["status"] == "complete"
    assert status["output_size"] == 38

    download = client.get(status["download_url"])
    assert download.status_code == 200
    assert download.mimetype == "image/gif"
    assert download.data.startswith(b"GIF89a")


def test_unknown_job_is_not_exposed(client):
    assert client.get("/api/jobs/not-a-job").status_code == 404
    assert client.get("/api/jobs/not-a-job/download").status_code == 404


def test_app_does_not_set_request_size_limit(app):
    assert app.config["MAX_CONTENT_LENGTH"] is None
