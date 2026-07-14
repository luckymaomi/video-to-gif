from __future__ import annotations

import atexit
import tempfile
from pathlib import Path

from flask import Flask

from .jobs import JobManager
from .routes import bp


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config.from_mapping(
        JOB_TTL_SECONDS=60 * 60,
        WORK_ROOT=Path(tempfile.gettempdir()) / "video-to-gif",
    )
    if test_config:
        app.config.update(test_config)

    work_root = Path(app.config["WORK_ROOT"])
    work_root.mkdir(parents=True, exist_ok=True)
    manager = JobManager(work_root, ttl_seconds=app.config["JOB_TTL_SECONDS"])
    app.extensions["job_manager"] = manager
    atexit.register(manager.close)

    app.register_blueprint(bp)

    return app
