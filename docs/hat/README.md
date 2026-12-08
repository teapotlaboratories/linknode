# LinkNode HAT (Luckfox Pico Pro carrier): feasibility results

**Dropped (owner, 2026-12-07).** LinkNode stays RV1106 chip-down (Rev 1). These results are kept as history.

Owner idea 2026-12-06: a LinkNode HAT for the Luckfox Pico Pro instead of RV1106 chip-down. The work was done in a
separate folder (`~/Developments/linknodehat`, local repo `linknode-hat`, commit e127a5d) and copied back here on
2026-12-06 before that folder was deleted.

| File | What |
|---|---|
| `pico-pinmap.md` | H1 + H2: Pico Pro/Max 40-pin header pin map (every pin to RV1106 pin, IO domain, alternates), signal allocation for the HAT, power path (VSYS pin 39, VBUS pin 40, 3V3_EN). |
| `../reports/hat/index.html` | H3: cost check report (HAT + Pico Pro/Max vs Rev 1 at 10/50/100). |
| `todo.md` | HAT backlog H0-H6 with status. |
| `worklog/` | `2026-12-06-rev1-carryover.md` (the handoff), `2026-12-06-feasibility.md` (H0-H3 findings). |
| `pcbway.md` | PCBWay limits, default stack-up, prices seen (written for the handoff, from Rev 1 T79/T102/T103/T108). |
| `tools-index.md`, `reference-index.md` | Indexes written for the handoff folder (paths are that folder's layout). |

Scripts and data for H3 are in the scratch folder `scratch/hat/h3/` (`hatbom.py`, `quote.py`, `model.py`, LCSC and
PCBWay results); `hatbom.py` and `model.py` re-run here with identical output. The Pico pin-out image is
`hardware/datasheets/Luckfox_Pico_Pro_Max_pinout.webp`. The `linknode-hat` git history is kept as a bundle in
`scratch/hat/linknode-hat.bundle` (plus its uncommitted diff).

Result (H3, 2026-12-06): HAT + Pico Pro $99 / $76 / $67 per board vs Rev 1 (G3) $110 / $68 / $56 at 10 / 50 / 100. The
HAT only wins at 100 if the Pico costs ≤ about $23 (Luckfox store: $32.99, no volume tiers). Recommendation: no
schematic work until Luckfox quotes 50/100 units. Open: H4-H6 not started.
