# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html
import json


class ArticlesPipeline:
    def open_spider(self, spider):
        # Closed in close_spider, per the standard Scrapy pipeline pattern.
        self.file = open("urls.jl", "w", encoding="utf-8")  # noqa: SIM115

    def close_spider(self, spider):
        self.file.close()

    def process_item(self, item, spider):
        line = json.dumps(dict(item)) + "\n"
        self.file.write(line)
        return item
