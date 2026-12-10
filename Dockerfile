# Fundev — Python CLI tool
# Multi-stage build for production deployment

# ========== Build stage ==========
FROM python:3.12-slim AS builder

WORKDIR /build

# Install build dependencies
COPY pyproject.toml requirements.lock README.md LICENSE ./
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.lock

# Copy source and install
COPY fundev/ fundev/
RUN pip install --no-cache-dir --no-deps .

# ========== Production stage ==========
FROM python:3.12-slim AS production

WORKDIR /app

# Install runtime dependencies only
RUN apt-get update && \
    apt-get install -y --no-install-recommends dumb-init && \
    rm -rf /var/lib/apt/lists/* && \
    groupadd -g 1001 fundev && \
    useradd -u 1001 -g fundev -s /bin/bash -m fundev

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.12/site-packages /usr/local/lib/python3.12/site-packages
COPY --from=builder /usr/local/bin/fundev /usr/local/bin/fundev

# Copy project files needed at runtime
COPY fundev/ /app/fundev/
COPY fundev.yaml /app/fundev.yaml
COPY knowledge/ /app/knowledge/

# Switch to non-root user
USER fundev

EXPOSE 8000

ENTRYPOINT ["dumb-init", "--"]
CMD ["fundev", "web", "--host", "0.0.0.0", "--port", "8000"]

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/api/health')" || exit 1
