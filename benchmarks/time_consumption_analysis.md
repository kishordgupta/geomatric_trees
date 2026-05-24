# Time Consumption Analysis

Benchmark seed: `2026`. Query count per run: `100`.

The timings are implementation and machine dependent. Use the growth trend, not a single number, when comparing structures.

## DCEL

Build O(n); traversal/face boundary query O(k).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 0.201 | 134.718 | 400 |
| 1000 | 0.989 | 613.264 | 2000 |

## IntervalTree

Build O(n log n); stabbing query O(log n + k).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 0.281 | 1.684 | 1385 |
| 1000 | 1.218 | 4.318 | 7260 |

## KDTree

Build O(n log n); 2D range query commonly O(sqrt(n) + k), worst case O(n).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 0.577 | 5.619 | 191 |
| 1000 | 4.762 | 11.892 | 995 |

## PrioritySearchTree

Build O(n log n); 3-sided query expected O(log n + k) for the classical structure; this teaching version also uses subtree pruning.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 0.471 | 3.706 | 971 |
| 1000 | 1.897 | 13.498 | 5806 |

## QuadTree

Build depends on distribution; range query prunes by cells and is output-sensitive for clustered data.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 0.905 | 9.311 | 191 |
| 1000 | 3.677 | 14.880 | 995 |

## RangeTree2D

Build O(n log n); query O(log² n + k) in the static model.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 0.740 | 6.727 | 191 |
| 1000 | 3.554 | 10.676 | 995 |

## SegmentTree

Build/storage O(n log n); point stabbing query O(log n + k).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 1.437 | 1.659 | 1385 |
| 1000 | 8.213 | 2.562 | 7260 |

## TrapezoidalMap

This deterministic vertical decomposition builds slabs from endpoints; query O(log s + a) here, where a is active segments in the slab.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 200 | 18.201 | 31.300 | 100 |
| 600 | 163.609 | 90.843 | 100 |
