from geomds import PolygonPointLocator


def test_polygon_point_locator_for_named_faces():
    locator = PolygonPointLocator(
        {
            "left_room": [(0, 0), (2, 0), (2, 2), (0, 2)],
            "right_room": [(3, 0), (5, 0), (5, 2), (3, 2)],
        }
    )
    assert locator.locate((1, 1)) == "left_room"
    assert locator.locate((4, 1)) == "right_room"
    assert locator.locate((2.5, 1)) == "exterior"
