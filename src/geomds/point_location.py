"""Point-location helpers for simple polygonal subdivisions."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Mapping, Optional, Sequence, Union

from .primitives import Point, Rect, normalize_points, point_in_polygon


@dataclass(frozen=True)
class PolygonFace:
    """A named simple-polygon face used by ``PolygonPointLocator``."""

    name: str
    vertices: tuple[Point, ...]
    bbox: Rect

    @classmethod
    def create(cls, name: str, vertices: Iterable[Union[Point, Sequence[float]]]) -> "PolygonFace":
        pts = tuple(normalize_points(vertices))
        if len(pts) < 3:
            raise ValueError("A polygon face needs at least three vertices.")
        return cls(name=name, vertices=pts, bbox=Rect.from_points(pts))


class PolygonPointLocator:
    """Locate a point in a set of named simple polygon faces.

    This is a static, robust baseline point-location structure. It uses each
    face's bounding box as a first filter and then a ray-crossing test. The
    faces are expected to be disjoint except possibly on their boundaries.
    """

    def __init__(self, faces: Mapping[str, Iterable[Union[Point, Sequence[float]]]], *, exterior: str = "exterior") -> None:
        self.faces = [PolygonFace.create(name, vertices) for name, vertices in faces.items()]
        self.exterior = exterior

    def locate(self, point: Union[Point, Sequence[float]], *, boundary: bool = True) -> str:
        p = Point.from_any(point)
        for face in self.faces:
            if face.bbox.contains(p) and point_in_polygon(p, face.vertices, boundary=boundary):
                return face.name
        return self.exterior

    def locate_all(self, point: Union[Point, Sequence[float]], *, boundary: bool = True) -> list[str]:
        p = Point.from_any(point)
        return [
            face.name
            for face in self.faces
            if face.bbox.contains(p) and point_in_polygon(p, face.vertices, boundary=boundary)
        ]
