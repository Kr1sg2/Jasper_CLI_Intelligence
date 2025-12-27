# Jasper CLI Coder - Dockerfile
# Memory-first AI coding assistant with persistent project memory

FROM python:3.11-slim

# Metadata
LABEL maintainer="Jasper CLI Coder"
LABEL description="Terminal-based AI coding assistant with persistent memory"
LABEL version="0.1.0"

# Create non-root user for security
# UID/GID 1000 is common default for host users, helps with file permissions
RUN groupadd --gid 1000 jasper && \
    useradd --uid 1000 --gid jasper --shell /bin/bash --create-home jasper

# Set working directory
WORKDIR /workspace

# Install system dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        git \
        curl \
        vim \
        less \
    && rm -rf /var/lib/apt/lists/*

# Copy project files (as root initially)
COPY --chown=jasper:jasper pyproject.toml /app/
COPY --chown=jasper:jasper README.md /app/
COPY --chown=jasper:jasper jasper/ /app/jasper/
COPY --chown=jasper:jasper tests/ /app/tests/

# Install Python dependencies
WORKDIR /app
RUN pip install --no-cache-dir poetry && \
    poetry config virtualenvs.create false && \
    poetry install --no-interaction --no-ansi

# Switch to non-root user
USER jasper

# Set workspace as working directory
# This will be mounted from host
WORKDIR /workspace

# Default command: show help
CMD ["jasper", "--help"]
