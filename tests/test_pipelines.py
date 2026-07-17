"""Tests for the JSON-lines pipelines (written to a temporary directory)."""

import json

import pytest

from articles.items import ArticleItem
from articles.pipelines import ArticlesPipeline
from rss.items import RssItem
from rss.pipelines import RssPipeline

PIPELINES = [
    pytest.param(RssPipeline, RssItem, id="rss"),
    pytest.param(ArticlesPipeline, ArticleItem, id="articles"),
]


@pytest.mark.parametrize(("pipeline_cls", "item_cls"), PIPELINES)
def test_pipeline_writes_json_lines(tmp_path, monkeypatch, pipeline_cls, item_cls):
    monkeypatch.chdir(tmp_path)
    pipeline = pipeline_cls()
    spider = None

    pipeline.open_spider(spider)
    items = [item_cls(url=f"http://example.com/feed{i}.xml") for i in range(3)]
    for item in items:
        assert pipeline.process_item(item, spider) is item
    pipeline.close_spider(spider)

    output = tmp_path / "urls.jl"
    assert output.exists()
    lines = output.read_text(encoding="utf-8").splitlines()
    assert [json.loads(line) for line in lines] == [
        {"url": f"http://example.com/feed{i}.xml"} for i in range(3)
    ]


@pytest.mark.parametrize(("pipeline_cls", "item_cls"), PIPELINES)
def test_pipeline_close_closes_file(tmp_path, monkeypatch, pipeline_cls, item_cls):
    monkeypatch.chdir(tmp_path)
    pipeline = pipeline_cls()

    pipeline.open_spider(None)
    pipeline.close_spider(None)

    assert pipeline.file.closed


@pytest.mark.parametrize(("pipeline_cls", "item_cls"), PIPELINES)
def test_pipeline_truncates_previous_output(
    tmp_path, monkeypatch, pipeline_cls, item_cls
):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "urls.jl").write_text("stale\n", encoding="utf-8")

    pipeline = pipeline_cls()
    pipeline.open_spider(None)
    pipeline.close_spider(None)

    assert (tmp_path / "urls.jl").read_text(encoding="utf-8") == ""
