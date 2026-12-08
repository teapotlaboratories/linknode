# PCBWay Fabrication Toolkit (generation code only)

Copied unchanged from https://github.com/pcbway/PCBWay-Plug-in-for-Kicad, commit d15ae69 (2026-03-31), MIT licence (`LICENSE`):
`process.py`, `config.py`, `utils.py`. This is the code that made the PlantPal Gerber zip that PCBWay accepted
(Gerbers `.gbr`, Excellon drill, `PCBWay_netlist.ipc`, `PCBWay_bom.csv`, `PCBWay_positions.csv`).

`hardware/tools/t86_fab.py` runs it on a temporary copy of the board without the KiCad window. The plugin's window and
upload code (`plugin.py`, `thread.py`) is left out, so nothing here uploads anything.
