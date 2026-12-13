FROM python:3.13-alpine@sha256:b47659d21a60135f52f162f9a9234784dcef99bdbaf6cd57c8486bfd0eddb29d

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app/src \
    UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1
WORKDIR /app
RUN pip install --no-cache-dir --index-url https://pypi.org/simple uv==0.13.15
COPY pyproject.toml uv.lock ./
RUN uv sync --locked
COPY alembic.ini ./
COPY migrations ./migrations
COPY src ./src
COPY tests ./tests
RUN addgroup -S themis && adduser -S -G themis themis && chown -R themis:themis /app \
    && install -d -m 0700 -o themis -g themis /var/lib/themis-lifecycle
USER themis
ENV PATH="/app/.venv/bin:$PATH"
CMD ["python", "-m", "themis.core.main"]
