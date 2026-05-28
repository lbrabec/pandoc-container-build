#!/usr/bin/env python3
"""Download Hadrian bootstrap dependencies from a plan-bootstrap JSON file."""

import argparse
import json
import os
import subprocess
import sys


def download_dependencies(plan_path: str, output_dir: str) -> None:
    """Parse plan-bootstrap JSON and download each dependency from Hackage."""
    with open(plan_path) as f:
        data = json.load(f)

    os.makedirs(output_dir, exist_ok=True)

    for dep in data.get("dependencies", []):
        name = dep["package"]
        version = dep["version"]

        if name == "hadrian":
            continue

        tarball = f"{name}-{version}.tar.gz"
        url = f"https://hackage.haskell.org/package/{name}-{version}/{tarball}"
        dest = os.path.join(output_dir, tarball)

        if os.path.exists(dest):
            print(f"  Skipping {tarball} (already downloaded)")
            continue

        print(f"  Downloading {tarball}...")
        result = subprocess.run(
            ["curl", "-sL", url, "-o", dest],
            check=False,
        )
        if result.returncode != 0:
            print(f"  WARNING: Failed to download {tarball}", file=sys.stderr)
            continue

        # Download revised cabal file if needed
        revision = dep.get("revision")
        if revision is not None:
            cabal_url = (
                f"https://hackage.haskell.org/package/{name}-{version}"
                f"/revision/{revision}.cabal"
            )
            cabal_dest = os.path.join(output_dir, f"{name}.cabal")
            print(f"  Downloading {name}.cabal (revision {revision})...")
            subprocess.run(
                ["curl", "-sL", cabal_url, "-o", cabal_dest],
                check=False,
            )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Download Hadrian bootstrap dependencies"
    )
    parser.add_argument(
        "plan_json",
        help="Path to plan-bootstrap-*.json file",
    )
    parser.add_argument(
        "output_dir",
        help="Directory to store downloaded dependencies",
    )
    args = parser.parse_args()

    if not os.path.isfile(args.plan_json):
        print(f"Error: {args.plan_json} not found", file=sys.stderr)
        sys.exit(1)

    download_dependencies(args.plan_json, args.output_dir)


if __name__ == "__main__":
    main()
