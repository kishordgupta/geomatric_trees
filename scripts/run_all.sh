#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python -m pytest
python examples/basic_usage.py
python examples/trapezoidal_map_demo.py
python benchmarks/benchmark_all.py --sizes 200 1000 --queries 100 --output benchmarks/results.json
python benchmarks/time_consumption_analysis.py --input benchmarks/results.json --output benchmarks/time_consumption_analysis.md
