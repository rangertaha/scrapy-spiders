# scrapy-spiders

[![CI](https://github.com/rangertaha/scrapy-spiders/actions/workflows/ci.yml/badge.svg)](https://github.com/rangertaha/scrapy-spiders/actions/workflows/ci.yml)
[![Coverage](https://img.shields.io/endpoint?url=https://rangertaha.github.io/scrapy-spiders/coverage.json)](https://github.com/rangertaha/scrapy-spiders/actions/workflows/ci.yml)
[![Python](https://img.shields.io/badge/python-3.12%20%7C%203.13%20%7C%203.14-blue)](https://github.com/rangertaha/scrapy-spiders/blob/master/pyproject.toml)
[![Docs](https://img.shields.io/badge/docs-github.io-blue)](https://rangertaha.github.io/scrapy-spiders/)
[![License](https://img.shields.io/github/license/rangertaha/scrapy-spiders)](https://github.com/rangertaha/scrapy-spiders/blob/master/LICENSE)

Scrapy spiders that crawl websites looking for RSS and Atom feeds.

The `rss` spider follows the links on each domain's front page, runs every
response through [feedparser](https://github.com/kurtmckee/feedparser) and
writes the URL of anything that parses as a feed to `urls.jl`.

* Finds feeds in `<a>` links and `<link rel="alternate">` tags
* Crawls one site or a list of domains (two lists are included)
* Obeys `robots.txt`

Docs: https://rangertaha.github.io/scrapy-spiders/

## Requirements

* [Python](https://www.python.org/) 3.12+
* [Scrapy](https://scrapy.org/) 2.20+

## Installation

```sh
pip install git+https://github.com/rangertaha/scrapy-spiders
```

Or from a clone with [uv](https://docs.astral.sh/uv/):

```sh
git clone https://github.com/rangertaha/scrapy-spiders
cd scrapy-spiders
uv sync
```

## Usage

The `feedspiders` command is Scrapy's CLI with the package settings loaded, so
it works from any directory. Crawl one site with `-a domain=`:

```sh
feedspiders crawl rss -a domain=example.com
```

The domain can also be `host:port` or a full URL. Without it, the spider
crawls a domain list: `popular` (242 sites, the default), `google` (about
6,000) or your own file with one domain per line:

```sh
feedspiders crawl rss -a domains=google -s CLOSESPIDER_ITEMCOUNT=100
feedspiders crawl rss -a domains=sites.txt
```

Feed URLs are written as JSON lines to `urls.jl` in the current directory:

```json
{"url": "http://example.com/feed.xml"}
```

Use `-O feeds.csv` (or any other feed export) to write them somewhere else.
Logs go to stderr; `--logfile crawl.log` writes them to a file.

From a checkout, plain `scrapy` works from the repo root:

```sh
uv run scrapy crawl rss -a domain=example.com
```

## Docker

Build the image from the repo root and run it with the current directory
mounted at `/data`:

```sh
docker build -t feedspiders .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/data" \
    feedspiders crawl rss -a domain=example.com
```

The results land in `urls.jl` in the current directory.

## Development

```sh
uv sync --all-extras
uv run pytest --cov
uv run ruff check .
uv run mypy
```

See [CONTRIBUTING.md](https://github.com/rangertaha/scrapy-spiders/blob/master/CONTRIBUTING.md) for the full list of checks.

## TODO

* Follow links deeper than the front page, with a depth limit
* Save the feed title and type along with the URL
