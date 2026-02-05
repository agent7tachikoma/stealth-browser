# Stealth Browser Docker Image
# Ubuntu 24.04 LTS + Chrome 120 + Python 3.12
# Optimized for anti-detection browser automation

FROM ubuntu:24.04

# Prevent interactive prompts during build
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Chrome version (pinned for stability, override with --build-arg)
ARG CHROME_VERSION=120.0.6099.224
ENV CHROME_VERSION=${CHROME_VERSION}

# Working directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    # Python
    python3.12 \
    python3.12-venv \
    python3-pip \
    # Chrome dependencies
    wget \
    gnupg \
    curl \
    unzip \
    # Chrome runtime dependencies
    libnss3 \
    libgconf-2-4 \
    libfontconfig1 \
    libxss1 \
    libappindicator3-1 \
    libasound2 \
    libxtst6 \
    xdg-utils \
    libgbm1 \
    libgtk-3-0 \
    libu2f-udev \
    libvulkan1 \
    # VNC support for headed mode
    xvfb \
    x11vnc \
    fluxbox \
    # Utilities
    fonts-liberation \
    libcurl4 \
    libdbus-1-3 \
    libdrm2 \
    libexpat1 \
    libgbm-dev \
    libglib2.0-0 \
    libnspr4 \
    libpango-1.0-0 \
    libvulkan1 \
    libxcomposite1 \
    libxdamage1 \
    libxfixes3 \
    libxkbcommon0 \
    libxrandr2 \
    # Cleanup
    && rm -rf /var/lib/apt/lists/*

# Download and install Chrome for Testing (pinned version)
RUN CHROME_MAJOR=$(echo ${CHROME_VERSION} | cut -d. -f1) && \
    wget -q "https://storage.googleapis.com/chrome-for-testing-public/${CHROME_VERSION}/linux64/chrome-linux64.zip" -O /tmp/chrome.zip && \
    unzip -q /tmp/chrome.zip -d /opt/ && \
    mv /opt/chrome-linux64 /opt/chrome && \
    ln -s /opt/chrome/chrome /usr/bin/google-chrome && \
    rm /tmp/chrome.zip

# Download matching ChromeDriver
RUN CHROME_MAJOR=$(echo ${CHROME_VERSION} | cut -d. -f1) && \
    wget -q "https://storage.googleapis.com/chrome-for-testing-public/${CHROME_VERSION}/linux64/chromedriver-linux64.zip" -O /tmp/chromedriver.zip && \
    unzip -q /tmp/chromedriver.zip -d /tmp/ && \
    mv /tmp/chromedriver-linux64/chromedriver /usr/local/bin/ && \
    chmod +x /usr/local/bin/chromedriver && \
    rm -rf /tmp/chromedriver.zip /tmp/chromedriver-linux64

# Create virtual environment
RUN python3.12 -m venv /app/venv
ENV PATH="/app/venv/bin:$PATH"

# Upgrade pip and install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir --upgrade pip setuptools wheel && \
    pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY scripts/ /app/scripts/
COPY SKILL.md /app/

# Create sessions directory with proper permissions
RUN mkdir -p /sessions && chmod 777 /sessions

# Set environment variables for browsers
ENV CHROME_BIN=/opt/chrome/chrome
ENV CHROMEDRIVER_PATH=/usr/local/bin/chromedriver
ENV DISPLAY=:99
ENV SESSIONS_DIR=/sessions

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python scripts/test_stealth.py || exit 1

# Entrypoint script
COPY scripts/docker-entrypoint.sh /app/
RUN chmod +x /app/docker-entrypoint.sh

ENTRYPOINT ["/app/docker-entrypoint.sh"]
CMD ["--help"]
