# Deploying the court booking server

The program is one Python 3.12 process (`python -m courtbooking`) with a built-in web server and a SQLite file. It needs no extra packages.

## Run without Docker

1. Install Python 3.12 or newer.
2. In the project folder start it:
   - macOS / Linux: `./run.sh` (once: `chmod +x run.sh`)
   - Windows PowerShell: `.\run.ps1`
3. Open the address printed in the terminal (normally http://127.0.0.1:8000/). Stop with Ctrl+C.

Options can be added after the script name, for example `--port 8080`, `--db other.db`, `--admin-user NAME --admin-password SECRET` (the last two only take effect on a fresh database).

## Run with Docker

1. Build: `docker build -t courtbooking .`
2. Run: `docker run --rm -p 127.0.0.1:8000:8000 -v courtbooking-data:/data courtbooking`
3. Open http://127.0.0.1:8000/ and stop with Ctrl+C.

To choose the first admin login, append `--admin-user NAME --admin-password SECRET` to the `docker run` command (fresh volume only). The club rules (courts, opening hours, the weekly limit of 3 bookings per member per calendar week, the 24-hour cancellation cutoff) are constants in `courtbooking/config.py` and are not changed by the deployment files.

## Port

- Without Docker the default port is 8000. If it is taken, the server moves to the next free one of the ten ports 8000 to 8009 and prints the address to open.
- A port given with `--port` is used exactly. If it is taken, the program stops with a message instead of sharing it.
- In Docker the server always uses port 8000 inside the container. Change the left number of `-p` to use another port on your computer. If that host port is taken, Docker reports an error.

## Where the data lives

- Without Docker: the SQLite file `courtbooking.db` in the project folder (plus `-wal` and `-shm` files while running). Delete it to start fresh.
- With Docker: `/data/courtbooking.db` in the named volume `courtbooking-data`. To use a folder on your computer instead, replace the volume with `-v "$PWD/data:/data"`.

## Security note

A fresh database creates the admin account `admin` / `admin` unless you pass `--admin-user` and `--admin-password`. Change it before real use.

## Quick check

`python -m courtbooking --check --db :memory:` starts the server, requests the main page once and exits. It uses no data file.
