from __future__ import annotations

import pytest

from app import create_app


@pytest.fixture
def app(tmp_path):
    application = create_app(
        {
            "TESTING": True,
            "WORK_ROOT": tmp_path / "jobs",
            "JOB_TTL_SECONDS": 60,
        }
    )
    yield application
    application.extensions["job_manager"].close()


@pytest.fixture
def client(app):
    return app.test_client()

