"""
Core carpet construction: carpetList, carpetGraph, and dualGraph.

Given a coprime pair (nx, ny), carpetList generates the fundamental
{direction, sign} sequence. carpetGraph and dualGraph interpret that
sequence as two complementary sets of diagonal edges on the grid.
"""

import math
from typing import List, Tuple

import networkx as _nx

from carpet.geometry import Edge, from_pos


def carpet_list(nx: int, ny: int) -> List[Tuple[Tuple[int, int], int]]:
    """
    Generate the raw carpet data as a list of (direction_vector, sign) pairs.

    Requires GCD(nx, ny) == 1.
    Iterates over odd q from 1 to nx*ny, computing a direction vector
    and a parity sign for each step.
    """
    if math.gcd(nx, ny) != 1:
        raise ValueError(f"nx={nx} and ny={ny} must be coprime")

    result: List[Tuple[Tuple[int, int], int]] = []
    for q in range(1, nx * ny + 1, 2):
        dx = min(q % (2 * nx), 1 + (-q) % (2 * nx))
        dy = min(q % (2 * ny), 1 + (-q) % (2 * ny))
        sign = (-1) ** ((q - 1) // nx + (q - 1) // ny)
        result.append(((dx, dy), sign))
    return result


def _build_signed_graph(
    nx: int, ny: int, positive_edge_sign: int
) -> _nx.Graph:
    """Build a graph from carpet_list where edges for *positive_edge_sign*
    are the SW→NE diagonals and edges for the opposite sign are NW→SE."""
    g = _nx.Graph()
    edges: List[Edge] = []
    for (dx, dy), sign in carpet_list(nx, ny):
        if sign == positive_edge_sign:
            u = from_pos((dx - 1, dy - 1))
            v = from_pos((dx, dy))
        else:
            u = from_pos((dx, dy - 1))
            v = from_pos((dx - 1, dy))
        edges.append((u, v))
    g.add_edges_from(edges)
    return g


def carpet_graph(nx: int, ny: int) -> _nx.Graph:
    """
    Build the primary carpet graph from carpet_list.

    Requires GCD(nx, ny) == 1.
    - sign = +1  →  edge from pos - {1, 1} to pos        (SW → NE diagonal)
    - sign = -1  →  edge from pos - {0, 1} to pos - {1, 0}  (NW → SE diagonal)
    """
    return _build_signed_graph(nx, ny, positive_edge_sign=1)


def dual_graph(nx: int, ny: int) -> _nx.Graph:
    """
    Build the dual carpet graph from carpet_list.

    Requires GCD(nx, ny) == 1.
    Swaps the sign → edge-type mapping relative to carpet_graph:
    - sign = -1  →  edge from pos - {1, 1} to pos        (SW → NE diagonal)
    - sign = +1  →  edge from pos - {0, 1} to pos - {1, 0}  (NW → SE diagonal)
    """
    return _build_signed_graph(nx, ny, positive_edge_sign=-1)
