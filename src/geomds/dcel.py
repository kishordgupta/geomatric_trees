"""A compact doubly-connected edge list (DCEL) implementation.

This module supports building a DCEL from a single simple polygon. It is a
clean teaching implementation of the half-edge relationships: origin, twin,
next, previous, and incident face.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Dict, Iterable, Iterator, List, Optional, Sequence, Union

from .primitives import Point, polygon_area, normalize_points


@dataclass
class Vertex:
    id: int
    point: Point
    incident_edge: Optional["HalfEdge"] = None


@dataclass
class Face:
    id: int
    name: str
    outer_component: Optional["HalfEdge"] = None
    inner_components: list["HalfEdge"] = field(default_factory=list)


@dataclass
class HalfEdge:
    id: int
    origin: Vertex
    twin: Optional["HalfEdge"] = None
    next: Optional["HalfEdge"] = None
    prev: Optional["HalfEdge"] = None
    incident_face: Optional[Face] = None

    @property
    def destination(self) -> Vertex:
        if self.twin is None:
            raise ValueError("Half-edge has no twin, so the destination is unknown.")
        return self.twin.origin


class DCEL:
    """Doubly-connected edge list for a planar subdivision.

    Use ``DCEL.from_polygon`` for a ready-to-use structure with one bounded
    face and one unbounded face.
    """

    def __init__(self) -> None:
        self.vertices: list[Vertex] = []
        self.half_edges: list[HalfEdge] = []
        self.faces: list[Face] = []

    @classmethod
    def from_polygon(
        cls,
        vertices: Iterable[Union[Point, Sequence[float]]],
        *,
        interior_name: str = "interior",
        exterior_name: str = "exterior",
    ) -> "DCEL":
        """Build a DCEL for a simple polygon.

        The polygon is normalized to counter-clockwise order for the bounded
        face. The exterior twin cycle is oriented clockwise.
        """

        pts = normalize_points(vertices)
        if len(pts) < 3:
            raise ValueError("A polygon DCEL needs at least three vertices.")
        if polygon_area(pts) < 0:
            pts = list(reversed(pts))

        dcel = cls()
        dcel.vertices = [Vertex(i, p) for i, p in enumerate(pts)]
        interior = Face(0, interior_name)
        exterior = Face(1, exterior_name)
        dcel.faces = [interior, exterior]

        n = len(pts)
        inner_edges = [HalfEdge(i, dcel.vertices[i]) for i in range(n)]
        outer_edges = [HalfEdge(i + n, dcel.vertices[(i + 1) % n]) for i in range(n)]

        for i in range(n):
            e = inner_edges[i]
            t = outer_edges[i]
            e.twin = t
            t.twin = e

            e.next = inner_edges[(i + 1) % n]
            e.prev = inner_edges[(i - 1) % n]
            e.incident_face = interior

            # The exterior cycle goes in the opposite direction.
            t.next = outer_edges[(i - 1) % n]
            t.prev = outer_edges[(i + 1) % n]
            t.incident_face = exterior

            dcel.vertices[i].incident_edge = e

        interior.outer_component = inner_edges[0]
        exterior.inner_components.append(outer_edges[0])
        dcel.half_edges = inner_edges + outer_edges
        return dcel

    def face_by_name(self, name: str) -> Face:
        for face in self.faces:
            if face.name == name:
                return face
        raise KeyError(name)

    def boundary_edges(self, face: Union[Face, str]) -> list[HalfEdge]:
        """Return the half-edge cycle for a face boundary."""

        if isinstance(face, str):
            face = self.face_by_name(face)
        start = face.outer_component
        if start is None and face.inner_components:
            start = face.inner_components[0]
        if start is None:
            return []

        edges: list[HalfEdge] = []
        current: Optional[HalfEdge] = start
        while current is not None:
            edges.append(current)
            current = current.next
            if current is start:
                break
            if len(edges) > len(self.half_edges):
                raise ValueError("Invalid DCEL: boundary cycle does not close.")
        return edges

    def boundary_vertices(self, face: Union[Face, str]) -> list[Point]:
        return [edge.origin.point for edge in self.boundary_edges(face)]

    def face_area(self, face: Union[Face, str]) -> float:
        return polygon_area(self.boundary_vertices(face))

    def validate(self) -> bool:
        """Check the core half-edge invariants.

        Raises ``ValueError`` with a precise message if the structure is invalid.
        """

        for edge in self.half_edges:
            if edge.twin is None:
                raise ValueError(f"Half-edge {edge.id} has no twin.")
            if edge.twin.twin is not edge:
                raise ValueError(f"Half-edge {edge.id} has an inconsistent twin link.")
            if edge.next is None or edge.prev is None:
                raise ValueError(f"Half-edge {edge.id} is missing next/prev.")
            if edge.next.prev is not edge:
                raise ValueError(f"Half-edge {edge.id} has inconsistent next.prev.")
            if edge.prev.next is not edge:
                raise ValueError(f"Half-edge {edge.id} has inconsistent prev.next.")
            if edge.incident_face is None:
                raise ValueError(f"Half-edge {edge.id} has no incident face.")
            if edge.destination is not edge.next.origin:
                raise ValueError(f"Half-edge {edge.id} destination does not match next origin.")
        for vertex in self.vertices:
            if vertex.incident_edge is None:
                raise ValueError(f"Vertex {vertex.id} has no incident edge.")
        return True
