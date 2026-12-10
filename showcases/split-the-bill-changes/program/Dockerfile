FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

# Only the program (code and static web files); no other dependencies are needed.
COPY fairshare ./fairshare

# The data file is kept outside the image, in a volume.
VOLUME /data

# The server listens on 127.0.0.1 only. Without --port it tries port 8000, then the
# next nine, and prints the address it uses. It stops if all ten are taken.
CMD ["python", "-m", "fairshare", "--data", "/data/fairshare_data.json"]
