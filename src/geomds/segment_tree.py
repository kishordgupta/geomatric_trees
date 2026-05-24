"""Static segment tree for closed intervals and point stabbing queries."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass, field
from typing import Iterable, Optional, Sequence, Union

from .primitives import Interval


@dataclass(slots=True)
class _SegmentNode:
    left_index: int
    right_index: int
    intervals: list[Interval] = field(default_factory=list)
    left: Optional["_SegmentNode"] = None
    right: Optional["_SegmentNode"] = None


class SegmentTree:
    """Segment tree over elementary cells induced by interval endpoints.

    The tree stores closed intervals. Querying a point follows one root-to-leaf
    path and returns all intervals covering that leaf's elementary cell.
    """

    def __init__(self, intervals: Iterable[Union[Interval, Sequence[float]]]):
        self.intervals = [Interval.from_any(i) for i in intervals]
        self.coordinates = sorted({x for interval in self.intervals for x in (interval.low, interval.high)})
        self.leaf_count = max(0, 2 * len(self.coordinates) - 1)
        self.root = self._build(0, self.leaf_count - 1) if self.leaf_count else None
        self.size = len(self.intervals)
        for interval in self.intervals:
            left = self._endpoint_leaf(interval.low)
            right = self._endpoint_leaf(interval.high)
            self._insert(self.root, left, right, interval)

    def _build(self, left: int, right: int) -> _SegmentNode:
        node = _SegmentNode(left, right)
        if left != right:
            mid = (left + right) // 2
            node.left = self._build(left, mid)
            node.right = self._build(mid + 1, right)
        return node

    def _endpoint_leaf(self, x: float) -> int:
        idx = bisect_left(self.coordinates, x)
        if idx >= len(self.coordinates) or self.coordinates[idx] != x:
            raise ValueError("Interval endpoints must be part of the coordinate set.")
        return 2 * idx

    def _point_leaf(self, x: float) -> Optional[int]:
        if not self.coordinates:
            return None
        idx = bisect_left(self.coordinates, x)
        if idx < len(self.coordinates) and self.coordinates[idx] == x:
            return 2 * idx
        right = bisect_right(self.coordinates, x)
        if right == 0 or right == len(self.coordinates):
            return None
        return 2 * (right - 1) + 1

    def _insert(self, node: Optional[_SegmentNode], left: int, right: int, interval: Interval) -> None:
        if node is None or right < node.left_index or node.right_index < left:
            return
        if left <= node.left_index and node.right_index <= right:
            node.intervals.append(interval)
            return
        self._insert(node.left, left, right, interval)
        self._insert(node.right, left, right, interval)

    def stabbing_query(self, x: float) -> list[Interval]:
        leaf = self._point_leaf(float(x))
        if leaf is None or self.root is None:
            return []
        result: list[Interval] = []
        node: Optional[_SegmentNode] = self.root
        while node is not None:
            result.extend(node.intervals)
            if node.left_index == node.right_index:
                break
            if node.left is not None and leaf <= node.left.right_index:
                node = node.left
            else:
                node = node.right
        return result
