import random

from geomds import (
    Interval,
    IntervalTree,
    KDTree,
    Point,
    PrioritySearchTree,
    QuadTree,
    RangeTree2D,
    Rect,
    SegmentTree,
)


def deterministic_points(n=80):
    random.seed(7)
    return [Point(random.random(), random.random()) for _ in range(n)]


def test_kd_tree_range_and_nearest_match_bruteforce():
    points = deterministic_points()
    tree = KDTree(points)
    rect = Rect(0.2, 0.25, 0.7, 0.8)
    expected = {p for p in points if rect.contains(p)}
    assert set(tree.range_query(rect)) == expected

    q = Point(0.31, 0.42)
    expected_nearest = min(points, key=lambda p: p.distance_to(q))
    assert tree.nearest(q) == expected_nearest


def test_range_tree_matches_bruteforce():
    points = deterministic_points()
    tree = RangeTree2D(points)
    rect = Rect(0.1, 0.1, 0.5, 0.55)
    expected = {p for p in points if rect.contains(p)}
    assert set(tree.range_query(rect)) == expected


def test_interval_tree_stabbing_and_overlap():
    intervals = [Interval(0, 3, "a"), Interval(2, 5, "b"), Interval(6, 9, "c"), Interval(4, 10, "d")]
    tree = IntervalTree(intervals)
    assert {i.label for i in tree.stabbing_query(2.5)} == {"a", "b"}
    assert {i.label for i in tree.overlap_query((4.5, 6.5))} == {"b", "c", "d"}


def test_segment_tree_stabbing_matches_bruteforce():
    intervals = [Interval(0, 3, "a"), Interval(2, 5, "b"), Interval(6, 9, "c"), Interval(4, 10, "d")]
    tree = SegmentTree(intervals)
    for x in [0, 1.5, 2, 4.5, 7, 11]:
        expected = {i.label for i in intervals if i.contains(x)}
        assert {i.label for i in tree.stabbing_query(x)} == expected


def test_priority_search_tree_three_sided_and_range():
    points = deterministic_points()
    tree = PrioritySearchTree(points)
    assert tree.validate_heap_property()
    result = set(tree.three_sided_query(0.2, 0.8, 0.5))
    expected = {p for p in points if 0.2 <= p.x <= 0.8 and p.y <= 0.5}
    assert result == expected

    rect = Rect(0.2, 0.3, 0.8, 0.7)
    assert set(tree.range_query(rect)) == {p for p in points if rect.contains(p)}


def test_quadtree_range_and_nearest_match_bruteforce():
    points = deterministic_points(120)
    boundary = Rect(0, 0, 1, 1)
    tree = QuadTree(boundary, points, capacity=4)
    rect = Rect(0.2, 0.2, 0.6, 0.6)
    assert set(tree.range_query(rect)) == {p for p in points if rect.contains(p)}
    q = Point(0.9, 0.1)
    assert tree.nearest(q) == min(points, key=lambda p: p.distance_to(q))
