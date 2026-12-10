# Deploying Fairshare

Fairshare is a small web app for one friend group. It needs only Python 3.12 or newer, with no extra packages.

## Run without Docker

1. macOS / Linux: `./run.sh` (run `chmod +x run.sh` once if needed).
   Windows PowerShell: `./run.ps1`
2. Open the address the program prints (`Running at http://127.0.0.1:...`). Usually this is http://127.0.0.1:8000/.
3. Stop with Ctrl+C.

## Run with Docker

1. Build: `docker build -t fairshare .`
2. Run: `docker run --rm --network host -v fairshare-data:/data fairshare`
3. Open the address the program prints and stop with Ctrl+C.

The server listens on 127.0.0.1 only, so a published port (`-p`) cannot reach it. Use `--network host`, which works on Linux. On macOS and Windows, use the start scripts instead.

## Port

The default port is 8000. The server never shares a port. If 8000 is taken, it moves to the next free one of ten (8000 to 8009) and prints the address to open. If all ten are taken, it stops with the message `Ports 8000 to 8009 are in use`.

A port given with `--port` is used exactly: if it is taken, the program stops with a message `Port N is in use` and does not move to another. With the start scripts, set the `PORT` environment variable for the same effect (for example `PORT=9000 ./run.sh`). Without `PORT` the scripts leave the choice to the program.

## Where the data lives

- Start scripts: `fairshare_data.json` in the project folder. Set `FAIRSHARE_DATA` to use another file.
- Docker: `/data/fairshare_data.json` inside the `fairshare-data` volume, so the data survives container restarts.

To back up, copy the JSON file.

## Quick check

`python -m fairshare --check` starts the server on a free port, requests the main page and exits.
