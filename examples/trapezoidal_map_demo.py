"""Trapezoidal-map example.

Run from the repository root:
    python examples/trapezoidal_map_demo.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from geomds import Rect, Segment, TrapezoidalMap


segments = [
    Segment((0, 1), (10, 2), label="rising"),
    Segment((0, 4), (10, 3), label="falling"),
]
trapezoids = TrapezoidalMap(segments, Rect(0, 0, 10, 5))

for query in [(2, 0.5), (5, 2.5), (8, 4.5)]:
    cell = trapezoids.locate(query)
    print(query, "->", None if cell is None else cell.label)

print("Number of cells:", len(trapezoids.all_cells()))
