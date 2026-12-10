"""Container entry point.

The app normally listens on 127.0.0.1 only. Inside a container that address cannot be
reached through a published port, so here the host is set to 0.0.0.0. The port is still
bound exclusively (the server never shares a port). Publish it on the host's loopback
only: docker run -p 127.0.0.1:8000:8000 ...
"""
import sys

from courtbooking import app

app._HOST = "0.0.0.0"

if __name__ == "__main__":
    sys.exit(app.App().main(sys.argv[1:]))
