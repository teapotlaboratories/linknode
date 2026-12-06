# References

Everything LinkNode Rev 1 used, copied from `~/Developments/klepon` on 2026-12-06. The Rev 1 repo is also public at
github.com/teapotlaboratories/linknode (branch `power-first` holds the latest work, commits b6d198e and b14f439; those
two are local only, not pushed).

## Datasheets: `hardware/datasheets/`

A datasheet for every Rev 1 BOM part plus the module guides (80 files). The index with one line per file is
`hardware/datasheets/README.md`. Cite them as `hardware/datasheets/<file>.pdf` + page/section/table. The ones the HAT
keeps using:

- Charger: `bq25798.pdf` (TI BQ25798 Rev C; application circuit Fig 10-1, layout §11, ship FET §7.3.12).
- Power: `TI_TPS61089.pdf` (5 V boost), `TI_TLV62569.pdf` (bucks), `onsemi_LM393_LM2903.pdf` (hold-off comparator),
  `Microne_ME6211.pdf` (GPS LDO), `AOS_AO3401A.pdf` (P-FET switches), `PUOLOP_DW01A.pdf` + `FUXINSEMI_FS8205A.pdf`
  (1S protection), `SMAJ24A_C19077541.pdf` (input TVS), `Shiheng_MF52A103F3435_NTC.pdf` (pack NTC).
- HaLow: `Heltec_HT-HC01_V2.pdf` (power tables 3.2.4.1/3.2.4.2 p.12-13; SDIO; SPI §4.1 and §4.3.2 p.17: full-duplex
  DMA SPI, up to 25 Mbps at 50 MHz) and `Heltec_HT-HC01_V2_SDIO_reference.pdf`. Board config file must be
  `bcf_mf08551.bin`.
- ESP32-C5: `esp32-c5-wroom-1_wroom-1u_datasheet_en.pdf`, `esp32-c5_datasheet_en.pdf` (+ Espressif hardware design
  guidelines, see the index).
- GPS: `ZHONGKEWEI_ATGM336H-5N.pdf`, `ZHONGKEWEI_ATGM336H-5NR32-G.pdf`.
- Connectors: `Kefa_KF2EDGR-3.81.pdf` / `Kefa_KF2EDGK-3.81.pdf` (DC input header C441182 + plug C440858),
  `JST_XH.pdf` (battery J3, C157931), `JST_PH.pdf` (NTC J4, C173752), `Hirose_U.FL-R-SMT-1.pdf`.

## Owner-supplied material: `resources/resource/`

- `Rockchip-RV1103G-RV1106G-Hardware-Design-Guide-en-V1-1-20221221.pdf`: the RV1106 hardware design guide (power-up
  order §2.2.1, IO domains, SDIO/SDMMC).
- `Rockchip-RV1106-Datasheet-V1-3-20230522.pdf`, `rv1103_rv1106/` (datasheets V1.0-V1.3, TRM part 1, pin-out
  spreadsheet `Rockchip RV1106G_PinOut_V1.1_20220507.xlsx`, power-consumption report V1.2).
- `board_reference/`: Luckfox schematics. **`Luckfox-Pico-Pro-Max-087b9515b5f90513ffea1e6ebe15848f.pdf` is the Pico
  Pro/Max board this HAT plugs into** (one page; title block says "Luckfox Pico Max"; headers P1-P9). Also Pico, Pico
  Plus, Pico Mini, Pico Pi, Pico Zero, Pico Ultra W, Pico 86 Panel, Core1106, and Rockchip's `RV1106G-AI-IPC-V13`
  reference design and `IPC-P01-Z02`.
- `luckfox/en/` (bsp, ipc, media, security): Luckfox/Rockchip SDK documents.
- Rockchip developer guides: crypto/HWRNG, RV1106 ACodec, OTP, EVB1/EVB2 user guides, Linux IPC SDK release notes.
- `bq25798.pdf` (owner's copy), `6979051.pdf` (Quectel FGH100M HaLow hardware guide: a second HaLow layout reference).
- `images/rv1106_power_sequence.png`.
- Not LinkNode: `SA868S 2W Embedded walkie talkie moduleV1.7.pdf`, `T-TWR-Plus_Rev2.1.pdf` (came with the folder).

## LinkNode Rev 1 design: `reference/linknode_rev1/`

- `kicad/`: the full Rev 1 KiCad 10 project (14 sheets, `linknode.kicad_pcb` board B 80 × 74 mm, `.kicad_pro` with net
  classes and ERC severities, `linknode.kicad_dru` custom rules, lib tables) and `production/` (PCBWay Gerbers, drill,
  BOM, CPL, assembly drawings, README with the order settings). The project library is at `hardware/kicad/library/`
  (nickname `linknode`), so the Rev 1 project opens if you point its lib tables there, or copy the folder next to it.
  **Copy the HaLow, GPS, ESP32-C5, Antenna, Battery, Power, Radio Power, Hold-off and USB/Charger sheets from here**:
  they are reviewed, fixed after two adversarial reviews (T113, T117/T118, T119/T120) and tidied (T121).
- `docs/requirements.md`: product requirements with IDs (G-, N-, P-, H-, R-, F-, Q-). The HAT keeps the IDs.
- `docs/power-budget.md`, `docs/solar-panels.md`: energy budget (≈ 1.2 W listening; 2-3.5 W panel → 19-33 % duty).
- `docs/rv1106-pinmap.md`: Rev 1 RV1106 pin assignment (which peripheral on which pin, IO domains). Re-do it against the
  Pico Pro header.
- `docs/todo.md`: Rev 1 backlog T1-T121 (what was decided and why). `docs/worklog/`: Rev 1 worklogs, newest
  `2026-12-01-power-first.md` and `2026-12-04-power-first-t110.md` (reviews T113/T117/T119 findings are in there).
- `docs/cost/`: `cost.json` (LCSC prices 2026-11-23, every BOM line with price ladder and stock), `bom.csv`, `build.py`.
- `docs/soc-compare/`: the RV1106 vs RK3566 study (`research.md`), Rockchip reference circuits notes.
- `project-rules-linknode.md`: the Rev 1 project rules file, verbatim. `memory/`: the owner's standing feedback notes
  from Rev 1 (report style, TL;DR, figures, PCBWay, 3D-model offsets). Their rules are merged into the project rules here.
