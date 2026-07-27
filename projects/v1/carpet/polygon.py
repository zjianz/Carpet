"""
Polygon extraction and the ColorizedCarpet pipeline.

Builds a grid of diagonal edges within the [0, nx] × [0, ny] rectangle,
removes those belonging to the dual graph, and extracts the remaining
connected components as polygonal faces. The ColorizedCarpet function
assembles the full data structure: polygon tree, depth ordering, and
per-polygon edge assignments.
"""

import math
from collections import defaultdict
from dataclasses import dataclass
from typing import Dict, List, Tuple

import networkx as _nx

from carpet.core import carpet_graph, dual_graph
from carpet.geometry import Edge, flip_edge, from_pos


@dataclass
class ColorizedCarpetResult:
    """Result of the ColorizedCarpet pipeline.

    Attributes
    ----------
    polygon_edge_data:
        Maps each polygon (represented by a representative vertex index)
        to ``{"pos": [edges], "neg": [edges]}``.
    polygon_depths:
        Maps each polygon rep vertex to its BFS depth from the tree root.
    polygon_data:
        Maps each polygon rep vertex to the list of original grid vertices
        that make up that polygon.
    """

    polygon_edge_data: Dict[int, Dict[str, List[Edge]]]
    polygon_depths: Dict[int, int]
    polygon_data: Dict[int, List[int]]


def polygon_carpet_graph(nx: int, ny: int) -> _nx.Graph:
    """
    Build a graph whose connected components are the polygons (faces)
    of the carpet tiling.

    Requires GCD(nx, ny) == 1.
    Creates all diagonal edges within the [0, nx] × [0, ny] rectangle for
    odd-i / even-j cells, then deletes edges that appear in the dual graph.
    """
    if math.gcd(nx, ny) != 1:
        raise ValueError(f"nx={nx} and ny={ny} must be coprime")

    g = _nx.Graph()
    edges: List[Edge] = []

    for i in range(1, nx + 1, 2):
        for j in range(0, ny + 1, 2):
            for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1)]:
                ni, nj = i + dx, j + dy
                if 0 <= ni <= nx and 0 <= nj <= ny:
                    u = from_pos((i, j))
                    v = from_pos((ni, nj))
                    edges.append((u, v))

    g.add_edges_from(edges)

    # Delete all edges that belong to the dual graph.
    dg = dual_graph(nx, ny)
    g.remove_edges_from(dg.edges())

    return g


def _contract_vertex_sets(
    g: _nx.Graph, sets: List[List[int]]
) -> Tuple[_nx.Graph, Dict[int, List[int]]]:
    """
    Contract each set of vertices in *g* into a single vertex.

    Only vertices that actually exist in *g* are contracted; vertices in
    a set that are absent from *g* are silently ignored.  Vertices of *g*
    not appearing in any set remain as-is.

    The first vertex (in list order) of each set that exists in *g*
    becomes the representative.
    Returns (contracted_graph, {representative: contracted_vertex_set}).

    This matches Mathematica's VertexContract[g, sets] where each set is
    a list of vertices to contract together.
    """
    # Filter each set to only vertices present in g, and pick a representative.
    g_nodes = set(g.nodes())
    filtered_sets: List[Tuple[int, List[int]]] = []
    for s in sets:
        present = [v for v in s if v in g_nodes]
        if present:
            filtered_sets.append((present[0], present))

    # Build the contraction map: each contracted vertex → its representative.
    rep: Dict[int, int] = {}
    rep_to_set: Dict[int, List[int]] = {}
    for r, verts in filtered_sets:
        rep_to_set[r] = verts
        for v in verts:
            rep[v] = r

    # Build the contracted graph: all g-nodes map to their representative
    # (or to themselves if not in any contraction set).
    cg = _nx.Graph()
    cg.add_nodes_from(rep.get(v, v) for v in g_nodes)
    for u, v in g.edges():
        ru = rep.get(u, u)
        rv = rep.get(v, v)
        if ru != rv:
            cg.add_edge(ru, rv)

    return cg, rep_to_set


def colorized_carpet(
    nx: int,
    ny: int,
) -> ColorizedCarpetResult:
    """
    Main pipeline: build the full carpet polygon data structure.

    Requires GCD(nx, ny) == 1.

    Returns a ``ColorizedCarpetResult`` with per-polygon edge data,
    BFS depths from the polygon-tree root, and vertex→polygon mapping.
    """
    if math.gcd(nx, ny) != 1:
        raise ValueError(f"nx={nx} and ny={ny} must be coprime")

    # 1. Organise carpet_graph edges by connected component.
    cg = carpet_graph(nx, ny)
    component_edges: List[List[Edge]] = []
    for comp in _nx.connected_components(cg):
        comp_edges = list(cg.edges(comp))
        if comp_edges:
            component_edges.append(comp_edges)

    # 2. Polygon sets: connected components of polygonCarpetGraph.
    pg = polygon_carpet_graph(nx, ny)
    polygon_sets: List[List[int]] = [
        list(comp) for comp in _nx.connected_components(pg)
    ]

    # 3. Build polygon adjacency tree.
    dg = dual_graph(nx, ny)
    polygon_graph, polygon_data = _contract_vertex_sets(dg, polygon_sets)

    # 4. Depths from graph center (single BFS).
    centers = _nx.center(polygon_graph)
    if not centers:
        return ColorizedCarpetResult(
            polygon_edge_data={},
            polygon_depths={},
            polygon_data={},
        )
    root_polygon = centers[0]

    all_depths = _nx.single_source_shortest_path_length(
        polygon_graph, root_polygon
    )
    polygon_depths: Dict[int, int] = {
        poly: all_depths.get(poly, -1) for poly in polygon_data
    }

    # 5. Edge–polygon assignment with O(1) vertex→polygon lookups.
    vertex_to_poly: Dict[int, int] = {}
    for rep, verts in polygon_data.items():
        for v in verts:
            vertex_to_poly[v] = rep

    polygon_edge_data: Dict[int, Dict[str, List[Edge]]] = defaultdict(
        lambda: defaultdict(list)
    )

    for comp in component_edges:
        # Use the first edge to identify the two adjacent polygons.
        first_edge = comp[0]
        flipped = flip_edge(first_edge)
        pt1, pt2 = flipped[0], flipped[1]

        poly_a = vertex_to_poly[pt1]
        poly_b = vertex_to_poly[pt2]

        if polygon_depths[poly_a] > polygon_depths[poly_b]:
            pos_poly, neg_poly = poly_a, poly_b
        else:
            pos_poly, neg_poly = poly_b, poly_a

        # Assign ALL edges of this component to both polygons.
        for edge in comp:
            polygon_edge_data[pos_poly]["pos"].append(edge)
            polygon_edge_data[neg_poly]["neg"].append(edge)

    # Convert inner defaultdicts to plain dicts for a cleaner return type.
    return ColorizedCarpetResult(
        polygon_edge_data={
            poly: dict(kinds) for poly, kinds in polygon_edge_data.items()
        },
        polygon_depths=polygon_depths,
        polygon_data=polygon_data,
    )
