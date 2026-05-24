from geomds import DCEL, Point


def test_dcel_from_polygon_validates_and_has_area():
    dcel = DCEL.from_polygon([(0, 0), (3, 0), (3, 2), (0, 2)])
    assert dcel.validate()
    assert len(dcel.vertices) == 4
    assert len(dcel.half_edges) == 8
    assert round(dcel.face_area("interior"), 6) == 6
    assert dcel.boundary_vertices("interior") == [Point(0, 0), Point(3, 0), Point(3, 2), Point(0, 2)]


def test_dcel_reverses_clockwise_input():
    dcel = DCEL.from_polygon([(0, 0), (0, 1), (1, 1), (1, 0)])
    assert dcel.validate()
    assert dcel.face_area("interior") > 0
