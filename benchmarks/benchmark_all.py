"""Benchmark the geometric data structures.

The goal is not to produce machine-independent constants. It gives a repeatable
way to compare growth trends and to estimate build/query time for the included
implementations.

Run:
    python benchmarks/benchmark_all.py --output benchmarks/results.json
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
import sys
from pathlib import Path
from time import perf_counter
from typing import Callable, Iterable

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from geomds import (  # noqa: E402
    DCEL,
    Interval,
    IntervalTree,
    KDTree,
    Point,
    PrioritySearchTree,
    QuadTree,
    RangeTree2D,
    Rect,
    Segment,
    SegmentTree,
    TrapezoidalMap,
)


def timed(call: Callable[[], object], repeats: int = 1) -> tuple[float, object]:
    values: list[float] = []
    last = None
    for _ in range(repeats):
        start = perf_counter()
        last = call()
        values.append(perf_counter() - start)
    return statistics.median(values), last


def random_points(n: int, rng: random.Random) -> list[Point]:
    return [Point(rng.random(), rng.random()) for _ in range(n)]


def random_rectangles(count: int, rng: random.Random, width: float = 0.1, height: float = 0.1) -> list[Rect]:
    rects: list[Rect] = []
    for _ in range(count):
        x = rng.random() * (1.0 - width)
        y = rng.random() * (1.0 - height)
        rects.append(Rect(x, y, x + width, y + height))
    return rects


def random_intervals(n: int, rng: random.Random) -> list[Interval]:
    intervals: list[Interval] = []
    for i in range(n):
        a = rng.random()
        b = min(1.0, a + rng.random() * 0.15)
        intervals.append(Interval(a, b, i))
    return intervals


def horizontal_segments(n: int) -> list[Segment]:
    # Horizontal segments are non-crossing and keep trapezoidal-map validation simple.
    return [Segment((0.0, (i + 1) / (n + 1)), (1.0, (i + 1) / (n + 1)), label=i) for i in range(n)]


def polygon_on_circle(n: int) -> list[Point]:
    return [Point(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]


def consume(items: Iterable[object]) -> int:
    return sum(1 for _ in items)


def bench_points(n: int, query_count: int, rng: random.Random) -> list[dict[str, object]]:
    points = random_points(n, rng)
    rects = random_rectangles(query_count, rng)
    records: list[dict[str, object]] = []

    structures = [
        ("KDTree", lambda: KDTree(points), lambda tree: sum(len(tree.range_query(r)) for r in rects)),
        ("RangeTree2D", lambda: RangeTree2D(points), lambda tree: sum(len(tree.range_query(r)) for r in rects)),
        ("QuadTree", lambda: QuadTree(Rect(0, 0, 1, 1), points, capacity=8), lambda tree: sum(len(tree.range_query(r)) for r in rects)),
        (
            "PrioritySearchTree",
            lambda: PrioritySearchTree(points),
            lambda tree: sum(len(tree.three_sided_query(r.xmin, r.xmax, r.ymax)) for r in rects),
        ),
    ]

    for name, build, query in structures:
        build_seconds, structure = timed(build)
        query_seconds, result_count = timed(lambda s=structure: query(s))
        records.append(
            {
                "structure": name,
                "n": n,
                "operation": "build+range_queries",
                "build_seconds": build_seconds,
                "query_seconds_total": query_seconds,
                "query_count": query_count,
                "avg_query_microseconds": (query_seconds / query_count) * 1_000_000,
                "reported_items": result_count,
            }
        )
    return records


def bench_intervals(n: int, query_count: int, rng: random.Random) -> list[dict[str, object]]:
    intervals = random_intervals(n, rng)
    queries = [rng.random() for _ in range(query_count)]
    records: list[dict[str, object]] = []
    structures = [
        ("IntervalTree", lambda: IntervalTree(intervals), lambda tree: sum(len(tree.stabbing_query(x)) for x in queries)),
        ("SegmentTree", lambda: SegmentTree(intervals), lambda tree: sum(len(tree.stabbing_query(x)) for x in queries)),
    ]
    for name, build, query in structures:
        build_seconds, structure = timed(build)
        query_seconds, result_count = timed(lambda s=structure: query(s))
        records.append(
            {
                "structure": name,
                "n": n,
                "operation": "build+stabbing_queries",
                "build_seconds": build_seconds,
                "query_seconds_total": query_seconds,
                "query_count": query_count,
                "avg_query_microseconds": (query_seconds / query_count) * 1_000_000,
                "reported_items": result_count,
            }
        )
    return records


def bench_trapezoids(n: int, query_count: int, rng: random.Random) -> dict[str, object]:
    segments = horizontal_segments(max(1, min(n, 600)))
    queries = [Point(rng.random(), rng.random()) for _ in range(query_count)]
    build_seconds, tm = timed(lambda: TrapezoidalMap(segments, Rect(0, 0, 1, 1)))
    query_seconds, result_count = timed(lambda: consume(tm.locate(q) for q in queries))
    return {
        "structure": "TrapezoidalMap",
        "n": len(segments),
        "operation": "build+point_location_queries",
        "build_seconds": build_seconds,
        "query_seconds_total": query_seconds,
        "query_count": query_count,
        "avg_query_microseconds": (query_seconds / query_count) * 1_000_000,
        "reported_items": result_count,
    }


def bench_dcel(n: int) -> dict[str, object]:
    vertices = polygon_on_circle(max(3, n))
    build_seconds, dcel = timed(lambda: DCEL.from_polygon(vertices))
    query_seconds, _ = timed(lambda: (dcel.validate(), dcel.face_area("interior")))
    return {
        "structure": "DCEL",
        "n": len(vertices),
        "operation": "build+validate+area",
        "build_seconds": build_seconds,
        "query_seconds_total": query_seconds,
        "query_count": 1,
        "avg_query_microseconds": query_seconds * 1_000_000,
        "reported_items": len(dcel.half_edges),
    }


def print_table(records: list[dict[str, object]]) -> None:
    header = f"{'structure':<20} {'n':>7} {'build ms':>12} {'avg query us':>14} {'reported':>10}"
    print(header)
    print("-" * len(header))
    for r in records:
        print(
            f"{str(r['structure']):<20} {int(r['n']):>7} "
            f"{float(r['build_seconds']) * 1000:>12.3f} "
            f"{float(r['avg_query_microseconds']):>14.3f} "
            f"{int(r['reported_items']):>10}"
        )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", nargs="+", type=int, default=[200, 1000, 3000])
    parser.add_argument("--queries", type=int, default=250)
    parser.add_argument("--seed", type=int, default=2026)
    parser.add_argument("--output", type=Path, default=ROOT / "benchmarks" / "results.json")
    args = parser.parse_args()

    rng = random.Random(args.seed)
    records: list[dict[str, object]] = []
    for n in args.sizes:
        records.extend(bench_points(n, args.queries, rng))
        records.extend(bench_intervals(n, args.queries, rng))
        records.append(bench_trapezoids(n, args.queries, rng))
        records.append(bench_dcel(n))

    args.output.parent.mkdir(parents=True, exist_ok=True)
    payload = {"seed": args.seed, "query_count": args.queries, "records": records}
    args.output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print_table(records)
    print(f"\nWrote {args.output}")


if __name__ == "__main__":
    main()
