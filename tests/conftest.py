"""Make both Scrapy projects importable without installing them."""

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
PROJECT_DIRS = {
    "rss": REPO_ROOT / "spiders" / "rss",
    "articles": REPO_ROOT / "spiders" / "articles",
}

for project_dir in PROJECT_DIRS.values():
    path = str(project_dir)
    if path not in sys.path:
        sys.path.insert(0, path)
