"""Sanity checks that each project's settings are wired to its own package."""

import pytest

import articles.settings
import rss.settings

PROJECTS = [
    pytest.param(rss.settings, "rss", "rss.pipelines.RssPipeline", id="rss"),
    pytest.param(
        articles.settings,
        "articles",
        "articles.pipelines.ArticlesPipeline",
        id="articles",
    ),
]


@pytest.mark.parametrize(("settings", "name", "pipeline"), PROJECTS)
def test_project_wiring(settings, name, pipeline):
    assert name == settings.BOT_NAME
    assert [f"{name}.spiders"] == settings.SPIDER_MODULES
    assert f"{name}.spiders" == settings.NEWSPIDER_MODULE
    assert {pipeline: 0} == settings.ITEM_PIPELINES
    assert f"{name}.log" == settings.LOG_FILE


@pytest.mark.parametrize(("settings", "name", "pipeline"), PROJECTS)
def test_modern_scrapy_defaults(settings, name, pipeline):
    assert settings.ROBOTSTXT_OBEY is True
    assert (
        settings.TWISTED_REACTOR
        == "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
    )
    assert settings.FEED_EXPORT_ENCODING == "utf-8"
