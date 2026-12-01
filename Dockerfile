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
COPY examples/ examples/

# Copy portability files (NAV-INFRA-001.1-S3)
COPY .dockerignore .dockerignore
COPY .gitattributes .gitattributes

# Run the kata on the bundled example by default (ADR-005)
CMD ["python", "src/mission_control.py", "examples/mission.txt"]
