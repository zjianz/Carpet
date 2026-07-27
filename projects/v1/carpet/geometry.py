"""
Coordinate ↔ index bijection for the MAXLEN × MAXLEN grid.

Vertices live on a grid of width 2*MAXLEN, identified by a single
integer index (row-major). These helpers convert between 1D indices
and 2D {x, y} coordinates centered at {0, 0}.
"""

from typing import Tuple

from carpet import MAXLEN

# Edge represented as a pair of 1D vertex indices.
Edge = Tuple[int, int]
# Edge represented as a pair of 2D coordinates.
PositionEdge = Tuple[Tuple[int, int], Tuple[int, int]]


def to_pos(index: int) -> Tuple[int, int]:
    """
    Convert a 1D integer index to a 2D coordinate pair (x, y).

    Coordinates range from -MAXLEN to MAXLEN-1.
    """
    x = index // (2 * MAXLEN) - MAXLEN
    y = index % (2 * MAXLEN) - MAXLEN
    return (x, y)


def from_pos(pos: Tuple[int, int]) -> int:
    """
    Convert a 2D coordinate pair (x, y) back to a 1D index.

    Inverse of to_pos.
    """
    x, y = pos
    return (x + MAXLEN) * (2 * MAXLEN) + (y + MAXLEN)


def flip_edge_p(edge: PositionEdge) -> PositionEdge:
    """
    Swap the y-coordinates of the two endpoints of an edge.

    ((x1, y1), (x2, y2))  →  ((x1, y2), (x2, y1))

    This maps a NW-SE diagonal to a NE-SW diagonal, or vice versa.
    """
    (x1, y1), (x2, y2) = edge
    return ((x1, y2), (x2, y1))


def flip_edge(edge: Edge) -> Edge:
    """
    Apply flip_edge_p after converting vertex indices to 2D coordinates
    and back.

    Takes an edge (v1, v2) where v1, v2 are 1D indices; returns an edge
    with the y-coordinates swapped, mapping NW-SE ↔ NE-SW diagonals.
    """
    v1, v2 = edge
    p1 = to_pos(v1)
    p2 = to_pos(v2)
    flipped = flip_edge_p((p1, p2))
    return (from_pos(flipped[0]), from_pos(flipped[1]))
