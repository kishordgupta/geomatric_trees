"""Create a short Markdown time-consumption analysis from benchmark JSON.

Run after benchmark_all.py:
    python benchmarks/time_consumption_analysis.py \
        --input benchmarks/results.json \
        --output benchmarks/time_consumption_analysis.md
"""

from __future__ import annotations

import argparse
import json
from collections import defaultdict
from pathlib import Path

COMPLEXITIES = {
    "DCEL": "Build O(n); traversal/face boundary query O(k).",
    "KDTree": "Build O(n log n); 2D range query commonly O(sqrt(n) + k), worst case O(n).",
    "RangeTree2D": "Build O(n log n); query O(log² n + k) in the static model.",
    "PolygonPointLocator": "Baseline point location O(faces × vertices), with bounding-box pruning.",
    "TrapezoidalMap": "This deterministic vertical decomposition builds slabs from endpoints; query O(log s + a) here, where a is active segments in the slab.",
    "IntervalTree": "Build O(n log n); stabbing query O(log n + k).",
    "PrioritySearchTree": "Build O(n log n); 3-sided query expected O(log n + k) for the classical structure; this teaching version also uses subtree pruning.",
    "SegmentTree": "Build/storage O(n log n); point stabbing query O(log n + k).",
    "QuadTree": "Build depends on distribution; range query prunes by cells and is output-sensitive for clustered data.",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", type=Path, default=Path("benchmarks/results.json"))
    parser.add_argument("--output", type=Path, default=Path("benchmarks/time_consumption_analysis.md"))
    args = parser.parse_args()

    payload = json.loads(args.input.read_text(encoding="utf-8"))
    records = payload["records"]
    by_structure: dict[str, list[dict[str, object]]] = defaultdict(list)
    for record in records:
        by_structure[str(record["structure"])].append(record)

    lines: list[str] = []
    lines.append("# Time Consumption Analysis")
    lines.append("")
    lines.append(f"Benchmark seed: `{payload.get('seed')}`. Query count per run: `{payload.get('query_count')}`.")
    lines.append("")
    lines.append("The timings are implementation and machine dependent. Use the growth trend, not a single number, when comparing structures.")
    lines.append("")

    for structure in sorted(by_structure):
        lines.append(f"## {structure}")
        lines.append("")
        lines.append(COMPLEXITIES.get(structure, "Complexity note not listed."))
        lines.append("")
        lines.append("| n | build ms | average query μs | reported items |")
        lines.append("|---:|---:|---:|---:|")
        for r in sorted(by_structure[structure], key=lambda item: int(item["n"])):
            lines.append(
                f"| {int(r['n'])} | {float(r['build_seconds']) * 1000:.3f} | "
                f"{float(r['avg_query_microseconds']):.3f} | {int(r['reported_items'])} |"
            )
        lines.append("")

    args.output.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
