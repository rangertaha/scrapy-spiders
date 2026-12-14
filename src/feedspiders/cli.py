"""The ``feedspiders`` command: Scrapy's CLI bound to this project's settings."""

import os
import sys

from scrapy.cmdline import execute


def main(argv: list[str] | None = None) -> None:
    """Run a Scrapy command (``crawl``, ``list``, ...) with these spiders.

    Works from any directory, without a ``scrapy.cfg``. An explicit
    ``SCRAPY_SETTINGS_MODULE`` in the environment still wins.
    """
    if argv is None:
        argv = sys.argv[1:]
    os.environ.setdefault("SCRAPY_SETTINGS_MODULE", "feedspiders.settings")
    execute(["feedspiders", *argv])
