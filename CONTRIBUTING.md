# Contributing

Bug reports and pull requests are welcome.

## Development

You need [uv](https://docs.astral.sh/uv/). Clone the repo and install the
package with its dev dependencies:

```sh
git clone https://github.com/rangertaha/scrapy-spiders
cd scrapy-spiders
uv sync --all-extras
```

Run the same checks CI runs before opening a pull request:

```sh
uv run ruff check .
uv run ruff format --check .
uv run mypy
uv run pytest --cov
uv run sphinx-build -W -b html docs docs/_build/html
```

The tests don't touch the internet. The crawl test runs the spider against a
local HTTP server.

## Pull requests

Keep a pull request to one change, add a test for any bug it fixes, and add a
line under `## [Unreleased]` in `CHANGELOG.md` for anything a user would notice.
