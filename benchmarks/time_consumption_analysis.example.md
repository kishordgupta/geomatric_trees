# Time Consumption Analysis

Benchmark seed: `2026`. Query count per run: `50`.

The timings are implementation and machine dependent. Use the growth trend, not a single number, when comparing structures.

## DCEL

Build O(n); traversal/face boundary query O(k).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.102 | 73.114 | 200 |
| 500 | 0.468 | 307.959 | 1000 |

## IntervalTree

Build O(n log n); stabbing query O(log n + k).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.146 | 1.573 | 366 |
| 500 | 0.581 | 2.414 | 1510 |

## KDTree

Build O(n log n); 2D range query commonly O(sqrt(n) + k), worst case O(n).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.247 | 4.013 | 40 |
| 500 | 1.324 | 8.567 | 267 |

## PrioritySearchTree

Build O(n log n); 3-sided query expected O(log n + k) for the classical structure; this teaching version also uses subtree pruning.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.170 | 2.488 | 280 |
| 500 | 0.875 | 6.922 | 1232 |

## QuadTree

Build depends on distribution; range query prunes by cells and is output-sensitive for clustered data.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.285 | 5.744 | 40 |
| 500 | 1.689 | 11.163 | 267 |

## RangeTree2D

Build O(n log n); query O(log² n + k) in the static model.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.263 | 7.394 | 40 |
| 500 | 3.158 | 7.994 | 267 |

## SegmentTree

Build/storage O(n log n); point stabbing query O(log n + k).

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 0.597 | 1.702 | 366 |
| 500 | 3.620 | 1.900 | 1510 |

## TrapezoidalMap

This deterministic vertical decomposition builds slabs from endpoints; query O(log s + a) here, where a is active segments in the slab.

| n | build ms | average query μs | reported items |
|---:|---:|---:|---:|
| 100 | 4.282 | 17.130 | 50 |
| 500 | 108.540 | 77.308 | 50 |
