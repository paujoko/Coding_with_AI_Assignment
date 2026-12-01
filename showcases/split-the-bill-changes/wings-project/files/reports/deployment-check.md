# Deployment check

- Smoke run `python -m fairshare --check`: started and exited cleanly.
- Static checks: Dockerfile and scripts copy and start only what exists.
- Port 8000 was in use by another program at the check. The program then takes the next free port (up to 8009) and prints the address to open; use that address, not 8000.
- Docker itself was not run; build the image with the commands in DEPLOY.md.