"""Bundled N.O.I.R. desktop API sidecar entry point."""
from __future__ import annotations

import argparse
import logging
import uvicorn

from noir.api.app import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="N.O.I.R. local backend sidecar")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    uvicorn.run(create_app(), host=args.host, port=args.port, log_level="info", access_log=False)


if __name__ == "__main__":
    main()
