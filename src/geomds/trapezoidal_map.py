"""Vertical decomposition / trapezoidal map for non-crossing segments.

This is a deterministic teaching implementation: it creates vertical slabs at
all segment endpoints and stores the y-order of non-vertical, non-crossing
segments in each slab. Querying a point returns the slab cell bounded above and
below by segments or by the bounding box.
"""

from __future__ import annotations

from bisect import bisect_left, bisect_right
from dataclasses import dataclass
from typing import Iterable, Optional, Sequence, Union

from .primitives import EPS, Point, Rect, Segment, segments_intersect


@dataclass(frozen=True)
class TrapezoidCell:
    slab_index: int
    rank: int
    x_left: float
    x_right: float
    bottom: Optional[Segment]
    top: Optional[Segment]
    bounds: Rect

    def y_bottom_at(self, x: float) -> float:
        return self.bounds.ymin if self.bottom is None else self.bottom.y_at(x)

    def y_top_at(self, x: float) -> float:
        return self.bounds.ymax if self.top is None else self.top.y_at(x)

    def contains(self, point: Union[Point, Sequence[float]]) -> bool:
        p = Point.from_any(point)
        if not (self.x_left - EPS <= p.x <= self.x_right + EPS):
            return False
        return self.y_bottom_at(p.x) - EPS <= p.y <= self.y_top_at(p.x) + EPS

    @property
    def label(self) -> str:
        bottom = "bottom_box" if self.bottom is None else str(self.bottom.label)
        top = "top_box" if self.top is None else str(self.top.label)
        return f"slab={self.slab_index}, rank={self.rank}, bottom={bottom}, top={top}"


class TrapezoidalMap:
    """Trapezoidal map built by vertical decomposition.

    Limitations are explicit: vertical segments are not accepted, and input
    segments should not properly cross. Shared endpoints are allowed.
    """

    def __init__(
        self,
        segments: Iterable[Union[Segment, tuple[Sequence[float], Sequence[float]]]],
        bounds: Union[Rect, Sequence[float]],
        *,
        validate: bool = True,
    ) -> None:
        self.bounds = Rect.from_any(bounds)
        self.segments = [s if isinstance(s, Segment) else Segment(s[0], s[1]) for s in segments]
        if any(s.is_vertical for s in self.segments):
            raise ValueError("This vertical-decomposition implementation does not accept vertical segments.")
        if validate:
            self._validate_non_crossing()
        self.xs = self._make_slab_coordinates()
        self.cells_by_slab: list[list[TrapezoidCell]] = []
        self.active_by_slab: list[list[Segment]] = []
        self._build_cells()

    def _validate_non_crossing(self) -> None:
        for i, s1 in enumerate(self.segments):
            for s2 in self.segments[i + 1 :]:
                if segments_intersect(s1, s2, include_endpoints=False):
                    raise ValueError("Input segments must not properly cross for this map.")

    def _make_slab_coordinates(self) -> list[float]:
        xs = [self.bounds.xmin, self.bounds.xmax]
        for segment in self.segments:
            xs.extend([segment.p.x, segment.q.x])
        filtered = sorted(x for x in xs if self.bounds.xmin - EPS <= x <= self.bounds.xmax + EPS)
        unique: list[float] = []
        for x in filtered:
            if not unique or abs(x - unique[-1]) > EPS:
                unique.append(x)
        if len(unique) < 2:
            raise ValueError("At least two x-coordinates are needed to form slabs.")
        return unique

    def _build_cells(self) -> None:
        for i, (x_left, x_right) in enumerate(zip(self.xs, self.xs[1:])):
            if x_right - x_left <= EPS:
                continue
            x_mid = (x_left + x_right) / 2.0
            active = [s for s in self.segments if s.contains_x(x_mid)]
            active.sort(key=lambda s: (s.y_at(x_mid), str(s.label)))
            self.active_by_slab.append(active)
            boundaries: list[Optional[Segment]] = [None] + active + [None]
            cells: list[TrapezoidCell] = []
            for rank in range(len(boundaries) - 1):
                cells.append(
                    TrapezoidCell(
                        slab_index=i,
                        rank=rank,
                        x_left=x_left,
                        x_right=x_right,
                        bottom=boundaries[rank],
                        top=boundaries[rank + 1],
                        bounds=self.bounds,
                    )
                )
            self.cells_by_slab.append(cells)

    def locate(self, point: Union[Point, Sequence[float]]) -> Optional[TrapezoidCell]:
        """Return the trapezoid cell containing a point, or None outside bounds."""

        p = Point.from_any(point)
        if not self.bounds.contains(p):
            return None
        if p.x == self.bounds.xmax:
            slab = len(self.cells_by_slab) - 1
        else:
            slab = bisect_right(self.xs, p.x) - 1
        if slab < 0 or slab >= len(self.cells_by_slab):
            return None
        active = self.active_by_slab[slab]
        ys = [s.y_at(p.x) for s in active]
        rank = bisect_right(ys, p.y)
        cells = self.cells_by_slab[slab]
        if rank >= len(cells):
            rank = len(cells) - 1
        return cells[rank]

    def all_cells(self) -> list[TrapezoidCell]:
        return [cell for slab in self.cells_by_slab for cell in slab]
