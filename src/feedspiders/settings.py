# https://docs.scrapy.org/en/latest/topics/settings.html

from feedspiders import __version__

BOT_NAME = "feedspiders"

SPIDER_MODULES = ["feedspiders.spiders"]
NEWSPIDER_MODULE = "feedspiders.spiders"

USER_AGENT = (
    f"feedspiders/{__version__} (+https://github.com/rangertaha/scrapy-spiders)"
)
ROBOTSTXT_OBEY = True

FEED_EXPORT_ENCODING = "utf-8"

TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
