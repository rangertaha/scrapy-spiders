# feedspiders

Scrapy spiders that crawl websites looking for RSS and Atom feeds. The `rss`
spider follows the links on each domain's front page, runs every response
through [feedparser](https://github.com/kurtmckee/feedparser) and writes the
URL of anything that parses as a feed to `urls.jl`.

```sh
pip install git+https://github.com/rangertaha/scrapy-spiders
feedspiders crawl rss -a domain=example.com
```

```{toctree}
:maxdepth: 2

usage
api
changelog
```
