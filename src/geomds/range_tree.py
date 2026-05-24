"""Static 2D range tree for orthogonal rectangle queries."""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from typing import Iterable, Optional, Sequence, Union

from .primitives import Point, Rect, normalize_points


@dataclass(slots=True)
class _RangeNode:
    point: Point
    min_x: float
    max_x: float
    points_by_y: list[tuple[float, float, Point]]
    left: Optional["_RangeNode"] = None
    right: Optional["_RangeNode"] = None


class RangeTree2D:
    """Static 2D range tree.

    Each node stores its subtree sorted by y-coordinate. Querying a rectangle
    descends only where necessary; subtrees fully covered by the x-range are
    reported using binary search on the stored y-list.
    """

    def __init__(self, points: Iterable[Union[Point, Sequence[float]]]):
        pts = sorted(normalize_points(points), key=lambda p: (p.x, p.y))
        self.size = len(pts)
        self.root = self._build(pts)

    def _build(self, points: list[Point]) -> Optional[_RangeNode]:
        if not points:
            return None
        mid = len(points) // 2
        point = points[mid]
        left = self._build(points[:mid])
        right = self._build(points[mid + 1 :])
        xs = [point.x]
        subtree_points = [point]
        for child in (left, right):
            if child is not None:
                xs.extend([child.min_x, child.max_x])
                subtree_points.extend(item[2] for item in child.points_by_y)
        points_by_y = sorted((p.y, p.x, p) for p in subtree_points)
        return _RangeNode(point=point, min_x=min(xs), max_x=max(xs), points_by_y=points_by_y, left=left, right=right)

    def range_query(self, rect: Union[Rect, Sequence[float]]) -> list[Point]:
        query_rect = Rect.from_any(rect)
        result: list[Point] = []

        def report_by_y(node: _RangeNode) -> None:
            lo = bisect_left(node.points_by_y, (query_rect.ymin, float("-inf")))
            hi = bisect_right(node.points_by_y, (query_rect.ymax, float("inf")))
            result.extend(point for _, _, point in node.points_by_y[lo:hi])

        def search(node: Optional[_RangeNode]) -> None:
            if node is None:
                return
            if node.max_x < query_rect.xmin or node.min_x > query_rect.xmax:
                return
            if query_rect.xmin <= node.min_x and node.max_x <= query_rect.xmax:
                report_by_y(node)
                return
            if query_rect.contains(node.point):
                result.append(node.point)
            search(node.left)
            search(node.right)

        search(self.root)
        return result
