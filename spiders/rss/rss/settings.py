# Scrapy settings for rss project
#
# For simplicity, this file contains only the most important settings by
# default. All the other settings are documented here:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html

BOT_NAME = "rss"

SPIDER_MODULES = ["rss.spiders"]
NEWSPIDER_MODULE = "rss.spiders"

# Crawl responsibly by identifying yourself (and your website) on the user-agent
# USER_AGENT = "rss (+http://www.yourdomain.com)"

LOG_ENABLED = True
LOG_FILE = "rss.log"

ITEM_PIPELINES = {
    "rss.pipelines.RssPipeline": 0,
}

# Modern Scrapy defaults
ROBOTSTXT_OBEY = True
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
