"""
CLI entry point for the carpet package.

Usage::

    python -m carpet <nx> <ny>                  draw polygons, show interactively
    python -m carpet <nx> <ny> -o out.png       save figure to file
    python -m carpet <nx> <ny> --graph          draw carpet graph edges
    python -m carpet <nx> <ny> -p pastel        use a named palette
    python -m carpet --list-palettes            list available palettes
"""

from __future__ import annotations

import argparse
import math
import sys
from typing import Optional, Sequence


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = argparse.ArgumentParser(
        prog="python -m carpet",
        description="Draw carpet tilings from coprime integer pairs.",
    )

    # Positional arguments (optional when --list-palettes is used).
    parser.add_argument(
        "nx",
        nargs="?",
        type=int,
        default=None,
        help="rectangle width (must be coprime with ny)",
    )
    parser.add_argument(
        "ny",
        nargs="?",
        type=int,
        default=None,
        help="rectangle height (must be coprime with nx)",
    )

    # Output / mode flags.
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        default=None,
        metavar="PATH",
        help="save figure to file instead of showing interactively",
    )
    parser.add_argument(
        "--graph",
        action="store_true",
        default=False,
        help="draw carpet-graph edges instead of filled polygons",
    )
    parser.add_argument(
        "--list-palettes",
        action="store_true",
        default=False,
        help="list available palette names and exit",
    )

    # Palette options.
    pal_group = parser.add_argument_group("palette options")
    pal_group.add_argument(
        "-p",
        "--palette",
        type=str,
        default="default",
        metavar="NAME",
        help=(
            "named palette: default, pastel, high_contrast, "
            "warm, cool, earth, mono, or custom-registered"
        ),
    )
    pal_group.add_argument(
        "--palette-cmap",
        type=str,
        default=None,
        metavar="CMAP:N",
        help=(
            "sample N colours from a matplotlib colormap. "
            "Common cmaps: viridis, plasma, magma, inferno, "
            "cividis, turbo, coolwarm, Spectral. "
            "Usage: '--palette-cmap viridis:8'"
        ),
    )

    # Rendering options.
    rend_group = parser.add_argument_group("rendering options")
    rend_group.add_argument(
        "--dpi",
        type=int,
        default=150,
        help="output resolution in dots per inch (default: 150)",
    )
    rend_group.add_argument(
        "--figsize",
        type=int,
        nargs=2,
        default=[8, 8],
        metavar=("W", "H"),
        help="figure size in inches (default: 8 8)",
    )
    rend_group.add_argument(
        "--no-edge",
        action="store_true",
        default=False,
        help="hide polygon boundary strokes",
    )

    args = parser.parse_args(argv)

    # --list-palettes
    if args.list_palettes:
        from carpet.palette import list_palettes as _list_palettes

        names = _list_palettes()
        print("Available palettes:")
        for name in sorted(names):
            print(f"  {name}")
        return

    # Require nx, ny for drawing modes.
    if args.nx is None or args.ny is None:
        parser.error("nx and ny are required (unless --list-palettes)")

    nx: int = args.nx
    ny: int = args.ny

    # Validate coprime.
    if math.gcd(nx, ny) != 1:
        print(
            f"error: nx={nx} and ny={ny} are not coprime "
            f"(gcd={math.gcd(nx, ny)}).  "
            f"Carpet tilings require coprime dimensions.",
            file=sys.stderr,
        )
        sys.exit(1)

    # Resolve palette.
    palette = _resolve_palette(args)

    # Choose renderer.
    import matplotlib.pyplot as _plt

    fig, ax = _plt.subplots(figsize=tuple(args.figsize))

    if args.graph:
        from carpet.visualize import draw_carpet_graph as _draw

        _draw(nx, ny, ax=ax, component_palette=palette)
    else:
        from carpet.visualize import draw_carpet_polygons as _draw

        edge_color = "none" if args.no_edge else "#333333"
        _draw(nx, ny, palette=palette, ax=ax, edge_color=edge_color)

    ax.set_title(f"Carpet ({nx}, {ny})")  # type: ignore[union-attr]
    fig.tight_layout()

    if args.output:
        fig.savefig(args.output, dpi=args.dpi)
        print(f"Saved {args.output}")
    else:
        _plt.show()

    _plt.close(fig)


def _resolve_palette(args: argparse.Namespace):
    """Resolve the palette from CLI arguments."""
    from carpet.palette import DEFAULT_PALETTE, get_palette, from_colormap

    # --palette-cmap takes priority.
    if args.palette_cmap:
        cmap_spec = args.palette_cmap
        if ":" in cmap_spec:
            cmap_name, n_str = cmap_spec.rsplit(":", 1)
            try:
                n = int(n_str)
            except ValueError:
                print(
                    f"error: invalid palette-cmap spec '{cmap_spec}' "
                    f"(expected 'name:N')",
                    file=sys.stderr,
                )
                sys.exit(1)
        else:
            cmap_name, n = cmap_spec, 10
        return from_colormap(cmap_name, n)

    # Named palette.
    pal = get_palette(args.palette)
    if pal is not None:
        return pal

    print(
        f"warning: palette '{args.palette}' not found, using default",
        file=sys.stderr,
    )
    return DEFAULT_PALETTE


if __name__ == "__main__":
    main()
