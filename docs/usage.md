# Usage

## Installing

Install from GitHub with pip:

```sh
pip install git+https://github.com/rangertaha/scrapy-spiders
```

or clone the repo and use [uv](https://docs.astral.sh/uv/):

```sh
git clone https://github.com/rangertaha/scrapy-spiders
cd scrapy-spiders
uv sync
```

Either way you get the `feedspiders` package and a `feedspiders` command. The
command is Scrapy's own CLI with the package settings loaded, so it works from
any directory and takes the usual Scrapy commands and options. In a uv
checkout, run it as `uv run feedspiders`.

```sh
feedspiders list
```

## Crawling one site

Pass a host, `host:port` or a full URL with `-a domain=`:

```sh
feedspiders crawl rss -a domain=example.com
feedspiders crawl rss -a domain=https://example.com/blog/
```

A bare host is fetched over `http://`. Only links on that host and its
subdomains are followed.

## Crawling a list of sites

Without `-a domain=` the spider crawls a domain list. `-a domains=` picks it:

* `popular`: 242 popular sites (the default)
* `google`: a larger list of about 6,000 domains
* a path to your own file, one domain per line

```sh
feedspiders crawl rss
feedspiders crawl rss -a domains=google
feedspiders crawl rss -a domains=sites.txt
```

The spider requests every link on each front page, so a big list is a long
crawl. Scrapy's `CLOSESPIDER_*` settings put a limit on it:

```sh
feedspiders crawl rss -a domains=google -s CLOSESPIDER_ITEMCOUNT=100
```

## Output

Feed URLs are written as JSON lines to `urls.jl` in the current directory,
replacing the file from the previous run:

```json
{"url": "http://example.com/feed.xml"}
```

`-o` or `-O` sends the results somewhere else, in any format Scrapy's feed
exports support:

```sh
feedspiders crawl rss -a domain=example.com -O feeds.csv
```

Logs go to stderr. Use `--logfile crawl.log` to write them to a file, or
`-L INFO` to drop the per-request debug lines.

## Settings

The spider obeys `robots.txt` and identifies itself as
`feedspiders/<version>`. Override any Scrapy setting with `-s`:

```sh
feedspiders crawl rss -a domain=example.com -s DOWNLOAD_DELAY=1
```

To use your own settings module, set `SCRAPY_SETTINGS_MODULE` before running
`feedspiders`.

## From a checkout

The repo has a `scrapy.cfg`, so plain `scrapy` works from its root too:

```sh
uv run scrapy crawl rss -a domain=example.com
```

## Docker

Build the image from the repo root. It runs `feedspiders` with `/data` as its
working directory:

```sh
docker build -t feedspiders .
docker run --rm --user "$(id -u):$(id -g)" -v "$PWD:/data" \
    feedspiders crawl rss -a domain=example.com
```
