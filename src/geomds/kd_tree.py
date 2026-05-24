"""Static 2D kd-tree with orthogonal range and nearest-neighbor queries."""

from __future__ import annotations

from dataclasses import dataclass
from math import inf
from typing import Iterable, Optional, Sequence, Union

from .primitives import Point, Rect, normalize_points


@dataclass(slots=True)
class _KDNode:
    point: Point
    axis: int
    bbox: Rect
    left: Optional["_KDNode"] = None
    right: Optional["_KDNode"] = None


class KDTree:
    """Balanced kd-tree for 2D points.

    Build time is O(n log n). Orthogonal range queries are typically close to
    O(sqrt(n) + k) in 2D for balanced input, where k is the output size.
    """

    def __init__(self, points: Iterable[Union[Point, Sequence[float]]]):
        pts = normalize_points(points)
        self.size = len(pts)
        self.root = self._build(pts, depth=0)

    def _build(self, points: list[Point], depth: int) -> Optional[_KDNode]:
        if not points:
            return None
        axis = depth % 2
        points.sort(key=lambda p: (p.x, p.y) if axis == 0 else (p.y, p.x))
        mid = len(points) // 2
        point = points[mid]
        left = self._build(points[:mid], depth + 1)
        right = self._build(points[mid + 1 :], depth + 1)

        xs = [point.x]
        ys = [point.y]
        for child in (left, right):
            if child is not None:
                xs.extend([child.bbox.xmin, child.bbox.xmax])
                ys.extend([child.bbox.ymin, child.bbox.ymax])
        return _KDNode(point=point, axis=axis, bbox=Rect(min(xs), min(ys), max(xs), max(ys)), left=left, right=right)

    def range_query(self, rect: Union[Rect, Sequence[float]]) -> list[Point]:
        """Return all points inside a closed axis-aligned rectangle."""

        query_rect = Rect.from_any(rect)
        result: list[Point] = []

        def search(node: Optional[_KDNode]) -> None:
            if node is None or not node.bbox.intersects(query_rect):
                return
            if query_rect.contains(node.point):
                result.append(node.point)
            search(node.left)
            search(node.right)

        search(self.root)
        return result

    def nearest(self, query: Union[Point, Sequence[float]]) -> Optional[Point]:
        """Return the nearest stored point to ``query``."""

        q = Point.from_any(query)
        best_point: Optional[Point] = None
        best_dist2 = inf

        def bbox_distance2(rect: Rect) -> float:
            dx = 0.0
            if q.x < rect.xmin:
                dx = rect.xmin - q.x
            elif q.x > rect.xmax:
                dx = q.x - rect.xmax
            dy = 0.0
            if q.y < rect.ymin:
                dy = rect.ymin - q.y
            elif q.y > rect.ymax:
                dy = q.y - rect.ymax
            return dx * dx + dy * dy

        def visit(node: Optional[_KDNode]) -> None:
            nonlocal best_point, best_dist2
            if node is None or bbox_distance2(node.bbox) > best_dist2:
                return
            dx = q.x - node.point.x
            dy = q.y - node.point.y
            d2 = dx * dx + dy * dy
            if d2 < best_dist2:
                best_dist2 = d2
                best_point = node.point

            children = [child for child in (node.left, node.right) if child is not None]
            children.sort(key=lambda child: bbox_distance2(child.bbox))
            for child in children:
                visit(child)

        visit(self.root)
        return best_point
