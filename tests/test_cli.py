import os
import subprocess
import sys
from pathlib import Path

import pytest

from feedspiders import __version__, cli, settings


def test_list_spiders(tmp_path: Path) -> None:
    # Run outside the repo so scrapy.cfg can't be what finds the project.
    result = subprocess.run(
        [sys.executable, "-m", "feedspiders", "list"],
        cwd=tmp_path,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )

    assert result.returncode == 0, result.stderr
    assert result.stdout.split() == ["rss"]


def test_main_sets_settings_module(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("SCRAPY_SETTINGS_MODULE", raising=False)
    calls: list[list[str]] = []
    monkeypatch.setattr(cli, "execute", calls.append)

    cli.main(["list"])

    assert calls == [["feedspiders", "list"]]
    assert os.environ["SCRAPY_SETTINGS_MODULE"] == "feedspiders.settings"


def test_main_reads_sys_argv(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(cli, "execute", calls.append)
    monkeypatch.setattr(sys, "argv", ["feedspiders", "crawl", "rss"])

    cli.main()

    assert calls == [["feedspiders", "crawl", "rss"]]


def test_version_matches_metadata() -> None:
    from importlib.metadata import version

    assert version("scrapy-feed-spiders") == __version__


@pytest.mark.parametrize("name", ["SPIDER_MODULES", "NEWSPIDER_MODULE"])
def test_settings_point_at_package(name: str) -> None:
    value = getattr(settings, name)
    assert "feedspiders.spiders" in (value if isinstance(value, list) else [value])


def test_user_agent_has_version() -> None:
    assert settings.USER_AGENT.startswith(f"feedspiders/{__version__} ")
