# PewPewPew Cybersecurity Toolkit Dockerfile
# This Dockerfile creates a containerized environment for the PewPewPew toolkit

# Use a Python base image with GUI support
FROM python:3.9-slim-bullseye

# Set environment variables
ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DISPLAY=:0

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    # Basic utilities
    wget curl git unzip \
    # Network tools
    nmap tcpdump netcat-openbsd whois dnsutils net-tools iputils-ping \
    # Development tools
    build-essential libssl-dev libffi-dev \
    # GUI dependencies
    xvfb x11vnc xauth xterm \
    # Additional languages
    default-jdk nodejs npm golang ruby perl php \
    # Forensics tools
    sleuthkit foremost binwalk exiftool \
    # Security tools
    hydra john hashcat \
    # Additional dependencies
    libpcap-dev libpq-dev zlib1g-dev libjpeg-dev libpng-dev \
    # Cleanup
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set up working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application code
COPY . .

# Create necessary directories
RUN mkdir -p logs results data models

# Set permissions
RUN chmod +x src/cli.py src/gui/modern_gui.py

# Create a non-root user for better security
RUN useradd -m pewuser && \
    chown -R pewuser:pewuser /app
USER pewuser

# Expose ports
EXPOSE 8080 8000 5000

# Set up entrypoint script
COPY docker-entrypoint.sh /usr/local/bin/
USER root
RUN chmod +x /usr/local/bin/docker-entrypoint.sh
USER pewuser

# Set the entrypoint
ENTRYPOINT ["docker-entrypoint.sh"]

# Default command (can be overridden)
CMD ["cli"]