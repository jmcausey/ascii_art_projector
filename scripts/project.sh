#!/usr/bin/env bash
set -euo pipefail

if [[ ! -s RANDOM ]]; then
    echo "RANDOM is missing or empty. Run the scraper first." >&2
    exit 1
fi

clear
cols=$(tput cols 2>/dev/null || printf '80')
awk -v cols="$cols" '
    { lines[NR] = $0; if (length($0) > widest) widest = length($0) }
    END {
        padding = int((cols - widest) / 2)
        if (padding < 0) padding = 0
        spaces = sprintf("%*s", padding, "")
        for (i = 1; i <= NR; i++) print spaces lines[i]
    }
' RANDOM | pv -qL "${ART_RATE:-30}" | lolcat
