"""Entry point for `python -m courtbooking`.

Implements: App.main (Server start-up sequence).
Trace: REQ-001, REQ-004
"""
import sys

from .app import App

if __name__ == "__main__":
    sys.exit(App().main(sys.argv[1:]))
