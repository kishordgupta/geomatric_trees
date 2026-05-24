from geomds import Rect, Segment, TrapezoidalMap


def test_trapezoidal_map_locates_cells_between_segments():
    segments = [
        Segment((0, 1), (10, 1), label="low"),
        Segment((0, 3), (10, 3), label="high"),
    ]
    tm = TrapezoidalMap(segments, Rect(0, 0, 10, 5))

    below = tm.locate((5, 0.5))
    middle = tm.locate((5, 2))
    above = tm.locate((5, 4))

    assert below is not None and below.bottom is None and below.top.label == "low"
    assert middle is not None and middle.bottom.label == "low" and middle.top.label == "high"
    assert above is not None and above.bottom.label == "high" and above.top is None
    assert middle.contains((5, 2))


def test_trapezoidal_map_rejects_vertical_segments():
    try:
        TrapezoidalMap([Segment((1, 0), (1, 2))], Rect(0, 0, 3, 3))
    except ValueError as exc:
        assert "vertical" in str(exc)
    else:
        raise AssertionError("Expected vertical segment rejection")
