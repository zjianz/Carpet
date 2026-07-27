"""
Color palette system for carpet polygon visualization.

Provides built-in palettes, creation from matplotlib colormaps,
and a named registry for storing and retrieving palettes.
"""

from typing import Dict, List, Optional, Sequence

# A palette is an ordered list of colour strings (hex codes or named colours).
Palette = List[str]

# ---------------------------------------------------------------------------
# Built-in palettes
# ---------------------------------------------------------------------------

# Tableau-10: 10 visually distinct, colourblind-friendly colours.
# https://www.tableau.com/about/blog/2016/7/colors-upgrade-tableau-10-56782
DEFAULT_PALETTE: Palette = [
    "#1f77b4",  # blue
    "#ff7f0e",  # orange
    "#2ca02c",  # green
    "#d62728",  # red
    "#9467bd",  # purple
    "#8c564b",  # brown
    "#e377c2",  # pink
    "#7f7f7f",  # grey
    "#bcbd22",  # olive
    "#17becf",  # cyan
]

# Softer, desaturated variants for when subtlety is desired.
PASTEL_PALETTE: Palette = [
    "#aec7e8",
    "#ffbb78",
    "#98df8a",
    "#ff9896",
    "#c5b0d5",
    "#c49c94",
    "#f7b6d2",
    "#c7c7c7",
    "#dbdb8d",
    "#9edae5",
]

# High-contrast pair for depth-based 2-colour schemes.
HIGH_CONTRAST_PALETTE: Palette = [
    "#ffffff",  # white
    "#000000",  # black
]

# Warm sunset tones — reds, oranges, yellows.
WARM_PALETTE: Palette = [
    "#d73027",  # deep red
    "#f46d43",  # orange-red
    "#fdae61",  # orange
    "#fee090",  # pale orange
    "#ffffbf",  # light yellow
    "#e0c85c",  # golden
]

# Cool ocean tones — blues, teals, greens.
COOL_PALETTE: Palette = [
    "#253494",  # deep navy
    "#2c7fb8",  # medium blue
    "#41b6c4",  # teal
    "#7fcdbb",  # seafoam
    "#c7e9b4",  # pale green
    "#edf8b1",  # light yellow-green
]

# Natural earth tones — browns, greens, terracotta.
EARTH_PALETTE: Palette = [
    "#8c510a",  # dark brown
    "#bf812d",  # ochre
    "#dfc27d",  # tan
    "#80cdc1",  # sage green
    "#35978f",  # teal green
    "#01665e",  # deep forest
]

# Smooth grayscale gradient.
MONO_PALETTE: Palette = [
    "#0b0b0b",
    "#2a2a2a",
    "#4d4d4d",
    "#737373",
    "#999999",
    "#bfbfbf",
    "#d9d9d9",
    "#f5f5f5",
]

# ---------------------------------------------------------------------------
# Palette registry
# ---------------------------------------------------------------------------

_registry: Dict[str, Palette] = {
    "default": DEFAULT_PALETTE,
    "pastel": PASTEL_PALETTE,
    "high_contrast": HIGH_CONTRAST_PALETTE,
    "warm": WARM_PALETTE,
    "cool": COOL_PALETTE,
    "earth": EARTH_PALETTE,
    "mono": MONO_PALETTE,
}


def register_palette(name: str, palette: Palette) -> None:
    """Store *palette* under *name* so it can be retrieved later."""
    _registry[name] = palette


def get_palette(name: str) -> Optional[Palette]:
    """Return a previously registered palette, or ``None`` if unknown."""
    return _registry.get(name)


def list_palettes() -> List[str]:
    """Return the names of all registered palettes."""
    return list(_registry.keys())


# ---------------------------------------------------------------------------
# Palette creation
# ---------------------------------------------------------------------------


def from_colormap(
    name: str,
    n: int,
    reverse: bool = False,
) -> Palette:
    """Sample *n* evenly-spaced colours from a matplotlib colormap.

    Parameters
    ----------
    name:
        Any named matplotlib colormap (``'viridis'``, ``'plasma'``, …).
    n:
        Number of colours to sample.
    reverse:
        If ``True``, reverse the order of the sampled colours.
    """
    import matplotlib.colors as _mcolors
    import matplotlib.pyplot as _plt

    cmap = _plt.get_cmap(name)
    indices = [i / max(n - 1, 1) for i in range(n)]
    if reverse:
        indices = list(reversed(indices))
    return [
        _mcolors.to_hex(cmap(i), keep_alpha=False)  # type: ignore[arg-type]
        for i in indices
    ]


def create_palette(n: int, base: str = "default") -> Palette:
    """Create a palette of *n* colours from a base palette name.

    If the base palette has fewer than *n* colours it is cycled
    (repeated) to reach the requested length.  If it has too many,
    only the first *n* are returned.
    """
    base_palette = get_palette(base)
    if base_palette is None:
        base_palette = DEFAULT_PALETTE
    result: List[str] = []
    while len(result) < n:
        result.extend(base_palette)
    return result[:n]
