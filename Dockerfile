FROM python:3.12-slim

WORKDIR /app

# Make modules in src/ importable by tests (architecture TD-1)
ENV PYTHONPATH=/app/src

# Install dependencies first (cached layer)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source code and tests
COPY src/ src/
COPY tests/ tests/

# Run tests by default
CMD ["pytest", "tests/", "-v", "--tb=short"]
