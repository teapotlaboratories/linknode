# LinkNode Rev 1: fabrication and assembly files (PCBWay)

Made by `hardware/tools/t86_fab.py` from `hardware/kicad/linknode.kicad_pcb` and `linknode.kicad_sch`. Re-run it after any
board change; do not edit these files by hand.

## Files

| File | What |
|---|---|
| `linknode_gerbers_drill.zip` | Everything PCBWay needs for the bare board: the `gerbers/` and `drill/` folders below, flattened |
| `gerbers/` | RS-274X (X2), Protel extensions: F.Cu `.gtl`, In1.Cu `.g1`, In2.Cu `.g2`, B.Cu `.gbl`, masks `.gts/.gbs`, pastes `.gtp/.gbp`, silks `.gto/.gbo`, outline `.gm1`, job file `.gbrjob`. Zones refilled on export; silkscreen clipped by the mask openings. **Origin = bottom-left corner of the board**, as in the drill and placement files |
| `drill/` | Excellon, mm: `linknode-PTH.drl` (737 holes: 710 vias and 27 component holes), `linknode-NPTH.drl` (8 holes: 4 × M3 mounting, USB-C and microSD locating pegs), Gerber X2 drill maps. Same origin as the Gerbers |
| `linknode_bom_pcbway.csv` | BOM in PCBWay's template columns, with LCSC part numbers: 90 lines, 303 parts |
| `linknode_pos.csv` | Pick and place, both sides, mm, 303 parts (same set as the BOM). **Origin = bottom-left corner of the board** (KiCad auxiliary origin at the board corner), the same origin as the Gerbers and drill files; X right, Y up |
| `linknode_assembly_top.pdf` | Assembly drawing, top: every reference designator on the F.Fab layer, pads sketched, DNP parts crossed out |
| `linknode_assembly_bottom.pdf` | Assembly drawing, bottom, **mirrored** (seen from the bottom side) |

## PCB order settings

| Setting | Value |
|---|---|
| Layers | 4 |
| Size | 80 × 74 mm (board B, power-first layout) |
| Thickness | 1.6 mm |
| Stack-up | **PCBWay standard** (no impedance control): the layout is sized for 7628 prepreg 0.1855 mm, Er 4.74, 1 oz copper (T79) |
| Copper | 1 oz outer, 1 oz inner |
| Min track / spacing | 0.12 mm / 0.12 mm: order **4/4 mil** (below PCBWay's 5/5 standard, so expect a surcharge) |
| Min hole / via | 0.2 mm drill, 0.5 mm pad (0.15 mm annular ring) |
| Vias | Tented both sides, **except the vias inside pads listed below** |
| Surface finish | ENIG (0.35 mm-pitch RV1106 QFN) |
| Solder mask / silkscreen | Green / white (any; not a design constraint) |
| Solder mask dams | Keep the dams between the U100 pads (0.17 mm pad gap, 0 mask expansion) if the process allows ≥ 0.07 mm; gang relief over the U100 pad rows is acceptable |

### Vias inside pads

The drill holes of these vias are inside solder-paste pads, so solder can wick into them during reflow:

- U100 exposed pad (one paste window)
- C4.2, C13.2, C202.2, R2.2, R10.2
- U10.2 and R100.2 (one shared via), U21.2 and C200.2 (one shared via), Q2.3, L11.2
- J1001 MP

**Order them as standard vias: unfilled, tented from the bottom** (owner 2026-12-05: cheapest option; no via-in-pad filling). Some solder may wick into these 0.2 mm holes: please inspect the 0402 parts above after reflow for lifted ends.

## Panel and assembly notes

- **Rails:** please add process rails with fiducials and tooling holes: **≥ 5 mm rails on the top and bottom edges**, with a ≥ 2 mm routed gap and mouse bites. The board itself has no fiducials. Connectors overhang the bottom and left edges (J401 0.94 mm, J3 0.49 mm, J1 0.40 mm, J2 0.12 mm), so no V-score on those edges. **Breakaway tabs on the bottom edge only at x < 9.5 mm or x > 58.5 mm** (placement-file coordinates): J2, SW1, J1 and J401 sit on that edge from x 10 to 57.7 mm, and a tab nub there could not be sanded off.
- **Stencil:** 0.10 mm. At 0.12 mm, 148 apertures fall below a 0.66 area ratio (RV1106 0.35 mm pitch); at 0.10 mm all pass.
- **Bottom side:** positions in the placement file are seen from the top (X not mirrored). Rotations are KiCad footprint rotations; PCBWay's engineers check them against the parts and the assembly drawings.
- Both sides: 122 parts on top (incl. 3 through-hole: J2, J3, J4), 181 on the bottom.
- **Not fitted (DNP):** R26, R27, R403. They are not in the BOM or the placement file, and the stencil has no paste on their pads.
- **U701 centre pads:** the two large GND pads under the HaLow module are printed through 2 × 2 windows each (about 45–50 % of the pad area), not full pads.
- **J1 (USB-C):** the 4 plated shell legs have no paste (BOM type "Hybrid"): please hand-solder them after reflow. The signal pads are SMD.
- **Consigned part:** U701, Heltec HT-HC01 V2 HaLow module (902–928 MHz). LCSC does not stock it; it is bought from Heltec and sent to PCBWay.
- **J2 plug not in the BOM:** the screw plug for J2 (Kefa KF2EDGK-3.81-2P, LCSC C440858) is bought separately and shipped with the board; PCBWay fits only the J2 header.
- Not on the board: the 18650 cells, solar panel, antennas and U.FL pigtails, microSD card.
- Prices in `docs/reports/cost/` are from 2026-11-23 (mid-routing). Get a new quote with these files before ordering.
