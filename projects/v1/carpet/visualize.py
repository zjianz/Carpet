"""
Visualization utilities for carpet graphs and polygon tilings.

Draws carpet-polygon faces coloured by depth using a user-supplied
(or default) palette.  Supports polygons with holes (hollow faces).
"""

from __future__ import annotations

import math
from collections import defaultdict
from typing import Dict, List, Optional, Sequence, Tuple

import matplotlib.patches as _mpatches
import matplotlib.path as _mpath
import matplotlib.pyplot as _plt
import networkx as _nx

from carpet.core import carpet_graph
from carpet.geometry import Edge, to_pos
from carpet.palette import DEFAULT_PALETTE, Palette
from carpet.polygon import ColorizedCarpetResult, colorized_carpet

# ---------------------------------------------------------------------------
# Rectangle-perimeter helpers
# ---------------------------------------------------------------------------

_Point = Tuple[int, int]


def _perimeter_position(pt: _Point, nx: int, ny: int) -> float:
    """Scalar position along the CCW perimeter of [0,nx]×[0,ny].

    Starts at the bottom-left corner and proceeds right, up, left, down.
    """
    x, y = pt
    if y == 0:
        return float(x)  # bottom, left→right
    if x == nx:
        return float(nx + y)  # right, bottom→top
    if y == ny:
        return float(nx + ny + (nx - x))  # top, right→left
    if x == 0:
        return float(2 * nx + ny + (ny - y))  # left, top→bottom
    raise ValueError(f"Point {pt} is not on the rectangle boundary")


def _perimeter_distance(p1: _Point, p2: _Point, nx: int, ny: int) -> float:
    """CCW distance along the perimeter from *p1* to *p2*."""
    pos1 = _perimeter_position(p1, nx, ny)
    pos2 = _perimeter_position(p2, nx, ny)
    perimeter = 2.0 * (nx + ny)
    if pos2 >= pos1:
        return pos2 - pos1
    return perimeter - pos1 + pos2


def _is_on_boundary(pt: _Point, nx: int, ny: int) -> bool:
    """Return ``True`` if *pt* lies on one of the four rectangle edges."""
    x, y = pt
    return x == 0 or x == nx or y == 0 or y == ny


def _add_rectangle_walk(
    adj: Dict[_Point, List[_Point]],
    start: _Point,
    end: _Point,
    nx: int,
    ny: int,
) -> None:
    """Walk CCW along the rectangle perimeter from *start* to *end*,
    adding each unit-step edge to *adj*.

    Corner vertices are added automatically and become part of the
    boundary cycle.
    """
    if start == end:
        return

    x, y = start
    visited: set[_Point] = set()

    while (x, y) != end:
        pt = (x, y)
        if pt in visited:
            break  # safety: prevent infinite loop
        visited.add(pt)

        # Determine the next step along the CCW perimeter.
        if y == 0 and x < nx:
            nxt = (x + 1, y)  # bottom edge → right
        elif x == nx and y < ny:
            nxt = (x, y + 1)  # right edge → up
        elif y == ny and x > 0:
            nxt = (x - 1, y)  # top edge → left
        elif x == 0 and y > 0:
            nxt = (x, y - 1)  # left edge → down
        else:
            raise RuntimeError(
                f"Cannot continue rectangle walk from ({x},{y}) "
                f"toward {end} (nx={nx}, ny={ny})"
            )

        adj[pt].append(nxt)
        adj[nxt].append(pt)
        x, y = nxt


# ---------------------------------------------------------------------------
# Boundary tracing
# ---------------------------------------------------------------------------


def _shoelace_area(cycle: List[_Point]) -> float:
    """Signed area of a simple polygon via the shoelace formula.

    Positive → CCW, negative → CW.
    """
    n = len(cycle)
    if n < 3:
        return 0.0
    area = 0.0
    for i in range(n):
        x1, y1 = cycle[i]
        x2, y2 = cycle[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return area / 2.0


def _trace_cycle(adj: Dict[_Point, List[_Point]], start: _Point) -> List[_Point]:
    """Walk edges from *start* to build one ordered cycle, consuming
    visited edges from *adj* as we go."""
    cycle: List[_Point] = [start]
    current = start
    prev: Optional[_Point] = None

    while True:
        neighbours = adj.get(current, [])
        if not neighbours:
            break
        # Pick the neighbour we didn't just come from (for proper cycle tracing).
        if len(neighbours) == 1:
            nxt = neighbours[0]
        elif prev is None or neighbours[0] != prev:
            nxt = neighbours[0]
        else:
            nxt = neighbours[1] if len(neighbours) > 1 else neighbours[0]

        # Remove the edge in both directions.
        adj[current].remove(nxt)
        adj[nxt].remove(current)

        if nxt == start:
            break

        cycle.append(nxt)
        prev, current = current, nxt

    return cycle


def _trace_polygon_boundaries(
    edges_1d: Sequence[Edge],
    nx: int,
    ny: int,
) -> List[List[Tuple[float, float]]]:
    """Trace the closed boundary loops of a single polygon.

    Parameters
    ----------
    edges_1d:
        The ``pos`` + ``neg`` edges for this polygon (1-D vertex indices).
    nx, ny:
        Rectangle dimensions.

    Returns
    -------
    List of cycles.  The first cycle is the outer boundary (CCW);
    subsequent cycles are holes (CW).  Each cycle is a list of
    ``(x, y)`` coordinate pairs.
    """
    # --- 1. Build 2-D adjacency -------------------------------------------
    adj: Dict[_Point, List[_Point]] = defaultdict(list)
    for v1, v2 in edges_1d:
        p1 = to_pos(v1)
        p2 = to_pos(v2)
        adj[p1].append(p2)
        adj[p2].append(p1)

    # Ensure deterministic ordering of neighbour lists.
    for pt in adj:
        adj[pt].sort()

    if not adj:
        return []  # degenerate (empty) polygon

    # --- 2. Find connected components, classify as CYCLE or PATH -----------
    visited_verts: set[_Point] = set()
    components: List[Tuple[str, List[_Point]]] = []  # ("cycle"|"path", verts)

    for pt in adj:
        if pt in visited_verts:
            continue
        # BFS to collect this component.
        stack = [pt]
        comp_verts: List[_Point] = []
        while stack:
            v = stack.pop()
            if v in visited_verts:
                continue
            visited_verts.add(v)
            comp_verts.append(v)
            for nb in adj.get(v, []):
                if nb not in visited_verts:
                    stack.append(nb)

        # Classify by degree pattern.
        odd_verts = [v for v in comp_verts if len(adj[v]) % 2 == 1]
        if not odd_verts:
            components.append(("cycle", comp_verts))
        else:
            components.append(("path", comp_verts))

    # --- 3. Connect open paths via rectangle perimeter ---------------------
    boundary_endpoints: List[Tuple[_Point, int]] = []  # (pt, comp_index)
    for idx, (kind, verts) in enumerate(components):
        if kind != "path":
            continue
        for v in verts:
            if len(adj[v]) == 1 and _is_on_boundary(v, nx, ny):
                boundary_endpoints.append((v, idx))

    if boundary_endpoints:
        boundary_endpoints.sort(
            key=lambda item: _perimeter_position(item[0], nx, ny)
        )
        unique_comp_ids = sorted({cid for _, cid in boundary_endpoints})

        if len(unique_comp_ids) == 1 and len(boundary_endpoints) == 2:
            # Single-path polygon: connect the two endpoints via the
            # *shorter* arc along the perimeter.
            (ep1, _), (ep2, _) = boundary_endpoints[0], boundary_endpoints[1]
            dist_ccw = _perimeter_distance(ep1, ep2, nx, ny)
            dist_cw = 2 * (nx + ny) - dist_ccw
            if dist_ccw <= dist_cw:
                _add_rectangle_walk(adj, ep1, ep2, nx, ny)
            else:
                _add_rectangle_walk(adj, ep2, ep1, nx, ny)
        else:
            # Multi-path polygon: connect consecutive endpoints that
            # belong to *different* path components.
            n_eps = len(boundary_endpoints)
            for i in range(n_eps):
                v_curr, cid_curr = boundary_endpoints[i]
                v_next, cid_next = boundary_endpoints[(i + 1) % n_eps]
                if cid_curr != cid_next:
                    _add_rectangle_walk(adj, v_curr, v_next, nx, ny)

    # --- 4. Trace all cycles from the completed graph ----------------------
    # After adding rectangle edges, everything should be degree-2 cycles.
    cycles_2d: List[List[_Point]] = []
    remaining = {pt: list(nbs) for pt, nbs in adj.items() if nbs}
    while remaining:
        start = next(iter(remaining))
        cycle = _trace_cycle(remaining, start)  # type: ignore[arg-type]
        # Clean up empty entries.
        for pt in cycle:
            if pt in remaining and not remaining[pt]:
                del remaining[pt]
        if len(cycle) >= 3:
            cycles_2d.append(cycle)

    if not cycles_2d:
        return []

    # --- 5. Classify outer vs holes, orient --------------------------------
    areas = [_shoelace_area(c) for c in cycles_2d]
    outer_idx = int(max(range(len(areas)), key=lambda i: abs(areas[i])))

    result: List[List[Tuple[float, float]]] = []
    for i, cycle in enumerate(cycles_2d):
        area = areas[i]
        if i == outer_idx:
            # Outer boundary: ensure CCW (positive area).
            if area < 0:
                cycle = list(reversed(cycle))
        else:
            # Hole: ensure CW (negative area).
            if area > 0:
                cycle = list(reversed(cycle))
        result.append([(float(x), float(y)) for x, y in cycle])

    # Put outer boundary first.
    [result[0], result[outer_idx]] = [result[outer_idx], result[0]]
    return result


# ---------------------------------------------------------------------------
# Public drawing functions
# ---------------------------------------------------------------------------


def draw_carpet_polygons(
    nx: int,
    ny: int,
    palette: Optional[Palette] = None,
    ax: object = None,
    edge_color: str = "#333333",
    edge_width: float = 0.5,
) -> object:
    """Draw the carpet tiling as filled polygons coloured by depth.

    Parameters
    ----------
    nx, ny:
        Coprime rectangle dimensions.
    palette:
        List of colour strings.  Polygon at depth *d* uses
        ``palette[d % len(palette)]``.  Defaults to ``DEFAULT_PALETTE``.
    ax:
        Optional matplotlib ``Axes``.  Created if not provided.
    edge_color:
        Colour for polygon boundary strokes (or ``None`` to disable).
    edge_width:
        Line width for polygon boundary strokes.

    Returns
    -------
    The matplotlib ``Axes``.
    """
    if ax is None:
        _, ax = _plt.subplots()
    if palette is None:
        palette = DEFAULT_PALETTE

    result: ColorizedCarpetResult = colorized_carpet(nx, ny)

    for rep_vertex, edge_data in result.polygon_edge_data.items():
        depth = result.polygon_depths.get(rep_vertex, -1)
        colour = palette[depth % len(palette)]

        all_edges = edge_data.get("pos", []) + edge_data.get("neg", [])
        cycles = _trace_polygon_boundaries(all_edges, nx, ny)

        if not cycles:
            continue

        # Build a matplotlib Path (outer + holes).
        # Note: CLOSEPOLY ignores its vertex but still needs one for
        # array-length parity — use (0,0) as a dummy.
        outer = cycles[0]
        holes = cycles[1:]

        vertices: List[Tuple[float, float]] = list(outer)
        codes: List[int] = [int(_mpath.Path.MOVETO)]
        codes.extend([int(_mpath.Path.LINETO)] * (len(outer) - 1))
        codes.append(int(_mpath.Path.CLOSEPOLY))
        vertices.append((0.0, 0.0))  # dummy for CLOSEPOLY

        for hole in holes:
            vertices.extend(hole)
            codes.append(int(_mpath.Path.MOVETO))
            codes.extend([int(_mpath.Path.LINETO)] * (len(hole) - 1))
            codes.append(int(_mpath.Path.CLOSEPOLY))
            vertices.append((0.0, 0.0))  # dummy for CLOSEPOLY

        path = _mpath.Path(vertices, codes)
        patch = _mpatches.PathPatch(
            path,
            facecolor=colour,
            edgecolor=edge_color,
            linewidth=edge_width,
        )
        ax.add_patch(patch)  # type: ignore[union-attr]

    ax.set_xlim(0, nx)  # type: ignore[union-attr]
    ax.set_ylim(0, ny)  # type: ignore[union-attr]
    ax.set_aspect("equal")  # type: ignore[union-attr]
    ax.set_axis_off()  # type: ignore[union-attr]
    return ax


def draw_carpet_graph(
    nx: int,
    ny: int,
    ax: object = None,
    component_palette: Optional[Palette] = None,
    line_width: float = 1.0,
) -> object:
    """Draw the carpet-graph edges, colouring each connected component
    distinctly.

    Parameters
    ----------
    nx, ny:
        Coprime rectangle dimensions.
    ax:
        Optional matplotlib ``Axes``.  Created if not provided.
    component_palette:
        Colours for connected components (cycled if too few).
        Defaults to ``DEFAULT_PALETTE``.
    line_width:
        Line width for edges.

    Returns
    -------
    The matplotlib ``Axes``.
    """
    if ax is None:
        _, ax = _plt.subplots()
    if component_palette is None:
        component_palette = DEFAULT_PALETTE

    cg = carpet_graph(nx, ny)
    for i, comp in enumerate(_nx.connected_components(cg)):
        colour = component_palette[i % len(component_palette)]
        for v1, v2 in cg.edges(comp):
            p1 = to_pos(v1)
            p2 = to_pos(v2)
            ax.plot(  # type: ignore[union-attr]
                [p1[0], p2[0]],
                [p1[1], p2[1]],
                color=colour,
                linewidth=line_width,
                solid_capstyle="round",
            )

    ax.set_xlim(0, nx)  # type: ignore[union-attr]
    ax.set_ylim(0, ny)  # type: ignore[union-attr]
    ax.set_aspect("equal")  # type: ignore[union-attr]
    ax.set_axis_off()  # type: ignore[union-attr]
    return ax
