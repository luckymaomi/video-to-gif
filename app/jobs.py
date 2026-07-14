from __future__ import annotations

import shutil
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path

from .converter import ConversionOptions, MediaError, VideoMetadata, convert_video


@dataclass
class Job:
    id: str
    directory: Path
    input_path: Path
    original_name: str
    metadata: VideoMetadata
    status: str = "ready"
    progress: int = 0
    error: str | None = None
    output_path: Path | None = None
    output_size: int | None = None
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)

    def public(self) -> dict:
        payload = {
            "id": self.id,
            "name": self.original_name,
            "status": self.status,
            "progress": self.progress,
            "error": self.error,
            "metadata": self.metadata.to_dict(),
        }
        if self.status == "complete":
            payload.update(
                output_size=self.output_size,
                download_url=f"/api/jobs/{self.id}/download",
            )
        return payload


class JobManager:
    def __init__(self, root: Path, ttl_seconds: int = 3600):
        self.root = root
        self.ttl_seconds = ttl_seconds
        self._jobs: dict[str, Job] = {}
        self._lock = threading.RLock()
        self._executor = ThreadPoolExecutor(max_workers=2, thread_name_prefix="gif-converter")

    def create(self, input_path: Path, original_name: str, metadata: VideoMetadata) -> Job:
        job = Job(
            id=input_path.parent.name,
            directory=input_path.parent,
            input_path=input_path,
            original_name=original_name,
            metadata=metadata,
        )
        with self._lock:
            self._jobs[job.id] = job
        return job

    def create_directory(self) -> tuple[str, Path]:
        job_id = uuid.uuid4().hex
        directory = self.root / job_id
        directory.mkdir(parents=True, exist_ok=False)
        return job_id, directory

    def get(self, job_id: str) -> Job | None:
        with self._lock:
            return self._jobs.get(job_id)

    def start(self, job_id: str, options: ConversionOptions) -> Job:
        with self._lock:
            job = self._jobs.get(job_id)
            if not job:
                raise KeyError(job_id)
            if job.status != "ready":
                raise MediaError("该任务已开始转换，不能重复提交。")
            job.status = "processing"
            job.progress = 2
            job.updated_at = time.time()
            self._executor.submit(self._run, job, options)
            return job

    def _run(self, job: Job, options: ConversionOptions) -> None:
        output_path = job.directory / "result.gif"

        def update_progress(value: int) -> None:
            with self._lock:
                job.progress = value
                job.updated_at = time.time()

        try:
            convert_video(job.input_path, output_path, options, update_progress)
        except Exception as exc:
            with self._lock:
                job.status = "failed"
                job.error = str(exc) or "转换失败。"
                job.progress = 0
                job.updated_at = time.time()
        else:
            with self._lock:
                job.status = "complete"
                job.output_path = output_path
                job.output_size = output_path.stat().st_size
                job.progress = 100
                job.updated_at = time.time()
        finally:
            job.input_path.unlink(missing_ok=True)

    def cleanup_expired(self) -> None:
        cutoff = time.time() - self.ttl_seconds
        with self._lock:
            expired = [
                job_id
                for job_id, job in self._jobs.items()
                if job.updated_at < cutoff and job.status != "processing"
            ]
            for job_id in expired:
                job = self._jobs.pop(job_id)
                shutil.rmtree(job.directory, ignore_errors=True)

    def discard_directory(self, directory: Path) -> None:
        shutil.rmtree(directory, ignore_errors=True)

    def close(self) -> None:
        self._executor.shutdown(wait=False, cancel_futures=True)

