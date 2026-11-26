"""Read-only Flare discovery and host baseline for performance investigations."""

import argparse
import json
from pathlib import Path
import platform
import sys

import psutil
import requests


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", default="mmskria3")
    parser.add_argument("--port", type=int, default=8081)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = dict(python=sys.version, platform=platform.platform(),
                  cpu_count=psutil.cpu_count(), ram_bytes=psutil.virtual_memory().total,
                  nic={name: dict(speed_mbps=s.speed, up=s.isup)
                       for name, s in psutil.net_if_stats().items()})
    session = requests.Session()
    session.trust_env = False
    for endpoint in ("firmware", "status", "system"):
        try:
            response = session.get(
                f"http://{args.host}:{args.port}/api/v1/devices/flare0/{endpoint}", timeout=5)
            response.raise_for_status()
            result[endpoint] = response.json()
        except (requests.RequestException, ValueError) as error:
            result[endpoint] = dict(error=str(error))
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))
    return int("error" in result["firmware"])


if __name__ == "__main__":
    raise SystemExit(main())
