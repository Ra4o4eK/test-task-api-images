FROM python:3.11-slim AS base

# Install uv (fast Python package manager) and minimal tools
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && update-ca-certificates

RUN curl -LsSf https://astral.sh/uv/install.sh | sh

# uv installs to /root/.local/bin
ENV PATH="/root/.local/bin:${PATH}"

WORKDIR /app

# Copy project metadata first for better layer caching
COPY pyproject.toml uv.lock ./

# Install dependencies into the system interpreter
# Prefer the lock file if present; fall back to pyproject
RUN uv pip install --system -r uv.lock || uv pip install --system .

# Copy application code and SQL
COPY src ./src
COPY sql ./sql

# Create logs dir (can also be mounted as a volume)
RUN mkdir -p /logs

ENV LOG_DIR=/logs \
    LOG_LEVEL=INFO \
    HOST=0.0.0.0 \
    PORT=8080 \
    PYTHONPATH=/app/src

EXPOSE 8080

CMD ["python", "-m", "src.main"]