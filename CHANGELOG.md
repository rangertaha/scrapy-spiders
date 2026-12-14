# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to
[Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] - 2026-12-14

### Changed

- The two Scrapy projects under `spiders/` are now one installable package,
  `feedspiders`, with a single `rss` spider. Run it with
  `feedspiders crawl rss` from any directory, or `scrapy crawl rss` from the
  repo. The `articles` spider was a copy of `rss` and is gone.
- Logs go to stderr instead of `rss.log`. Pass `--logfile` to write a file.
- Results are written to `urls.jl` through Scrapy's feed exports, so
  `-o`/`-O` on the command line replaces the default output.
- The spider sends a `feedspiders/<version>` user agent and obeys
  `robots.txt`.
- Requires Python 3.12 or newer and Scrapy 2.20 or newer. The code was
  ported from Python 2 and Scrapy 0.x.

### Added

- `-a domains=` picks the domain list to crawl: `popular` (the default),
  `google`, or a path to a file with one domain per line.
- `-a domain=` takes a host, `host:port` or a full URL.
- A Dockerfile for running the spider in a container.
- Tests, CI, type hints and docs.

### Fixed

- Feeds announced in `<link rel="alternate">` tags and links ending in
  `.rss` were never requested.
- `-a domain=` with a port filtered every link as offsite, and a full URL
  turned into `http://https://...`.
- `parse_item` never yielded an item (`item["url"]` was read instead of
  set), and every well-formed HTML page counted as a feed.
- Starting without `-a domain=` crawled `http://None` instead of the
  domain list.
- The domain list was read relative to the working directory.

## 2016-05-23

### Added

- Second Scrapy project, `spiders/articles/`, copied from `rss`.

### Changed

- Moved the `rss` project to `spiders/rss/`.

## 2015-01-11

### Added

- `rss` Scrapy project: a `CrawlSpider` that crawls the domains in
  `misc/popular.txt`, detects feeds with feedparser and writes their URLs
  to `urls.jl`.

[Unreleased]: https://github.com/rangertaha/scrapy-spiders/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/rangertaha/scrapy-spiders/releases/tag/v0.2.0
