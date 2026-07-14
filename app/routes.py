from __future__ import annotations

import re
from pathlib import Path

from flask import Blueprint, current_app, jsonify, render_template, request, send_file

from .converter import ConversionOptions, MediaError, probe_video
from .jobs import JobManager


bp = Blueprint("main", __name__)
ALLOWED_EXTENSIONS = {".mp4", ".mov", ".webm", ".mkv", ".avi", ".m4v", ".mpeg", ".mpg"}


def display_name(raw_name: str) -> str:
    basename = Path(raw_name.replace("\\", "/")).name
    cleaned = re.sub(r"[\x00-\x1f\x7f]", "", basename).strip()
    return cleaned[:180]


def manager() -> JobManager:
    value: JobManager = current_app.extensions["job_manager"]
    value.cleanup_expired()
    return value


@bp.get("/")
def index():
    return render_template("index.html")


@bp.post("/api/uploads")
def upload():
    uploaded = request.files.get("video")
    if uploaded is None or not uploaded.filename:
        return jsonify(error="请选择一个视频文件。"), 400

    original_name = display_name(uploaded.filename)
    suffix = Path(original_name).suffix.lower()
    if suffix not in ALLOWED_EXTENSIONS:
        return jsonify(error="支持 MP4、MOV、WebM、MKV、AVI、M4V、MPEG 和 MPG 视频。"), 415

    job_manager = manager()
    _job_id, directory = job_manager.create_directory()
    input_path = directory / f"source{suffix}"
    try:
        uploaded.save(input_path)
        if input_path.stat().st_size == 0:
            raise MediaError("视频文件不能为空。")
        metadata = probe_video(input_path)
        job = job_manager.create(input_path, original_name, metadata)
    except MediaError as exc:
        job_manager.discard_directory(directory)
        return jsonify(error=str(exc)), 422
    except Exception:
        job_manager.discard_directory(directory)
        current_app.logger.exception("Upload processing failed")
        return jsonify(error="处理上传文件时发生错误。"), 500
    return jsonify(job=job.public()), 201


@bp.post("/api/jobs/<job_id>/convert")
def convert(job_id: str):
    job_manager = manager()
    job = job_manager.get(job_id)
    if not job:
        return jsonify(error="任务不存在或已过期。"), 404
    try:
        options = ConversionOptions.from_payload(request.get_json(silent=True) or {}, job.metadata.duration)
        job_manager.start(job_id, options)
    except MediaError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(job=job.public()), 202


@bp.get("/api/jobs/<job_id>")
def status(job_id: str):
    job = manager().get(job_id)
    if not job:
        return jsonify(error="任务不存在或已过期。"), 404
    return jsonify(job=job.public())


@bp.get("/api/jobs/<job_id>/download")
def download(job_id: str):
    job = manager().get(job_id)
    if not job or job.status != "complete" or not job.output_path:
        return jsonify(error="GIF 尚未生成或任务已过期。"), 404
    return send_file(
        job.output_path,
        mimetype="image/gif",
        as_attachment=request.args.get("preview") != "1",
        download_name=f"{Path(job.original_name).stem}.gif",
        max_age=0,
    )
