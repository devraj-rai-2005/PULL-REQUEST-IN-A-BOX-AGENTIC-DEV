FROM python:3.11-slim-bookworm

# Prevent interactive prompts
ENV DEBIAN_FRONTEND=noninteractive
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1

# Install baseline dependencies, build tooling, and system libraries for CV/Audio
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    git \
    build-essential \
    pkg-config \
    ca-certificates \
    libgl1 \
    libglib2.0-0 \
    libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Upgrade pip and wheel first
RUN pip install --no-cache-dir --upgrade pip setuptools wheel

# Install standard testing, linting, and async tooling
RUN pip install --no-cache-dir \
    pytest>=8.3.0 \
    pytest-cov>=5.0.0 \
    pytest-asyncio>=0.24.0 \
    ruff>=0.6.5 \
    flake8>=7.1.0 \
    black>=24.8.0 \
    mypy>=1.11.2 \
    httpx>=0.27.0 \
    requests>=2.32.0 \
    pydantic>=2.8.0 \
    fastapi>=0.115.0

# Install Core Data Science & Machine Learning Stack
RUN pip install --no-cache-dir \
    numpy>=1.26.0 \
    scipy>=1.13.0 \
    pandas>=2.2.0 \
    scikit-learn>=1.5.0 \
    statsmodels>=0.14.0

# Install Deep Learning (PyTorch CPU version to keep image lightweight)
RUN pip install --no-cache-dir \
    torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu

# Install NLP & Text Processing Stack
RUN pip install --no-cache-dir \
    transformers>=4.44.0 \
    tokenizers>=0.19.0 \
    nltk>=3.9.0

# Install Computer Vision & Image Processing
RUN pip install --no-cache-dir \
    opencv-python-headless>=4.10.0 \
    pillow>=10.4.0

# Create a restricted unprivileged execution user
RUN groupadd -g 1001 sandboxgroup && \
    useradd -u 1001 -g sandboxgroup -m -s /bin/bash sandboxuser

WORKDIR /workspace
RUN chown -R sandboxuser:sandboxgroup /workspace

USER sandboxuser

CMD ["sleep", "infinity"]