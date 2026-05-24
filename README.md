# Geometric Data Structures and Queries

Pure-Python educational implementations for the geometric data-structure topics listed in Iowa State's COMS 4180/5180 computational geometry notes page: DCEL, kd-trees, range trees, point location, trapezoidal maps, interval trees, priority search trees, segment trees, and quadtrees.

The code is designed for reading, testing, and benchmarking. It is not a replacement for a production computational-geometry library with exact arithmetic.

## Repository layout

```text
src/geomds/                  package source
  primitives.py              Point, Rect, Interval, Segment, predicates
  dcel.py                    doubly-connected edge list for a simple polygon
  kd_tree.py                 balanced 2D kd-tree
  range_tree.py              static 2D range tree
  point_location.py          polygon face point locator
  trapezoidal_map.py         deterministic vertical decomposition
  interval_tree.py           centered interval tree
  priority_search_tree.py    three-sided range query structure
  segment_tree.py            interval stabbing segment tree
  quadtree.py                bucket point quadtree

tests/                       pytest test suite
examples/                    runnable usage examples
benchmarks/                  benchmark and timing-analysis scripts
docs/                        complexity notes and design notes
```

## Setup

Use Python 3.10 or newer.

```bash
cd geometric_data_structures_repo
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python -m pip install -e . pytest
```

The package itself uses only the Python standard library. `pytest` is only needed for tests.

## Run tests

```bash
python -m pytest
```

## Run examples

```bash
python examples/basic_usage.py
python examples/trapezoidal_map_demo.py
```

## Run benchmarks

```bash
python benchmarks/benchmark_all.py --output benchmarks/results.json
python benchmarks/time_consumption_analysis.py \
  --input benchmarks/results.json \
  --output benchmarks/time_consumption_analysis.md
```

You can change input sizes and query count:

```bash
python benchmarks/benchmark_all.py --sizes 200 1000 5000 --queries 500
```

## Implemented queries

| Topic | Module | Main class | Main query |
|---|---|---|---|
| Doubly-connected edge list | `dcel.py` | `DCEL` | boundary traversal, face area, validation |
| Kd-tree | `kd_tree.py` | `KDTree` | rectangle range query, nearest neighbor |
| Range tree | `range_tree.py` | `RangeTree2D` | 2D orthogonal range query |
| Point location | `point_location.py` | `PolygonPointLocator` | locate point in named simple polygon faces |
| Trapezoidal maps | `trapezoidal_map.py` | `TrapezoidalMap` | locate point in vertical-decomposition cell |
| Interval trees | `interval_tree.py` | `IntervalTree` | interval stabbing, interval overlap |
| Priority search trees | `priority_search_tree.py` | `PrioritySearchTree` | three-sided query `xmin <= x <= xmax`, `y <= ymax` |
| Segment trees | `segment_tree.py` | `SegmentTree` | interval stabbing |
| Quadtrees | `quadtree.py` | `QuadTree` | rectangle range query, nearest neighbor |

## Small example

```python
from geomds import KDTree, Point, Rect

points = [Point(0.1, 0.2), Point(0.4, 0.4), Point(0.8, 0.7)]
tree = KDTree(points)
print(tree.range_query(Rect(0.0, 0.0, 0.5, 0.5)))
```

## Notes and limitations

The implementations use floating-point predicates with a small tolerance. For adversarial input, degenerate arrangements, or legal/industrial CAD use, exact arithmetic and a mature geometry kernel are safer.

The trapezoidal-map module implements a deterministic vertical decomposition over non-crossing, non-vertical segments. It is useful for teaching point location and slab decomposition, but it is not the full randomized incremental trapezoidal-map algorithm.

The point-location module provides a robust polygon-face baseline with bounding-box filtering. It is intentionally straightforward so that it can be compared with the trapezoidal map in examples and benchmarks.

## Reference

Course topic source: https://faculty.sites.iastate.edu/jia/introduction-computational-geometry-coms-41805180
