# Design Notes

The repository prioritizes clarity over low-level optimization.

## Data model

All structures use immutable `Point`, `Rect`, `Interval`, and `Segment` primitives from `geomds.primitives`. Most public constructors also accept simple tuples, such as `(x, y)` for a point or `(xmin, ymin, xmax, ymax)` for a rectangle.

## Floating-point behavior

The predicates use a small tolerance in boundary checks. This is suitable for classroom examples and random benchmarks, but exact arithmetic is needed for difficult degeneracies.

## Trapezoidal map scope

The `TrapezoidalMap` class performs vertical decomposition by creating slabs at segment endpoints. It rejects vertical segments and properly crossing segments. Shared endpoints are allowed. This keeps the code compact while preserving the point-location idea: find the x-slab, then find the vertical rank between active segment boundaries.

## Point location scope

The `PolygonPointLocator` class is a baseline locator for named, simple, disjoint polygon faces. It first checks face bounding boxes and then runs a ray-crossing point-in-polygon test.
