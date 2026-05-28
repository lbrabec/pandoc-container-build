#!/bin/bash
# fetch-ghc.sh - Download GHC source and Hadrian bootstrap dependencies
set -euo pipefail

GHC_VERSION="9.6.7"
HADRIAN_PLAN="plan-bootstrap-9_6_6.json"

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SOURCES_DIR="${SCRIPT_DIR}/sources/ghc"

echo "=== Fetching GHC ${GHC_VERSION} source ==="
mkdir -p "${SOURCES_DIR}"

if [[ -f "${SOURCES_DIR}/ghc-${GHC_VERSION}-src.tar.xz" ]]; then
    echo ">>> GHC ${GHC_VERSION} source already exists, skipping..."
else
    echo ">>> Downloading GHC ${GHC_VERSION} source..."
    curl -L --progress-bar \
        "https://downloads.haskell.org/~ghc/${GHC_VERSION}/ghc-${GHC_VERSION}-src.tar.xz" \
        -o "${SOURCES_DIR}/ghc-${GHC_VERSION}-src.tar.xz"
fi

# Generate Hadrian bootstrap sources tarball from the plan JSON
HADRIAN_TARBALL="${SOURCES_DIR}/hadrian-bootstrap-sources.tar.gz"
if [[ -f "${HADRIAN_TARBALL}" ]]; then
    echo ">>> Hadrian bootstrap sources already exist, skipping..."
else
    echo ">>> Generating Hadrian bootstrap sources from ${HADRIAN_PLAN}..."
    TEMP_DIR=$(mktemp -d)
    trap "rm -rf ${TEMP_DIR}" EXIT

    # Extract just the bootstrap directory from GHC source
    tar xf "${SOURCES_DIR}/ghc-${GHC_VERSION}-src.tar.xz" \
        -C "${TEMP_DIR}" \
        "ghc-${GHC_VERSION}/hadrian/bootstrap/"

    PLAN="${TEMP_DIR}/ghc-${GHC_VERSION}/hadrian/bootstrap/${HADRIAN_PLAN}"

    # Download dependencies listed in the plan
    python3 "${SCRIPT_DIR}/download_hadrian_bootstrap_deps.py" \
        "${PLAN}" "${TEMP_DIR}/bootstrap-sources"

    # Copy the plan into the sources directory
    cp "${PLAN}" "${TEMP_DIR}/bootstrap-sources/plan-bootstrap.json"

    # Create tarball matching the format bootstrap.py expects
    tar -czf "${HADRIAN_TARBALL}" -C "${TEMP_DIR}/bootstrap-sources" .
fi

echo ""
echo "=== GHC source ready ==="
ls -lh "${SOURCES_DIR}/"
