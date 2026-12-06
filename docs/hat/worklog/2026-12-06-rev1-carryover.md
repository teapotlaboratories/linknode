# 2026-12-06: carry-over from LinkNode Rev 1

- Owner 2026-12-06: "Instead of using the raw RV1106 chip, what if I create a LinkNode HAT for the luckfox pico pro with
  all the same feature that we build. Can you write a [carry-over note] put it to ../linknodehat and include all the [project]
  rules, tools, methodology, pcbway limitation, and all the reference that we use here".
- Copied from `~/Developments/klepon` (Rev 1, branch power-first at b14f439 + uncommitted worklog line):
  - `hardware/datasheets/` (80 files + README index);
  - `resources/resource/` (owner references incl. Luckfox Pico Pro/Max schematic);
  - `hardware/tools/` (106 Rev 1 scripts) + `hardware/tools/schematic/` (T121 schematic kit + 14 example sheet
    scripts) + `hardware/tools/quote/` (PCBWay quote probe, saved form without the email field, results);
  - `docs/calc/` (impedance, power budget);
  - `hardware/kicad/library/`;
  - `reference/linknode_rev1/` (KiCad project + production files, requirements, power budget, solar, pin map,
    todo, worklogs, cost data, SoC study, Rev 1 rules file, owner feedback notes).
  - The layout mirrors Rev 1, so the scripts' relative paths still resolve.
- Written: the carry-over notes (local, not committed), the project rules, `docs/pcbway.md`, `reference/README.md`, `hardware/tools/README.md`,
  `docs/todo.md` (H1-H6).
- Facts gathered today, mostly unverified:
  - Pico Pro is RV1106G2 128 MB and the Pico Max is G3 256 MB.
  - Pico Pro storage is 128 or 256 MB SPI NAND (sources conflict).
  - Retail price $14.99-34.99.
  - Up to 26 GPIO.
  - The search found no SDIO header mapping.
  - Verified: the HT-HC01 V2 has an SPI host mode (§4.1, §4.3.2 p.17).
- Pin budget from the Rev 1 pin map: 29 host signals (HaLow 11, C5 11, GPS 4, charger 3) vs "up to 26 GPIO": the
  first risk to resolve (H1).
- Rev 1 cost split at 100 (cost.json): SoC block $21.34 + SoC rails/USB/SD/decoupling/FPCs ≈ $1.03 of $44.87 parts. Rev
  1 assembly is ~$1.70 per part per order at qty 10 (T103), 181 of 303 parts on the bottom.
- Next: H1 (Pico header pin map), then H2, H3 for the owner's go/no-go.
- Owner 2026-12-06: "tell it in the [carry-over note] to create a local git, similar to our repo but add HAT". The notes now have
  a git setup section (task H0): repo `linknode-hat`, `git init -b main`, repo-local author, Rev 1 `.gitignore` plus
  `reference/linknode_rev1/`, the Rev 1 exclude list plus the carry-over notes. Local only, no remote; the first commit
  waits for the owner. The files that would be committed were cleaned so the attribution grep passes (one allowed hit:
  `User-Agent` in `hardware/tools/quote/probe.py`).
