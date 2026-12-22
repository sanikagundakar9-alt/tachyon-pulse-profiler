FROM python:3.12-slim

WORKDIR /app

# Install dependencies first (for better Docker layer caching)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy project source code
COPY . .

EXPOSE 8050 8000

# Default command runs the live APM dashboard
CMD ["uvicorn", "dashboard.server:app", "--host", "0.0.0.0", "--port", "8050"]