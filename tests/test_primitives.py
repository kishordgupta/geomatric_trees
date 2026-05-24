from geomds import Point, Rect, Segment, orientation, point_in_polygon, polygon_area
from geomds.primitives import segments_intersect


def test_orientation_and_polygon_area():
    assert orientation((0, 0), (1, 0), (0, 1)) > 0
    assert polygon_area([(0, 0), (2, 0), (2, 1), (0, 1)]) == 2


def test_point_in_polygon_boundary_and_exterior():
    square = [(0, 0), (2, 0), (2, 2), (0, 2)]
    assert point_in_polygon((1, 1), square)
    assert point_in_polygon((0, 1), square)
    assert not point_in_polygon((3, 1), square)


def test_rect_and_segment_helpers():
    r = Rect(0, 0, 2, 3)
    assert r.contains(Point(1, 2))
    assert r.intersects(Rect(1, 2, 4, 5))
    s = Segment((0, 0), (2, 2), label="diag")
    assert s.y_at(1) == 1
    assert segments_intersect(s, Segment((0, 2), (2, 0)))
