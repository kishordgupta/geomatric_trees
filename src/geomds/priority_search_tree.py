"""Priority-search-tree style structure for three-sided 2D queries."""

from __future__ import annotations

from dataclasses import dataclass
from math import inf
from typing import Iterable, Optional, Sequence, Union

from .primitives import Point, Rect, normalize_points


@dataclass(slots=True)
class _PSTNode:
    point: Point
    split_x: float
    min_x: float
    max_x: float
    min_y: float
    left: Optional["_PSTNode"] = None
    right: Optional["_PSTNode"] = None


class PrioritySearchTree:
    """Priority search tree for 3-sided orthogonal queries.

    This implementation stores the lowest-y point at each node, giving a heap
    property on y and a binary-search partition on x. It supports queries of
    the form ``xmin <= x <= xmax`` and ``y <= ymax``.
    """

    def __init__(self, points: Iterable[Union[Point, Sequence[float]]]):
        pts = normalize_points(points)
        self.size = len(pts)
        self.root = self._build(pts)

    def _build(self, points: list[Point]) -> Optional[_PSTNode]:
        if not points:
            return None
        min_index = min(range(len(points)), key=lambda i: (points[i].y, points[i].x))
        root_point = points.pop(min_index)
        if not points:
            return _PSTNode(root_point, root_point.x, root_point.x, root_point.x, root_point.y)

        points.sort(key=lambda p: (p.x, p.y))
        mid = len(points) // 2
        left_points = points[:mid]
        right_points = points[mid:]
        split_x = right_points[0].x if right_points else left_points[-1].x
        left = self._build(left_points)
        right = self._build(right_points)

        xs = [root_point.x]
        ys = [root_point.y]
        for child in (left, right):
            if child is not None:
                xs.extend([child.min_x, child.max_x])
                ys.append(child.min_y)
        return _PSTNode(root_point, split_x, min(xs), max(xs), min(ys), left, right)

    def three_sided_query(self, xmin: float, xmax: float, ymax: float) -> list[Point]:
        """Return points with xmin <= x <= xmax and y <= ymax."""

        result: list[Point] = []

        def search(node: Optional[_PSTNode]) -> None:
            if node is None:
                return
            if node.max_x < xmin or node.min_x > xmax or node.min_y > ymax:
                return
            p = node.point
            if xmin <= p.x <= xmax and p.y <= ymax:
                result.append(p)
            search(node.left)
            search(node.right)

        search(self.root)
        return result

    def range_query(self, rect: Union[Rect, Sequence[float]]) -> list[Point]:
        """Return points in a full rectangle.

        The priority property can prune by y upper bound; the lower y bound is
        checked during reporting.
        """

        r = Rect.from_any(rect)
        return [p for p in self.three_sided_query(r.xmin, r.xmax, r.ymax) if p.y >= r.ymin]

    def validate_heap_property(self) -> bool:
        def walk(node: Optional[_PSTNode]) -> float:
            if node is None:
                return inf
            left_min = walk(node.left)
            right_min = walk(node.right)
            if node.point.y > min(left_min, right_min):
                raise ValueError("Priority-search-tree heap property is violated.")
            return min(node.point.y, left_min, right_min)

        walk(self.root)
        return True
