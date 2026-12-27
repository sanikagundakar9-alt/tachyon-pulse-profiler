FROM python:3.12-slim

WORKDIR /app

# Install dependencies safely without running setup scripts where possible
COPY requirements.lock.txt .
RUN pip install --only-binary :all: --no-cache-dir --require-hashes -r requirements.lock.txt

# Copy only required project files
COPY profiler/ ./profiler/
COPY dashboard/ ./dashboard/
COPY target_app/ ./target_app/
COPY samples/ ./samples/

# Create a non-root user for better security
RUN useradd --create-home appuser
USER appuser

EXPOSE 8050 8000

CMD ["uvicorn", "dashboard.server:app", "--host", "0.0.0.0", "--port", "8050"]