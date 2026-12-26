# Small official Python image
FROM python:3.13-slim

# Show logs straight away
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app

# Install packages first, so Docker can reuse this step when only code changes
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application
COPY run.py .
COPY app ./app

# Run as a normal user instead of root, with a folder for the database
RUN useradd --create-home appuser && mkdir /data && chown appuser /data
ENV DATABASE_PATH=/data/hostel.db
USER appuser

# The pipeline sets this, so /health shows which version is live
ARG APP_VERSION=local
ENV APP_VERSION=$APP_VERSION

EXPOSE 8000

# Gunicorn is a production web server for Python apps
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "--workers", "1", "--threads", "4", "--access-logfile", "-", "run:app"]
