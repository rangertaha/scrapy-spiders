FROM python:3.14-slim AS build
COPY --from=ghcr.io/astral-sh/uv:0.13.15 /uv /usr/local/bin/uv
WORKDIR /src
COPY pyproject.toml uv.lock README.md LICENSE ./
COPY src ./src
RUN uv export --frozen --no-dev --no-emit-project -o requirements.txt \
    && pip install --no-cache-dir --prefix=/install --require-hashes -r requirements.txt \
    && pip install --no-cache-dir --prefix=/install --no-deps .

FROM python:3.14-slim
COPY --from=build /install /usr/local
RUN useradd --system --uid 10001 --home-dir /data --create-home feedspiders
USER feedspiders
WORKDIR /data
VOLUME ["/data"]
ENTRYPOINT ["feedspiders"]
CMD ["crawl", "rss"]
