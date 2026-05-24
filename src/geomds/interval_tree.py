"""Centered interval tree for interval stabbing and overlap queries."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional, Sequence, Union

from .primitives import Interval


@dataclass(slots=True)
class _IntervalNode:
    center: float
    intervals: list[Interval]
    by_low: list[Interval]
    by_high_desc: list[Interval]
    left: Optional["_IntervalNode"] = None
    right: Optional["_IntervalNode"] = None


class IntervalTree:
    """Static centered interval tree.

    ``stabbing_query(x)`` returns every interval containing x.
    ``overlap_query(interval)`` returns every interval intersecting the query.
    """

    def __init__(self, intervals: Iterable[Union[Interval, Sequence[float]]]):
        items = [Interval.from_any(i) for i in intervals]
        self.size = len(items)
        self.root = self._build(items)

    def _build(self, intervals: list[Interval]) -> Optional[_IntervalNode]:
        if not intervals:
            return None
        endpoints = sorted([v for interval in intervals for v in (interval.low, interval.high)])
        center = endpoints[len(endpoints) // 2]
        left: list[Interval] = []
        right: list[Interval] = []
        overlap: list[Interval] = []
        for interval in intervals:
            if interval.high < center:
                left.append(interval)
            elif interval.low > center:
                right.append(interval)
            else:
                overlap.append(interval)
        return _IntervalNode(
            center=center,
            intervals=overlap,
            by_low=sorted(overlap, key=lambda i: i.low),
            by_high_desc=sorted(overlap, key=lambda i: i.high, reverse=True),
            left=self._build(left),
            right=self._build(right),
        )

    def stabbing_query(self, x: float) -> list[Interval]:
        result: list[Interval] = []

        def search(node: Optional[_IntervalNode]) -> None:
            if node is None:
                return
            if x < node.center:
                for interval in node.by_low:
                    if interval.low <= x:
                        if interval.high >= x:
                            result.append(interval)
                    else:
                        break
                search(node.left)
            elif x > node.center:
                for interval in node.by_high_desc:
                    if interval.high >= x:
                        if interval.low <= x:
                            result.append(interval)
                    else:
                        break
                search(node.right)
            else:
                result.extend(node.intervals)

        search(self.root)
        return result

    def overlap_query(self, query: Union[Interval, Sequence[float]]) -> list[Interval]:
        q = Interval.from_any(query)
        result: list[Interval] = []

        def search(node: Optional[_IntervalNode]) -> None:
            if node is None:
                return
            if q.high < node.center:
                for interval in node.by_low:
                    if interval.low <= q.high:
                        if interval.high >= q.low:
                            result.append(interval)
                    else:
                        break
                search(node.left)
            elif q.low > node.center:
                for interval in node.by_high_desc:
                    if interval.high >= q.low:
                        if interval.low <= q.high:
                            result.append(interval)
                    else:
                        break
                search(node.right)
            else:
                result.extend(node.intervals)
                search(node.left)
                search(node.right)

        search(self.root)
        return result
