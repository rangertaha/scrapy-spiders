"""Smoke tests: `scrapy list` discovers each project's spider (offline)."""

import os
import subprocess
import sys
from pathlib import Path

import pytest

PROJECT_DIRS = {
    "rss": Path(__file__).resolve().parent.parent / "spiders" / "rss",
    "articles": Path(__file__).resolve().parent.parent / "spiders" / "articles",
}


@pytest.mark.parametrize("project", sorted(PROJECT_DIRS))
def test_scrapy_list(project):
    env = {k: v for k, v in os.environ.items() if k != "SCRAPY_SETTINGS_MODULE"}
    result = subprocess.run(
        [sys.executable, "-m", "scrapy.cmdline", "list"],
        cwd=PROJECT_DIRS[project],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.split() == [project]
