# PCBWay: limits, stack-up and prices learned on LinkNode Rev 1

The owner orders from **PCBWay** (owner 2026-11-25: "im using pcbway"), with **PCBWay's default stack-up and no impedance
control** (owner 2026-11-26: "lets use pcbway default stackup, or if we can change our layout to match theirs without
impedance control"). Parts still come from **LCSC** (every BOM line has an `LCSC` field `Cxxxxx`). Aim for PCBWay's
cheapest standard process: anything below these limits costs extra. Re-check the pages before ordering: PCBWay changes
them.

## Process limits (PCBWay pages read 2026-12-04)

Sources: https://www.pcbway.com/capabilities.html, https://www.pcbway.com/pcb_prototype/Annular_rings.html,
PCB_Solder_mask.html, PCB_Silkscreen.html.

| Item | Standard (no surcharge) | Notes |
|---|---|---|
| Trace / space | 4/4 mil (0.10 mm) is listed as standard; the advanced table puts 1 oz outer at ≥ 4/5 mil "normal", 4/4 "medium" | Rev 1 used 0.12/0.12 mm and was quoted at 4/4 mil. **5/5 mil (0.127 mm) or wider is the safe cheapest choice.** 3/3 mil quoted $307 vs $57 (qty 10). |
| Drill | ≥ 0.2 mm | < 0.2 mm costs extra (0.15 mm hole quoted $368 vs $57, qty 10). |
| Via annular ring | 0.15 mm "typically" (6 mil); advanced table ≥ 5 mil normal / ≥ 4 mil medium | Rev 1 vias: 0.2 drill / 0.5 pad (0.15 ring), T108. |
| Component-hole ring | ≥ 10 mil (0.25 mm) | Advanced table, normal tier. |
| Via hole-to-hole | ≥ 11 mil (0.28 mm) | |
| Copper to board edge | ≥ 0.25 mm (normal) | LinkNode kept parts ≥ 2.5 mm from two edges for the enclosure. |
| Solder-mask bridge between IC pads | ≥ 0.19 mm (green, 1 oz) | Smaller gaps get a gang opening (acceptable for a QFN). |
| Silkscreen text | char width (stroke) ≥ 0.15 mm, height ≥ 0.8 mm, silk-to-silk > 5 mil | Project rule H-21: no silk text within 1.0 mm of the board edge (`hardware/tools/silkedge.py`). Rev 1 J501 silk 0.16 mm (T112). |
| Inner copper | min 1 oz on the quote form | |
| Via in pad | Filled/capped costs extra | Owner 2026-12-05: **no via-in-pad filling** (cheapest); order as standard tented vias and list the pads in the fab README. |

## Default stack-up (4 layers, 1.6 mm)

PCBWay entry 1, https://www.pcbway.com/multi-layer-laminated-structure.html (fetched 2026-11-26):

| Layer | Material |
|---|---|
| L1 (F.Cu) | 0.5 oz base plated to 1 oz (0.035 mm) |
| Prepreg | 7628 RC46 %, 0.1855 mm after lamination at 70 % inner copper (0.1785 / 0.1715 at 50 / 30 %), Er 4.74 |
| L2 (In1) | 1 oz, solid GND in LinkNode |
| Core | 1.03 mm, Er 4.6 |
| L3 (In2) | 1 oz, 5 V plane in LinkNode |
| Prepreg | as above |
| L4 (B.Cu) | 0.5 oz plated to 1 oz |

Widths on this stack-up (`docs/calc/impedance.py`, closed-form, ±5-10 %, nominal because the fab does not hold Er or
thickness without impedance control; solder mask lowers Z by about 2 Ω single-ended, 8 Ω differential):

- RF 50 Ω: 0.28 mm CPWG (Rev 1 class RF50).
- USB 90 Ω differential: 0.21 mm / 0.127 mm gap.
- SD/SDIO: Rev 1 kept 0.17 mm (≈ 66 Ω) for lack of room; 50 Ω would need about 0.30 mm.
- A 2-layer HAT changes all of these (1.6 mm core): RF 50 Ω microstrip becomes ≈ 3 mm wide, so use CPWG with a
  tight gap, or keep 4 layers for the RF. Work it out with `impedance.py` before choosing the layer count.

## Prices seen (PCBWay instant quote, 2026-12-03, no account, Rev 1 board B 80 × 74 mm, 4 layers)

From T102/T103 (`hardware/tools/quote/pcbway_quotes.json`, `smt_probes.json`; replay script `hardware/tools/quote/probe.py`):

- Bare PCB, HASL: $32.20 / $56.95 / $180.27 for 5 / 10 / 100. ENIG: $62.04 / $87.47 / $122.67 / $165.54 / $219.35 for
  5 / 10 / 20 / 50 / 100. 4-5 days.
- Same board as **2 layers**: $19.22 at qty 10 HASL (vs $56.95 for 4 layers).
- Impedance control: $105.51 at qty 10 (vs $56.95): **not ordered**.
- SMT turnkey assembly (Rev 1, ~300 parts, both sides): $277.41 / $504.11 / $1052.34 for 5 / 10 / 100 (20: $843.14,
  50: $982.86). Kitted (own parts): $369.88 / $672.14 / $1403.12. Stencil $15.
- Assembly price scales with the number of SMD parts: 150 / 200 / 250 / 280 / 295 parts → $258 / $334 / $436 / $481 /
  $504 at qty 10 (≈ $1.70 per part per order). Top-side-only saved about 9 % at qty 100, nothing at qty 10. Removing
  the through-hole parts saved $4.57. **Fewer parts is what makes assembly cheaper.**
- The $29 assembly offer is limited to 200 components per board and 20 boards
  (https://www.pcbway.com/blog/PCB_Design_Layout/How_to_Get_29_PCB_Assembly_and_Meet_the_Requirements_e334dbde.html); Rev 1 had ~300, so it did not apply.
  A HAT under 200 parts may qualify: check.
- Rev 1 totals (2026-11-23 LCSC parts, ENIG): $110.31 per board at 10, $57.20 at 100; at 50 boards $69.14 per board.
- Quote form defaults: gold 1 µ", shipping US/DHL; PCBWay prints its order number on the board unless you pay $1.50.

## What PCBWay needs (as Rev 1 shipped it)

`hardware/tools/t86_fab.py` makes all of it; see `reference/linknode_rev1/kicad/production/README.md` for the settings
text that goes with an order:

- Gerbers RS-274X X2 with Protel extensions (F/In1/In2/B Cu, masks, pastes, silks, Edge.Cuts, job file), silk clipped by
  mask, zones refilled on export, drill-file origin.
- Excellon drill in mm, PTH and NPTH separate, Gerber X2 drill map.
- BOM in PCBWay's template columns with LCSC numbers, manufacturer and MPN; CPL for both sides, origin at the board's
  bottom-left corner (KiCad auxiliary origin), X right / Y up; bottom positions seen from the top.
- Assembly drawings (F.Fab / B.Fab, bottom mirrored, DNP crossed out). No paste on DNP pads.
- Panel: ask for ≥ 5 mm process rails top and bottom with fiducials and tooling holes, ≥ 2 mm routed gap and mouse bites;
  no V-score on edges with overhanging connectors.
- Stencil 0.10 mm when fine-pitch parts need it (area ratio ≥ 0.66). The HAT has no 0.35 mm QFN, so 0.12 mm is
  probably fine: check the area ratios.
- Consigned parts (not stocked by LCSC) are listed; Rev 1 consigned the Heltec HT-HC01 V2 ($11.90 from Heltec's store).

**Nothing goes to PCBWay (upload, quote with files, order) without the owner seeing the exact files first and saying yes.**
Quote probes must not send the owner's email or any personal data (the saved form has the `txtMail` field removed).
