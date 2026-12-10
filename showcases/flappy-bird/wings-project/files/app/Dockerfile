FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# The server only reads packaged assets; there is no database or writable data.
COPY flappy ./flappy

EXPOSE 8000

# Bind all interfaces inside the container so the published port works.
ENTRYPOINT ["python", "-m", "flappy"]
CMD ["--host", "0.0.0.0", "--port", "8000"]
