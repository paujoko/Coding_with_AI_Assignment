# Deploying Flappy Bird

A local, read-only web server built on the Python standard library. The browser loads the game page and all gameplay runs client-side.

## Run without Docker

Requires Python 3.12 or newer.

From this project folder on macOS or Linux:

```sh
bash run.sh
```

On Windows PowerShell:

```powershell
powershell -ExecutionPolicy Bypass -File .\run.ps1
```

Or start it directly:

```sh
python -m flappy
```

Open <http://127.0.0.1:8000/> in a browser. Press `Ctrl+C` to stop.

## Run with Docker

Build the image:

```sh
docker build -t flappy .
```

Run it and publish the container port to localhost:

```sh
docker run --rm -p 127.0.0.1:8000:8000 flappy
```

Open <http://127.0.0.1:8000/>. Press `Ctrl+C` in the terminal to stop the container; `docker stop` also works from another terminal.

To use a different local port, publish it to container port 8000, for example `-p 127.0.0.1:8080:8000`, then open <http://127.0.0.1:8080/>.

## Data

There is no database and nothing is written. The packaged `flappy/static` files are read-only inside the image at `/app/flappy/static`; the score lives only in browser memory for the current game.
