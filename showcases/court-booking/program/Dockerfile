FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY courtbooking/ ./courtbooking/
COPY docker_entry.py ./docker_entry.py

# The SQLite file lives here; mount a volume on it to keep the data.
VOLUME ["/data"]

EXPOSE 8000

# Fixed port inside the container; publish it with -p. Extra arguments (for example
# --admin-user and --admin-password) can be appended to `docker run`.
ENTRYPOINT ["python", "docker_entry.py", "--port", "8000", "--db", "/data/courtbooking.db"]
