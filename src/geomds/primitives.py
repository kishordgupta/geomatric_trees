"""Small geometric primitives used by the data structures.

The code intentionally keeps the primitives light: immutable dataclasses,
closed rectangles/intervals, and exact-enough predicates for educational
floating-point examples.
"""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot, isclose
from typing import Iterable, Iterator, Optional, Sequence, Tuple, Union

Number = Union[int, float]
EPS = 1e-9


@dataclass(frozen=True, order=True)
class Point:
    """A 2D point.

    Most constructors in this package accept either ``Point`` or ``(x, y)``.
    """

    x: float
    y: float

    @staticmethod
    def from_any(value: Union["Point", Sequence[Number]]) -> "Point":
        if isinstance(value, Point):
            return value
        if len(value) != 2:  # type: ignore[arg-type]
            raise ValueError("A point must have exactly two coordinates.")
        return Point(float(value[0]), float(value[1]))  # type: ignore[index]

    def distance_to(self, other: Union["Point", Sequence[Number]]) -> float:
        other = Point.from_any(other)
        return hypot(self.x - other.x, self.y - other.y)

    def as_tuple(self) -> Tuple[float, float]:
        return (self.x, self.y)


@dataclass(frozen=True)
class Rect:
    """Closed axis-aligned rectangle."""

    xmin: float
    ymin: float
    xmax: float
    ymax: float

    def __post_init__(self) -> None:
        if self.xmin > self.xmax or self.ymin > self.ymax:
            raise ValueError("Rectangle minimum coordinates must not exceed maximum coordinates.")

    @staticmethod
    def from_points(points: Iterable[Union[Point, Sequence[Number]]], padding: float = 0.0) -> "Rect":
        pts = [Point.from_any(p) for p in points]
        if not pts:
            raise ValueError("Cannot build a bounding rectangle from no points.")
        return Rect(
            min(p.x for p in pts) - padding,
            min(p.y for p in pts) - padding,
            max(p.x for p in pts) + padding,
            max(p.y for p in pts) + padding,
        )

    @staticmethod
    def from_any(value: Union["Rect", Sequence[Number]]) -> "Rect":
        if isinstance(value, Rect):
            return value
        if len(value) != 4:  # type: ignore[arg-type]
            raise ValueError("A rectangle must be (xmin, ymin, xmax, ymax).")
        return Rect(float(value[0]), float(value[1]), float(value[2]), float(value[3]))  # type: ignore[index]

    @property
    def width(self) -> float:
        return self.xmax - self.xmin

    @property
    def height(self) -> float:
        return self.ymax - self.ymin

    @property
    def area(self) -> float:
        return self.width * self.height

    def contains(self, point: Union[Point, Sequence[Number]], *, eps: float = EPS) -> bool:
        p = Point.from_any(point)
        return (
            self.xmin - eps <= p.x <= self.xmax + eps
            and self.ymin - eps <= p.y <= self.ymax + eps
        )

    def intersects(self, other: Union["Rect", Sequence[Number]], *, eps: float = EPS) -> bool:
        other = Rect.from_any(other)
        return not (
            self.xmax < other.xmin - eps
            or other.xmax < self.xmin - eps
            or self.ymax < other.ymin - eps
            or other.ymax < self.ymin - eps
        )

    def contains_rect(self, other: Union["Rect", Sequence[Number]], *, eps: float = EPS) -> bool:
        other = Rect.from_any(other)
        return (
            self.xmin - eps <= other.xmin
            and other.xmax <= self.xmax + eps
            and self.ymin - eps <= other.ymin
            and other.ymax <= self.ymax + eps
        )

    def subdivide(self) -> Tuple["Rect", "Rect", "Rect", "Rect"]:
        mx = (self.xmin + self.xmax) / 2.0
        my = (self.ymin + self.ymax) / 2.0
        return (
            Rect(self.xmin, self.ymin, mx, my),
            Rect(mx, self.ymin, self.xmax, my),
            Rect(self.xmin, my, mx, self.ymax),
            Rect(mx, my, self.xmax, self.ymax),
        )


@dataclass(frozen=True)
class Interval:
    """Closed 1D interval."""

    low: float
    high: float
    label: object = None

    def __post_init__(self) -> None:
        if self.low > self.high:
            raise ValueError("Interval low endpoint must not exceed high endpoint.")

    @staticmethod
    def from_any(value: Union["Interval", Sequence[Number]]) -> "Interval":
        if isinstance(value, Interval):
            return value
        if len(value) < 2:  # type: ignore[arg-type]
            raise ValueError("An interval must be (low, high[, label]).")
        label = value[2] if len(value) >= 3 else None  # type: ignore[arg-type,index]
        return Interval(float(value[0]), float(value[1]), label)  # type: ignore[index]

    def contains(self, x: Number, *, eps: float = EPS) -> bool:
        x = float(x)
        return self.low - eps <= x <= self.high + eps

    def intersects(self, other: Union["Interval", Sequence[Number]], *, eps: float = EPS) -> bool:
        other = Interval.from_any(other)
        return not (self.high < other.low - eps or other.high < self.low - eps)


@dataclass(frozen=True)
class Segment:
    """Closed line segment between two points."""

    p: Point
    q: Point
    label: object = None

    def __init__(self, p: Union[Point, Sequence[Number]], q: Union[Point, Sequence[Number]], label: object = None):
        object.__setattr__(self, "p", Point.from_any(p))
        object.__setattr__(self, "q", Point.from_any(q))
        object.__setattr__(self, "label", label)

    @property
    def xmin(self) -> float:
        return min(self.p.x, self.q.x)

    @property
    def xmax(self) -> float:
        return max(self.p.x, self.q.x)

    @property
    def ymin(self) -> float:
        return min(self.p.y, self.q.y)

    @property
    def ymax(self) -> float:
        return max(self.p.y, self.q.y)

    @property
    def bbox(self) -> Rect:
        return Rect(self.xmin, self.ymin, self.xmax, self.ymax)

    @property
    def is_vertical(self) -> bool:
        return isclose(self.p.x, self.q.x, abs_tol=EPS)

    def contains_x(self, x: Number, *, strict: bool = False, eps: float = EPS) -> bool:
        x = float(x)
        if strict:
            return self.xmin + eps < x < self.xmax - eps
        return self.xmin - eps <= x <= self.xmax + eps

    def y_at(self, x: Number) -> float:
        """Return the y-coordinate at a given x.

        Raises for vertical segments because y is not a function of x.
        """

        x = float(x)
        if self.is_vertical:
            raise ValueError("Cannot compute y_at(x) for a vertical segment.")
        t = (x - self.p.x) / (self.q.x - self.p.x)
        return self.p.y + t * (self.q.y - self.p.y)

    def reversed(self) -> "Segment":
        return Segment(self.q, self.p, self.label)


def orientation(a: Union[Point, Sequence[Number]], b: Union[Point, Sequence[Number]], c: Union[Point, Sequence[Number]]) -> float:
    """Signed twice-area of triangle abc.

    Positive means counter-clockwise, negative means clockwise, and near zero is collinear.
    """

    a = Point.from_any(a)
    b = Point.from_any(b)
    c = Point.from_any(c)
    return (b.x - a.x) * (c.y - a.y) - (b.y - a.y) * (c.x - a.x)


def on_segment(a: Union[Point, Sequence[Number]], b: Union[Point, Sequence[Number]], c: Union[Point, Sequence[Number]], *, eps: float = EPS) -> bool:
    """Return whether b lies on the closed segment ac."""

    a = Point.from_any(a)
    b = Point.from_any(b)
    c = Point.from_any(c)
    return abs(orientation(a, b, c)) <= eps and min(a.x, c.x) - eps <= b.x <= max(a.x, c.x) + eps and min(a.y, c.y) - eps <= b.y <= max(a.y, c.y) + eps


def segments_intersect(s1: Segment, s2: Segment, *, include_endpoints: bool = True, eps: float = EPS) -> bool:
    """Return whether two closed segments intersect."""

    p1, q1 = s1.p, s1.q
    p2, q2 = s2.p, s2.q
    o1 = orientation(p1, q1, p2)
    o2 = orientation(p1, q1, q2)
    o3 = orientation(p2, q2, p1)
    o4 = orientation(p2, q2, q1)

    if include_endpoints:
        if abs(o1) <= eps and on_segment(p1, p2, q1, eps=eps):
            return True
        if abs(o2) <= eps and on_segment(p1, q2, q1, eps=eps):
            return True
        if abs(o3) <= eps and on_segment(p2, p1, q2, eps=eps):
            return True
        if abs(o4) <= eps and on_segment(p2, q1, q2, eps=eps):
            return True

    return (o1 > eps and o2 < -eps or o1 < -eps and o2 > eps) and (o3 > eps and o4 < -eps or o3 < -eps and o4 > eps)


def polygon_area(vertices: Iterable[Union[Point, Sequence[Number]]]) -> float:
    pts = [Point.from_any(v) for v in vertices]
    if len(pts) < 3:
        return 0.0
    area2 = 0.0
    for a, b in zip(pts, pts[1:] + pts[:1]):
        area2 += a.x * b.y - b.x * a.y
    return area2 / 2.0


def point_in_polygon(point: Union[Point, Sequence[Number]], vertices: Iterable[Union[Point, Sequence[Number]]], *, boundary: bool = True, eps: float = EPS) -> bool:
    """Ray-crossing point-in-polygon test for a simple polygon."""

    p = Point.from_any(point)
    pts = [Point.from_any(v) for v in vertices]
    if len(pts) < 3:
        return False

    inside = False
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        if on_segment(a, p, b, eps=eps):
            return boundary
        intersects_ray = (a.y > p.y) != (b.y > p.y)
        if intersects_ray:
            x_at_y = a.x + (p.y - a.y) * (b.x - a.x) / (b.y - a.y)
            if x_at_y > p.x + eps:
                inside = not inside
    return inside


def normalize_points(points: Iterable[Union[Point, Sequence[Number]]]) -> list[Point]:
    return [Point.from_any(p) for p in points]
