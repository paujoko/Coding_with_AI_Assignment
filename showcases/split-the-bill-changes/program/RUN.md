# Run it

From the project folder, with Python 3.12 and without Docker:

```
python -m fairshare
```

Checked by code: the smoke run of this program started and exited cleanly.

Then open http://127.0.0.1:8000/ in the browser.

Port 8000 was in use by another program at the check. The program then takes the next free port (up to 8009) and prints the address to open; use that address, not 8000.

Stop: Ctrl+C

Start scripts and Docker: see DEPLOY.md.
