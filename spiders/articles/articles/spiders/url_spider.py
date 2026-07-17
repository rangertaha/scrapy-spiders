from pathlib import Path

import feedparser
from scrapy.linkextractors import LinkExtractor
from scrapy.spiders import CrawlSpider, Rule

from articles.items import ArticleItem

DOMAINS_FILE = Path(__file__).resolve().parent.parent / "misc" / "popular.txt"


def get_domains():
    lines = DOMAINS_FILE.read_text(encoding="utf-8").splitlines()
    domains = [line.strip() for line in lines if line.strip()]
    urls = [f"http://{domain}" for domain in domains]
    return domains, urls


class ArticleSpider(CrawlSpider):
    name = "articles"
    allowed_domains, start_urls = get_domains()

    rules = (Rule(LinkExtractor(allow=(".*",)), callback="parse_item"),)

    def __init__(self, domain=None, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if domain is not None:
            self.allowed_domains = [domain]
            self.start_urls = [f"http://{domain}"]

    def parse_item(self, response):
        try:
            page = feedparser.parse(response.body)
            if page.bozo == 0 and page.version:
                self.logger.info("Found feed: %s", response.url)
                item = ArticleItem()
                item["url"] = response.url
                yield item
        except Exception:
            self.logger.exception("Failed to parse %s", response.url)
