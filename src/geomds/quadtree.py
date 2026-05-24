"""Point quadtree with bucketed leaves and rectangular range queries."""

from __future__ import annotations

from dataclasses import dataclass, field
from math import inf
from typing import Iterable, Optional, Sequence, Union

from .primitives import Point, Rect, normalize_points


@dataclass(slots=True)
class _QuadNode:
    boundary: Rect
    capacity: int
    depth: int
    max_depth: int
    points: list[Point] = field(default_factory=list)
    children: Optional[tuple["_QuadNode", "_QuadNode", "_QuadNode", "_QuadNode"]] = None

    @property
    def divided(self) -> bool:
        return self.children is not None

    def subdivide(self) -> None:
        if self.children is not None:
            return
        self.children = tuple(
            _QuadNode(rect, self.capacity, self.depth + 1, self.max_depth)
            for rect in self.boundary.subdivide()
        )  # type: ignore[assignment]


class QuadTree:
    """Bucket quadtree for 2D points."""

    def __init__(
        self,
        boundary: Union[Rect, Sequence[float]],
        points: Iterable[Union[Point, Sequence[float]]] = (),
        *,
        capacity: int = 8,
        max_depth: int = 20,
    ) -> None:
        if capacity < 1:
            raise ValueError("capacity must be at least one.")
        self.root = _QuadNode(Rect.from_any(boundary), capacity, 0, max_depth)
        self.size = 0
        for point in points:
            self.insert(point)

    def insert(self, point: Union[Point, Sequence[float]]) -> bool:
        p = Point.from_any(point)
        inserted = self._insert(self.root, p)
        if inserted:
            self.size += 1
        return inserted

    def _insert(self, node: _QuadNode, point: Point) -> bool:
        if not node.boundary.contains(point):
            return False
        if not node.divided and (len(node.points) < node.capacity or node.depth >= node.max_depth):
            node.points.append(point)
            return True
        if not node.divided:
            old_points = node.points
            node.points = []
            node.subdivide()
            for old in old_points:
                self._insert_into_child_or_bucket(node, old)
        return self._insert_into_child_or_bucket(node, point)

    def _insert_into_child_or_bucket(self, node: _QuadNode, point: Point) -> bool:
        assert node.children is not None
        for child in node.children:
            if child.boundary.contains(point):
                return self._insert(child, point)
        node.points.append(point)
        return True

    def range_query(self, rect: Union[Rect, Sequence[float]]) -> list[Point]:
        r = Rect.from_any(rect)
        result: list[Point] = []

        def search(node: _QuadNode) -> None:
            if not node.boundary.intersects(r):
                return
            result.extend(p for p in node.points if r.contains(p))
            if node.children is not None:
                for child in node.children:
                    search(child)

        search(self.root)
        return result

    def nearest(self, query: Union[Point, Sequence[float]]) -> Optional[Point]:
        q = Point.from_any(query)
        best: Optional[Point] = None
        best_dist2 = inf

        def rect_distance2(rect: Rect) -> float:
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

        def search(node: _QuadNode) -> None:
            nonlocal best, best_dist2
            if rect_distance2(node.boundary) > best_dist2:
                return
            for point in node.points:
                dx = q.x - point.x
                dy = q.y - point.y
                dist2 = dx * dx + dy * dy
                if dist2 < best_dist2:
                    best_dist2 = dist2
                    best = point
            if node.children is not None:
                children = sorted(node.children, key=lambda child: rect_distance2(child.boundary))
                for child in children:
                    search(child)

        search(self.root)
        return best
