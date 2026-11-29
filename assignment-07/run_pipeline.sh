#!/bin/sh
# AMBUSH! briefing pipeline, one command. See README.md. Options: --no-voice, --install <Unity project>, --reuse-lines <final.md>
cd "$(dirname "$0")" && exec python3 src/pipeline.py "$@"
