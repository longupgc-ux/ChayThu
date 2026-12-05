#!/bin/sh
set -eu

cd "$(dirname "$0")/.."
python3 -B -m unittest discover -s tests -p 'test_*.py'
node --test tests/forecast.test.cjs
