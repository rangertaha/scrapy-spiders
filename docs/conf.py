from importlib.metadata import version as _version

project = "feedspiders"
author = "Rangertaha"
copyright = "2015, Rangertaha"
release = _version("scrapy-feed-spiders")
version = ".".join(release.split(".")[:2])

extensions = [
    "myst_parser",
    "sphinx.ext.autodoc",
    "sphinx.ext.intersphinx",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]

myst_heading_anchors = 2
autodoc_member_order = "bysource"
autodoc_typehints = "description"

intersphinx_mapping = {
    "python": ("https://docs.python.org/3", None),
    "scrapy": ("https://docs.scrapy.org/en/latest", None),
}

exclude_patterns = ["_build"]

html_theme = "furo"
html_title = f"feedspiders {release}"
