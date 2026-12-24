#!/bin/bash
set -eu
mkdir -p /app/output
cp /solution/submit.py /app/output/gen.py
python /solution/submit.py
