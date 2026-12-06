FROM python:3.14-slim AS base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VIRTUALENVS_CREATE=false

WORKDIR /app

# Install system dependencies (minimal)
RUN apt-get update && apt-get install -y --no-install-recommends \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN pip install poetry

# Copy project files (README is the package readme, so it must be present)
COPY pyproject.toml poetry.lock* README.md LICENSE ./
COPY src/ ./src/

# Install runtime dependencies only
RUN poetry install --only main --no-interaction

# Create non-root user
RUN useradd -m -u 1000 distill && chown -R distill:distill /app
USER distill

# Set entry point
ENTRYPOINT ["distill-align"]
CMD ["--help"]
