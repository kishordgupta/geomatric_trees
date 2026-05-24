"""Basic usage examples for geomds.

Run from the repository root:
    python examples/basic_usage.py
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from geomds import (
    DCEL,
    Interval,
    IntervalTree,
    KDTree,
    Point,
    PolygonPointLocator,
    PrioritySearchTree,
    QuadTree,
    RangeTree2D,
    Rect,
    SegmentTree,
)


points = [Point(0.1, 0.2), Point(0.4, 0.4), Point(0.8, 0.7), Point(0.9, 0.1)]
window = Rect(0.0, 0.0, 0.5, 0.5)

print("KD-tree range query:", KDTree(points).range_query(window))
print("Range-tree query:", RangeTree2D(points).range_query(window))
print("Priority-search-tree 3-sided query:", PrioritySearchTree(points).three_sided_query(0.0, 0.9, 0.4))

quadtree = QuadTree(Rect(0, 0, 1, 1), points, capacity=2)
print("Quadtree nearest to (1, 0):", quadtree.nearest((1, 0)))

intervals = [Interval(0, 4, "a"), Interval(2, 8, "b"), Interval(10, 12, "c")]
print("Interval-tree stabbing at 3:", [i.label for i in IntervalTree(intervals).stabbing_query(3)])
print("Segment-tree stabbing at 3:", [i.label for i in SegmentTree(intervals).stabbing_query(3)])

polygon = [(0, 0), (3, 0), (3, 2), (0, 2)]
dcel = DCEL.from_polygon(polygon)
print("DCEL valid:", dcel.validate(), "area:", dcel.face_area("interior"))

locator = PolygonPointLocator({"room": polygon})
print("Point location for (1, 1):", locator.locate((1, 1)))
