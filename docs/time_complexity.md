# Time Complexity Notes

These are the intended asymptotic costs for the included educational implementations. `n` is input size, `k` is output size, `m` is the number of distinct interval endpoints, and `s` is the number of x-slabs.

| Structure | Build | Query |
|---|---:|---:|
| DCEL from one polygon | O(n) | O(k) boundary traversal |
| KDTree | O(n log n) | typical 2D range O(sqrt(n) + k), worst O(n); nearest typical O(log n), worst O(n) |
| RangeTree2D | O(n log n) | O(log² n + k) target for static orthogonal range reporting |
| PolygonPointLocator | O(total vertices) | O(candidate face vertices), worst O(total vertices) |
| TrapezoidalMap | O(s n log n) in this deterministic implementation | O(log s + a), where `a` is active segments in the selected slab |
| IntervalTree | O(n log n) | O(log n + k) stabbing/overlap target |
| PrioritySearchTree | O(n log n) | O(log n + k) target for three-sided queries; this code prunes by subtree x-range and minimum y |
| SegmentTree | O(n log n) storage/build after endpoint compression | O(log m + k) point stabbing |
| QuadTree | distribution dependent | distribution dependent; prunes by cells and output size |

The benchmark scripts measure build time and average query time on generated inputs. They are intended to reveal growth trends for this implementation, not universal constants.
