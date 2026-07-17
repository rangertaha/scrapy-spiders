# Scrapy settings for articles project
#
# For simplicity, this file contains only the most important settings by
# default. All the other settings are documented here:
#
#     https://docs.scrapy.org/en/latest/topics/settings.html

BOT_NAME = "articles"

SPIDER_MODULES = ["articles.spiders"]
NEWSPIDER_MODULE = "articles.spiders"

# Crawl responsibly by identifying yourself (and your website) on the user-agent
# USER_AGENT = "articles (+http://www.yourdomain.com)"

LOG_ENABLED = True
LOG_FILE = "articles.log"

ITEM_PIPELINES = {
    "articles.pipelines.ArticlesPipeline": 0,
}

# Modern Scrapy defaults
ROBOTSTXT_OBEY = True
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"
