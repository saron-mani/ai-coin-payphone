#!/usr/bin/env bash
# Launches caller.py inside ai_booth_env while suppressing harmless ALSA/JACK stderr warnings.
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "${SCRIPT_DIR}")"

cd "${PROJECT_DIR}"
source ai_booth_env/bin/activate
python src/caller.py 2> >(grep -v -i 'ALSA\|jack' >&2)
