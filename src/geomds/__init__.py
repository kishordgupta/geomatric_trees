"""Educational computational-geometry data structures."""

from .primitives import Point, Rect, Interval, Segment, orientation, point_in_polygon, polygon_area
from .dcel import DCEL, Vertex, HalfEdge, Face
from .kd_tree import KDTree
from .range_tree import RangeTree2D
from .interval_tree import IntervalTree
from .segment_tree import SegmentTree
from .priority_search_tree import PrioritySearchTree
from .quadtree import QuadTree
from .point_location import PolygonPointLocator, PolygonFace
from .trapezoidal_map import TrapezoidalMap, TrapezoidCell

__all__ = [
    "Point",
    "Rect",
    "Interval",
    "Segment",
    "orientation",
    "point_in_polygon",
    "polygon_area",
    "DCEL",
    "Vertex",
    "HalfEdge",
    "Face",
    "KDTree",
    "RangeTree2D",
    "IntervalTree",
    "SegmentTree",
    "PrioritySearchTree",
    "QuadTree",
    "PolygonPointLocator",
    "PolygonFace",
    "TrapezoidalMap",
    "TrapezoidCell",
]
