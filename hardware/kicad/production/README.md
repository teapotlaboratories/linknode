# LinkNode Rev 1: fabrication and assembly files (PCBWay)

Made by `hardware/tools/t86_fab.py` from `hardware/kicad/linknode.kicad_pcb` and `linknode.kicad_sch`. Re-run it after any
board change; do not edit these files by hand.

## Files

Same set and names as the PlantPal production folder that PCBWay accepted (owner 2026-12-07, T127).

| File | What |
|---|---|
| `TeapotlabsLinknode_Gerber.zip` | Made by PCBWay's own KiCad plugin code (Fabrication Toolkit, `hardware/tools/pcbway_toolkit`): Gerbers `linknode-*.gbr` (X2, zones refilled, silkscreen clipped by the mask openings), Excellon drill `linknode-PTH.drl` / `linknode-NPTH.drl`, `PCBWay_netlist.ipc` (IPC-356 netlist for the electrical test), `PCBWay_bom.csv`, `PCBWay_positions.csv`. **Origin = bottom-left corner of the board** (KiCad aux origin), as in the CPL |
| `TeapotlabsLinknode_BOM.csv` | BOM in the PlantPal columns: manufacturer, part number, description, distributor (LCSC, or Heltec for U701), distributor part number, product link, datasheet link; plus a ship-loose line (J2 plug) and one DNP line |
| `TeapotlabsLinknode_CPL.csv` | Pick and place, both sides, mm, fitted parts only (same set as the BOM). Origin = bottom-left corner of the board; X right, Y up; bottom-side positions seen from the top |
| `TeapotlabsLinknode_ManufacturingInfo.txt` | Board spec, stack-up, order (5 PCBs, assemble 2) and the special assembly notes below, in short |
| `TeapotlabsLinknode_InteractiveBOM.html` | Interactive BOM (InteractiveHtmlBom): click a line to see where the parts go, both sides |
| `TeapotlabsLinknode_Assembly.zip` | Assembly drawings (`AssemblyTop.pdf`, `AssemblyBottom.pdf` mirrored: every reference designator on the Fab layer, pads sketched, DNP crossed out), top and bottom renders (`AssemblyTop.png`, `AssemblyBottom.png`), the interactive BOM and the manufacturing info |

Upload to PCBWay: the Gerber zip for the PCB; the BOM, the CPL and the Assembly zip for the assembly. Paste the
special notes from `TeapotlabsLinknode_ManufacturingInfo.txt` into the order's notes box.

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

**Order them as standard vias, left open: no solder mask, no filling or capping** (owner 2026-12-05: cheapest option; PCBWay engineering 2026-12-08: vias inside pads can only be open, T130). The Gerber mask layers may still cover the far side of a few of these holes; PCBWay opens them. Some solder may wick into these 0.2 mm holes: please inspect the 0402 parts above after reflow for lifted ends.

## Panel and assembly notes

- **Rails:** please add process rails with fiducials and tooling holes: **≥ 5 mm rails on the top and bottom edges**, with a ≥ 2 mm routed gap and mouse bites. The board itself has no fiducials. Connectors overhang the bottom and left edges (J401 0.94 mm, J3 0.49 mm, J1 0.40 mm, J2 0.12 mm), so no V-score on those edges. **Breakaway tabs on the bottom edge only at x < 9.5 mm or x > 58.5 mm** (CPL coordinates): J2, SW1, J1 and J401 sit on that edge from x 10 to 57.7 mm, and a tab nub there could not be sanded off.
- **Stencil:** 0.10 mm. At 0.12 mm, 148 apertures fall below a 0.66 area ratio (RV1106 0.35 mm pitch); at 0.10 mm all pass.
- **Bottom side:** positions in the CPL are seen from the top (X not mirrored). Rotations are KiCad footprint rotations; PCBWay's engineers check them against the parts and the assembly drawings.
- Both sides: 122 parts on top (incl. 3 through-hole: J2, J3, J4), 181 on the bottom.
- **Not fitted (DNP):** R26, R27, R403. They are one DNP line in the BOM, not in the CPL, and the stencil has no paste on their pads.
- **U701 centre pads:** the two large GND pads under the HaLow module are printed through 2 × 2 windows each (about 45–50 % of the pad area), not full pads.
- **J1 (USB-C):** the 4 plated shell legs have no paste : please hand-solder them after reflow. The signal pads are SMD.
- **U701, Heltec HT-HC01 V2 HaLow module (902–928 MHz):** LCSC does not stock it. PCBWay buys it from Heltec with the rest of the parts (owner 2026-12-07): https://heltec.org/project/ht-hc01-v2-wifi-halow-module/ (choose the 902–928 MHz option). The link is also in the BOM (Distributor Link).
- **J2 plug, ship loose (owner 2026-12-08, T128):** the screw plug for J2 (Kefa KF2EDGK-3.81-2P, LCSC C440858) is the BOM line `J2-PLUG`, type "Ship loose". PCBWay buys 1 per assembled board and ships it loose with the boards: not soldered, not pushed into J2, no CPL row. PCBWay fits only the J2 header.
- Not on the board: the 18650 cells, solar panel, antennas and U.FL pigtails, microSD card.
- **First order (owner 2026-12-07): 5 PCBs, assemble 2.** PCBWay makes at least 5 bare boards; please assemble 2 of them and ship the other 3 bare. All parts are sourced by PCBWay (turnkey), including 2 × HT-HC01 V2 (902–928 MHz) from Heltec.
- PCBWay calculator 2026-12-07 (T127): PCB ENIG ×5 $62.04, stencil $15.00, turnkey assembly ×2 $143.02; parts are priced in PCBWay's BOM review. Prices in `docs/reports/cost/` are from 2026-11-23 (mid-routing).
- LCSC stock checked 2026-12-07: every line in stock. Two Samsung capacitors that ran out were replaced by FH parts with the same value, voltage, size, dielectric and tolerance (BOM lines 6 and 14: C38898, C192432).
