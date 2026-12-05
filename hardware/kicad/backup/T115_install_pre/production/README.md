# LinkNode Rev 1: fabrication and assembly files (PCBWay)

Made by `hardware/tools/t86_fab.py` from `hardware/kicad/linknode.kicad_pcb` and `linknode.kicad_sch`. Re-run it after any
board change; do not edit these files by hand.

## Files

| File | What |
|---|---|
| `linknode_gerbers_drill.zip` | Everything PCBWay needs for the bare board: the `gerbers/` and `drill/` folders below, flattened |
| `gerbers/` | RS-274X (X2), Protel extensions: F.Cu `.gtl`, In1.Cu `.g1`, In2.Cu `.g2`, B.Cu `.gbl`, masks `.gts/.gbs`, pastes `.gtp/.gbp`, silks `.gto/.gbo`, outline `.gm1`, job file `.gbrjob`. Zones refilled on export; silkscreen clipped by the mask openings |
| `drill/` | Excellon, mm: `linknode-PTH.drl` (567 holes), `linknode-NPTH.drl` (8 holes: 4 × M3 mounting, USB-C and microSD locating pegs), Gerber X2 drill maps |
| `linknode_bom_pcbway.csv` | BOM in PCBWay's template columns, with LCSC part numbers: 90 lines, 298 parts |
| `linknode_pos.csv` | Pick and place, both sides, mm, origin = KiCad page origin, 298 parts (same set as the BOM) |

## PCB order settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | 80 × 74 mm (board B, power-first layout) |
| Thickness | 1.6 mm |
| Stack-up | **PCBWay standard** (no impedance control): the layout is sized for 7628 prepreg 0.1855 mm, Er 4.74, 1 oz copper (T79) |
| Copper | 1 oz outer, 1 oz inner |
| Min track / spacing | 0.12 mm / 0.12 mm (order 4/4 mil) |
| Min hole / via | 0.2 mm drill, 0.5 mm pad (0.15 mm annular ring, PCBWay standard) |
| Vias | Tented both sides (no via in pad) |
| Surface finish | ENIG (0.35 mm-pitch RV1106 QFN) |
| Solder mask / silkscreen | Green / white (any; not a design constraint) |

## Assembly notes

- Both sides: 121 parts on top (incl. 3 through-hole: J2, J3, J4), 177 on the bottom.
- **Not fitted (DNP):** R26, R27, R403. They are not in the BOM or the placement file, and the stencil has no paste on their pads.
- **Consigned part:** U701, Heltec HT-HC01 V2 HaLow module (902–928 MHz). LCSC does not stock it; it is bought from Heltec and sent to PCBWay.
- Not on the board: the 18650 cells, solar panel, antennas and U.FL pigtails, microSD card.
- Rotations are KiCad's footprint rotations; PCBWay's engineers check them against the parts.
- Prices in `docs/reports/cost/` are from 2026-11-23 (mid-routing). Get a new quote with these files before ordering.
