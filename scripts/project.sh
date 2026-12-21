#!/usr/bin/env bash
set -euo pipefail

if [[ ! -s RANDOM ]]; then
    echo "RANDOM is missing or empty. Run the scraper first." >&2
    exit 1
fi

cat RANDOM | pv -qL "${ART_RATE:-60}" | lolcat
printf '\nArtwork render complete.\n'
