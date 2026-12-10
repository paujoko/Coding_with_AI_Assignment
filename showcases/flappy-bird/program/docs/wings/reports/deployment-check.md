# Deployment check

- Smoke run `python -m flappy --check`: started and exited cleanly.
- Static checks: Dockerfile and scripts copy and start only what exists.
- Docker itself was not run; build the image with the commands in DEPLOY.md.