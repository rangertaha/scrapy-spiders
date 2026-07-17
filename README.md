# scrapy-spiders

[![CI](https://github.com/rangertaha/scrapy-spiders/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/scrapy-spiders/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](pyproject.toml)
[![License: MIT](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A collection of Scrapy spiders that crawl websites looking for RSS/Atom
feeds. Each spider walks the pages of one or more domains, runs every
response through [feedparser](https://github.com/kurtmckee/feedparser), and
records the URL of anything that parses as a feed.

## Install

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/rangertaha/scrapy-spiders
cd scrapy-spiders
uv sync
```

## Run

Two independent Scrapy projects live under `spiders/`; run each from its own
directory (the one containing `scrapy.cfg`):

```sh
# rss project
cd spiders/rss
uv run scrapy crawl rss -a domain=example.com

# articles project
cd spiders/articles
uv run scrapy crawl articles -a domain=example.com
```

The `-a domain=<host>` argument crawls that single domain
(`http://<host>`). If omitted, the spider crawls **all 242 domains** listed
in the project's `misc/popular.txt` — be sure that is what you want.

### Output

Feed URLs found are written as JSON lines to `urls.jl` in the directory you
run from:

```json
{"url": "http://example.com/feed.xml"}
```

Crawl logs go to `rss.log` / `articles.log` in the same directory. Both
projects obey `robots.txt` (`ROBOTSTXT_OBEY = True`).

## Project layout

```
spiders/
  rss/                # Scrapy project: spider "rss"
    scrapy.cfg
    rss/
      spiders/url_spider.py   # RssSpider (CrawlSpider)
      pipelines.py            # JSON-lines writer -> urls.jl
      misc/popular.txt        # default domain list
      misc/google.txt         # larger domain list (currently unused)
  articles/           # Scrapy project: spider "articles" (same design)
tests/                # offline pytest suite (synthetic responses only)
```

The two projects are currently near-identical; they are kept separate so
each can evolve its own crawl rules and pipelines.

## Development

```sh
uv sync                      # install runtime + dev dependencies
uv run pytest                # run the offline test suite
uv run pytest --cov          # ...with coverage
uvx ruff format .            # format
uvx ruff check .             # lint
uv run mypy                  # type-check
```

Tests never touch the network; spiders are exercised with synthetic
RSS/HTML responses.

## License

[MIT](LICENSE)
