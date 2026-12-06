# 2026-12-06: HAT feasibility (H0-H3)

Owner 2026-12-06: do H0 (local git, show the file list and message before the first commit), then H1 (Pico Pro header
pin map) and H2 (Pico power path), say whether the 29 host signals fit and whether SDIO reaches the header, then H3
(cost comparison Pico Pro / Pico Max / Rev 1 chip-down at 10/50/100) as an HTML report with a TL;DR. Stop after H3 for
the owner's go/no-go; no schematic work.

## H0: local git repo

- `git init -b main`; repo-local author Aldwin Hermanudin <aldwin@hermanudin.com>; no remote (`git remote -v` empty).
- `.gitignore` = Rev 1's (`~/Developments/klepon/.gitignore`) + `reference/linknode_rev1/`.
- `.git/info/exclude`: project rules file, carry-over notes, the scratch folder and the KiCad checker backup and
  output folders, plus `hardware/tools/schematic/examples/BRIEF_*.md` (the Rev 1 T121b brief for parallel
  sheet workers; Rev 1 never committed it).
- Name check failed first: the carry-over worklog had the notes file's name in its file name → renamed
  `2026-12-06-rev1-carryover.md`; reworded it and `docs/todo.md` (three mentions of the notes file).
- Attribution grep on the untracked files: one hit, `User-Agent` in `hardware/tools/quote/probe.py:12` (allowed).
  `.kicad_sch` grep: none. Name grep on the file paths (excluded names, memory, scratch): none.
- 240 files staged-to-be. First commit waits for the owner.
- First commit e127a5d after the owner approved ("Commit as shown"); 241 files (the count of 240 shown missed this worklog).

## H1: Pico Pro/Max header pin map

- Schematic `resources/resource/board_reference/Luckfox-Pico-Pro-Max-*.pdf`, one page; header U3 2x20. The Luckfox wiki
  pin-out image (https://wiki.luckfox.com/Luckfox-Pico-Pro-Max/GPIO, now `hardware/datasheets/Luckfox_Pico_Pro_Max_pinout.webp`)
  matches it pin for pin; the wiki text pages have no pin table.
- 26 GPIOs: 24 at 3.3 V (VCCIO1/5/6 all on VCC_3V3), 2 ADC at 1.8 V (GPIO4_C0 = recovery key). Pins 1/2 = UART2_M1 console.
- SDIO_M0 (GPIO2_A0-A5) on pins 21-27 (22 R on CLK, D1 on the Pico: R27, R25); SDIO_M1 on 6/7/12/14/15/16.
- No GPIO0 on the header (GPIO0_A1 SDMMC_PWREN, A3 LED_GREEN, rest unused). Rev 1 T104: `mem` wakes only on GPIO0 + PMU
  timer, so radio wake from `mem` is lost. Timed wakes still work.
- Schematic "DNP" text appears on every 0R, including R32 VDD_ARM, so it is not a fitting mark; the wiki shows pin 35 NC
  and pin 37 3V3_EN.
- Allocation: SDIO_M0 HaLow, SPI0_M0 C5, UART5_M1 C5, UART3_M1 GPS, I2C1_M1 charger + TCA9534, 6 GPIOs; 7 outputs on the
  expander. 0 spare 3.3 V SoC pins. BQ25798 SDA/SCL abs. max 6 V, VIH 1.3 V (datasheet p.7, p.15-16): 3.3 V I2C fine.
- Output `docs/pico-pinmap.md`.

## H2: power path

- USB-C VBUS -> pin 40 (raw) and -> D1 MBR230LSFT1G -> VSYS = VCC5V0_SYS (pin 39) -> U4 0.9 V, U5 1.8 V, U7 DDR, U6 3.3 V.
  3V3_EN (pin 37) -> R24 -> PWR_EN -> R43 200k -> U6 EN only. Regulator parts unlabelled: input range unknown.
- With USB in, D1 back-feeds the HAT 5 V bus: decide diode/switch at schematic time. No published idle/sleep current: MEASURE.

## H3: cost

- Luckfox store JSON-LD 2026-12-06: Pro $32.99, Pro M $33.99, Max $37.99, Max M $38.99, no tiers; shipping priced at
  checkout (EST $25/$35/$50 per order). Waveshare returns 403. AliExpress $16.66 from a search snippet, unverified.
- LCSC live prices for all 92 part numbers (detail API; the search API returns 403). RV1106G3 now $22.07/$19.55.
  Added parts: TCA9534PWR C783615, 1x20 socket C50984.
- HAT BOM = board B production BOM minus soc, soc_power, microsd, expansion, U5-U8 rails, J1/U1/R1/R2/R19, plus
  expander, 2 pull-ups, cap, 2 sockets: 70 unique lines, 170 SMD, 5 THT, 175 placements. Parts $27.66/$24.97/$23.64.
- PCBWay calculator (numbers only, no files): HAT assembly $291.61/$662.59/$725.22; Rev 1 at 90 unique lines
  $504.11/$982.86/$1052.34 (same as 12-03), at 91 unique lines $511.71/$1422.56/$1389.59. **Rev 1 board B has 91 unique
  lines: PCBWay steps at 90 -> 91 (+$337 at 100, +$440 at 50).** Merge the two 100 nF lines to stay at 90.
- Totals per board (HAT 4L HASL; Rev 1 4L ENIG, 90 lines): HAT+Pro $99.01/$75.64/$67.18; HAT+Max $104.01/$80.64/$72.18;
  Rev 1 G3 $109.71/$68.02/$56.40; Rev 1 G2 $100.67/$60.36/$47.75. Break-even Pico vs G3: $44.70/$26.37/$23.21.
- Report published (private): "LinkNode HAT cost check". Scripts: scratch h3 hatbom.py, quote.py, model.py.
- My pick: no-go on schematic until a Luckfox 50/100 quote; go with the HAT if the Pico is <= ~$23, else order Rev 1.
- Next: wait for the owner's go/no-go. No schematic work.
