FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (for better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy only required project files instead of recursive COPY . .
COPY profiler/ ./profiler/
COPY dashboard/ ./dashboard/
COPY target_app/ ./target_app/
COPY samples/ ./samples/

EXPOSE 8050 8000

# Default command runs the live APM dashboard
CMD ["uvicorn", "dashboard.server:app", "--host", "0.0.0.0", "--port", "8050"]