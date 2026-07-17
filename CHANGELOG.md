# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

Entries before this file existed were reconstructed from the git history
(`65d0a3f`, `70f16dd`, `9b99de0`); the project has no release tags, so
pre-history work is grouped by commit date.

## [Unreleased]

### Added

- `pyproject.toml` with [uv](https://docs.astral.sh/uv/)-managed dependencies
  (`scrapy`, `feedparser`) and a `dev` group (`pytest`, `pytest-cov`, `mypy`),
  plus `uv.lock` and a `.python-version` pin (3.14).
- `.gitignore` covering Python bytecode, virtualenvs, Scrapy output
  (`*.log`, `urls.jl`, `.scrapy/`), and tool caches.
- MIT `LICENSE` and SPDX license metadata in `pyproject.toml`.
- Offline pytest suite under `tests/`: spider `parse_item` behavior against
  synthetic RSS/HTML responses, the `-a domain=...` argument handling,
  JSON-lines pipeline open/process/close behavior, settings sanity checks,
  and `scrapy list` smoke tests for both projects.
- Ruff (lint + format) and mypy configuration in `pyproject.toml`.
- GitHub Actions CI (`.github/workflows/ci.yml`): Ruff, mypy, and pytest on
  Python 3.12/3.13/3.14 for pushes and pull requests to `master`.
- This changelog.

### Changed

- Modernized both Scrapy projects (`spiders/rss`, `spiders/articles`) from
  Python 2 / Scrapy 0.x-era code to Python 3.12+ and Scrapy 2.17:
  removed `# -*- coding: utf-8 -*-` headers and `object` base classes,
  replaced the removed `scrapy.contrib.*` imports with
  `scrapy.linkextractors` / `scrapy.spiders`, converted `print` statements
  and `%`/`.format()` strings to logging and f-strings, and switched bare
  `except:` clauses to logged `except Exception:` handlers.
- Settings updated with modern Scrapy defaults: `ROBOTSTXT_OBEY = True`,
  the asyncio Twisted reactor, and `FEED_EXPORT_ENCODING = "utf-8"`.
- Pipelines now open/close their output file via `open_spider`/`close_spider`
  instead of `__init__`, and write text (`"w"`, UTF-8) instead of bytes.
- Rewrote `README.md` with install/run instructions and badges.

### Fixed

- `parse_item` never yielded a usable item: `item["url"]` was a bare
  `KeyError`-raising lookup instead of the assignment
  `item["url"] = response.url`.
- The `articles` project was wired to the wrong package: `scrapy.cfg` pointed
  at `rss.settings`/project `article`, `settings.py` declared `BOT_NAME =
  "rss"` and `rss.spiders` modules, and the spider imported `rss.items`,
  subclassed with `super(RssSpider, ...)` inside `ArticleSpider`, and was
  named `rss`. It is now a self-contained `articles` project with its own
  `ArticleItem`, `ArticlesPipeline`, and spider name `articles`.
- Spider `__init__` unconditionally overwrote `start_urls` with
  `http://None` when no `-a domain=...` argument was given; the override is
  now guarded by `if domain is not None`.
- `popular.txt` is now resolved relative to the package (`__file__`) instead
  of the process working directory, so the spiders and tests work from any
  directory.
- Passing `-a domain=...` now also narrows `allowed_domains` to that domain;
  previously it only replaced `start_urls`, so an off-list domain had all its
  links offsite-filtered and an on-list domain could crawl into the other
  241 default domains.
- Feed detection no longer reports every well-formed HTML page as a feed:
  `feedparser` returns `bozo == 0` for ordinary HTML, so `parse_item` now
  also requires a non-empty `page.version` (only set for real RSS/Atom
  documents).

## 2016-05-23 (commit `9b99de0`, untagged)

### Added

- Second Scrapy project `spiders/articles/` (copied from the `rss` project;
  its spider was left importing `rss.*` and named `rss` — fixed in
  Unreleased).

### Changed

- Restructured the repository: moved the `rss/` Scrapy project to
  `spiders/rss/` to hold multiple spider projects side by side.

## 2015-01-11 (commits `65d0a3f`, `70f16dd`, untagged)

### Added

- Initial commit with `README.md`.
- `rss` Scrapy project (Python 2 / Scrapy 0.x era): `RssSpider`, a
  `CrawlSpider` that crawls domains from `rss/misc/popular.txt`, detects RSS
  feeds with `feedparser`, and records feed URLs; `RssItem`; a JSON-lines
  `RssPipeline` writing `urls.jl`; and domain lists `misc/popular.txt`
  (242 domains) and `misc/google.txt` (19k domains, unused by code).
