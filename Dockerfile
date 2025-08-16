FROM python:3.11-slim

LABEL maintainer="CodeCreate Team <support@codecreate.ai>"
LABEL description="CodeCreate - AI-Powered Module Generator"
LABEL version="1.0.0"

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PATH="/opt/cursor:$PATH"

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    git \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Cursor CLI
RUN curl -fsSL https://download.cursor.sh/linux/appimage/x64 -o cursor && \
    chmod +x cursor && \
    mkdir -p /opt/cursor && \
    mv cursor /opt/cursor/cursor

# Create app directory
WORKDIR /app

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Create directories for generated modules
RUN mkdir -p /app/modules /app/logs

# Make scripts executable
RUN chmod +x codecreate_tool.py validate_spec.py

# Create non-root user
RUN useradd --create-home --shell /bin/bash codecreate && \
    chown -R codecreate:codecreate /app

USER codecreate

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import codecreate_tool; print('OK')" || exit 1

# Default command
ENTRYPOINT ["python", "codecreate_tool.py"]
CMD ["--help"]
