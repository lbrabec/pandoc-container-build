#!/usr/bin/env python3
"""Patch hadrian bootstrap sources tarball so builtin package versions
match the actual bootstrap GHC.

Wrapper around fix_builtin_versions.py that handles the tarball
extract/repack cycle.
"""

import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile


def get_installed_versions(ghc_pkg: str) -> dict[str, str]:
    """Query ghc-pkg for all installed package versions."""
    output = subprocess.check_output(
        [ghc_pkg, "list", "--simple-output"], text=True
    )
    versions = {}
    for entry in output.split():
        match = re.match(r"^(.+)-(\d[\d.]*)$", entry)
        if match:
            versions[match.group(1)] = match.group(2)
    return versions


def main() -> None:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <bootstrap-sources.tar.gz> <ghc-pkg>")
        sys.exit(1)

    tarball_path = sys.argv[1]
    ghc_pkg = sys.argv[2]

    installed = get_installed_versions(ghc_pkg)

    with tempfile.TemporaryDirectory() as tmpdir:
        with tarfile.open(tarball_path, "r:gz") as tar:
            tar.extractall(tmpdir)

        plan_path = os.path.join(tmpdir, "plan-bootstrap.json")
        with open(plan_path) as f:
            plan = json.load(f)

        patched = 0
        for entry in plan.get("builtin", []):
            pkg = entry["package"]
            plan_ver = entry["version"]
            actual_ver = installed.get(pkg)
            if actual_ver and actual_ver != plan_ver:
                print(f"  Patching builtin {pkg}: {plan_ver} -> {actual_ver}")
                entry["version"] = actual_ver
                patched += 1

        if patched:
            with open(plan_path, "w") as f:
                json.dump(plan, f, indent=2)

            with tarfile.open(tarball_path, "w:gz") as tar:
                for item in os.listdir(tmpdir):
                    tar.add(os.path.join(tmpdir, item), arcname=item)

            print(f"Patched {patched} builtin version(s) in {tarball_path}")
        else:
            print("All builtin versions match, no patching needed.")


if __name__ == "__main__":
    main()
