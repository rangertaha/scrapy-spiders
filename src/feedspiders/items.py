import scrapy


class FeedItem(scrapy.Item):
    """A page that parsed as an RSS or Atom feed."""

    url = scrapy.Field()
