"""
Carpet — generate intricate geometric tilings from coprime integer pairs.

Based on a middle-school pen-and-paper game: draw a rectangular grid with
coprime width and height, trace diagonal lines with a reflection rule,
skipping every second step. The resulting pattern forms a "carpet" of
interlocking paths and polygonal regions.
"""

MAXLEN = 10000

from carpet.core import carpet_graph, carpet_list, dual_graph
from carpet.geometry import Edge, PositionEdge, flip_edge, flip_edge_p, from_pos, to_pos
from carpet.palette import (
    COOL_PALETTE,
    DEFAULT_PALETTE,
    EARTH_PALETTE,
    HIGH_CONTRAST_PALETTE,
    MONO_PALETTE,
    PASTEL_PALETTE,
    WARM_PALETTE,
    Palette,
    create_palette,
    from_colormap,
    get_palette,
    list_palettes,
    register_palette,
)
from carpet.polygon import (
    ColorizedCarpetResult,
    colorized_carpet,
    polygon_carpet_graph,
)
from carpet.visualize import draw_carpet_graph, draw_carpet_polygons

__all__ = [
    "MAXLEN",
    # core
    "carpet_list",
    "carpet_graph",
    "dual_graph",
    # geometry
    "Edge",
    "PositionEdge",
    "to_pos",
    "from_pos",
    "flip_edge",
    "flip_edge_p",
    # polygon
    "polygon_carpet_graph",
    "colorized_carpet",
    "ColorizedCarpetResult",
    # palette
    "Palette",
    "DEFAULT_PALETTE",
    "PASTEL_PALETTE",
    "HIGH_CONTRAST_PALETTE",
    "WARM_PALETTE",
    "COOL_PALETTE",
    "EARTH_PALETTE",
    "MONO_PALETTE",
    "create_palette",
    "from_colormap",
    "get_palette",
    "list_palettes",
    "register_palette",
    # visualize
    "draw_carpet_polygons",
    "draw_carpet_graph",
]
