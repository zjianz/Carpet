# Carpet

Generate intricate geometric tilings from coprime integer pairs.

Inspired by a pen-and-paper game: draw a rectangular grid with coprime
width and height, trace diagonal lines bouncing off walls, and skip every
second step. The result is a beautiful "carpet" of interlocking curves and
polygonal regions.

## Install

```bash
pip install -r requirements.txt
```

## Quick start

### Draw a carpet

```python
from carpet import draw_carpet_polygons

# Show the tiling with default colours.
draw_carpet_polygons(25, 33)
```

### Work with the graph

```python
from carpet import carpet_graph
import networkx as nx

# nx, ny must be coprime
g = carpet_graph(25, 28)
print(f"Graph has {g.number_of_nodes()} nodes, {g.number_of_edges()} edges")
print(f"Connected components: {nx.number_connected_components(g)}")
```

### Use the CLI

```bash
# Draw polygons and show interactively.
python -m carpet 25 33

# Save to a file.
python -m carpet 25 33 -o carpet.png --dpi 150

# Draw the carpet-graph edges instead of filled faces.
python -m carpet 25 33 --graph -o graph.png

# Use a different colour palette.
python -m carpet 25 33 -p pastel -o pastel.png
python -m carpet 25 33 --palette-cmap plasma:8 -o plasma.png

# List available palettes.
python -m carpet --list-palettes
```

## Colour palettes

| Palette | Colours | Description |
|---|---|---|
| `default` | 10 | Tableau-10 — colourblind-friendly |
| `pastel` | 10 | Softer, desaturated variants |
| `high_contrast` | 2 | Black & white for depth-based 2-colouring |
| `warm` | 6 | Sunset reds, oranges, yellows |
| `cool` | 6 | Ocean blues, teals, greens |
| `earth` | 6 | Natural browns, ochres, sage greens |
| `mono` | 8 | Smooth grayscale gradient |

Create custom palettes from any matplotlib colormap:

```python
from carpet import from_colormap, register_palette, draw_carpet_polygons

pal = from_colormap("viridis", 8)
register_palette("viridis8", pal)
draw_carpet_polygons(25, 33, palette=pal)
```

## Project structure

- `carpet/` — the Python package
  - `core.py` — carpet graph construction
  - `geometry.py` — coordinate ↔ index conversions
  - `polygon.py` — polygon extraction and depth assignment
  - `visualize.py` — matplotlib drawing
  - `palette.py` — colour palette system
  - `utils.py` — utilities
- `examples/` — example scripts
- `tests/` — unit tests
- `reference/` — original Mathematica notebook
- `project.md` — full mathematical documentation
