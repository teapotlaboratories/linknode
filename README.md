# Teapotlabs LinkNode

<p align="center"><img src="docs/images/linknode_3d_hero.jpg" alt="LinkNode Rev 1, 3D render" width="80%"/></p>

LinkNode is an off-the-grid mesh network node. It joins a long-range **Wi-Fi HaLow** link (902–928 MHz) and a
**2.4 GHz** link into **one layer-2 mesh**, knows its position and the time from **GPS**, runs from **18650 cells** charged
by a **solar panel or any 3.6–24 V DC source**, and plugs into a laptop over **USB-C**, where the mesh shows up as a
network interface. A dead node charges itself from the sun with no user, USB or firmware.

LinkNode is part of the [Teapotlabs open-hardware projects](https://github.com/teapotlaboratories).

> ⚠️ **Status: Rev 1 design complete, not yet built.** The schematic and the 4-layer board are finished, reviewed three
> times and ready for fabrication (files in [`hardware/kicad/production`](hardware/kicad/production)). No board has been
> made or measured yet, and the firmware is not written. Every power and current figure below is a datasheet value or an
> estimate until board 1 is measured.

## Contents

- [Specification](#specification)
- [How it works](#how-it-works)
- [Power](#power) and [power states](#power-states)
- [Connectors and pinouts](#connectors-and-pinouts)
- [Test points, button and LED](#test-points-button-and-led)
- [Schematics](#schematics)
- [Board](#board)
- [Bring-up and firmware](#bring-up-and-firmware)
- [Manufacturing and cost](#manufacturing-and-cost)
- [Bill of materials](#bill-of-materials)
- [Design decisions](#design-decisions)
- [How the design was checked](#how-the-design-was-checked)
- [Open questions and known limits](#open-questions-and-known-limits)
- [Repository layout](#repository-layout)
- [Revision history](#revision-history)
- [References](#references)

## Specification

| | |
|---|---|
| Processor | Rockchip **RV1106G3** (Cortex-A7, 256 MB DDR3L in package) on the board, Linux |
| Boot / storage | microSD card (no on-board flash) |
| Sub-GHz radio | Heltec **HT-HC01 V2** Wi-Fi HaLow module (Morse Micro MM6108 + front-end), 902–928 MHz, up to 27 dBm, 1/2/4/8 MHz channels, SDIO |
| 2.4 GHz radio | Espressif **ESP32-C5-WROOM-1U** on SPI + UART (ESP-NOW node link and a phone hotspot); Linux can reflash it |
| GNSS | **ATGM336H-5NR32-G** (GPS + BDS + GLONASS), UART + 1PPS, external active antenna |
| Antennas | 3 × U.FL (HaLow, 2.4 GHz, GNSS) to the enclosure; low-pass filter on the HaLow output |
| Mesh | batman-adv (BATMAN_V) over every radio link, joined into `bat0` |
| USB | USB-C device port (RV1106 USB 2.0 gadget, CDC-NCM / RNDIS): the laptop gets a network interface into the mesh, and the node charges |
| Battery | 1S Li-ion 18650 cells in parallel, off-board (JST XH), on-board protection (DW01A + FS8205A), pack NTC (JST PH) |
| Charger | TI **BQ25798** buck-boost charger with MPPT, two inputs (USB-C and DC), power path, ship mode |
| DC input | 2-pin pluggable terminal block, **3.6–24 V, up to 3.3 A** (solar panel, bench supply, 12 V battery, 24 V adapter); reverse-polarity and surge protected |
| Cold start | A flat node charges from the panel by itself; a hold-off keeps the load off until the battery reaches about 3.6 V (off again at about 3.3 V). USB power bypasses it |
| Power rails | 5 V boost (TPS61089) → one TLV62569 buck per SoC rail and per radio; every radio and the GPS can be switched off by software |
| Expansion | 2 × 24-pin 0.5 mm FPC: 10/100 Ethernet, SPI0, 2 × I²C, GPIO, audio codec, 3.3 V / 5 V |
| Board | 80 × 74 mm, 4 layers, 1.6 mm, 4 × M3 holes; 303 parts (122 top, 181 bottom) |
| Operating range | 0 to 60 °C ambient (every part rated to at least 80 °C) |

## How it works

### System

```mermaid
flowchart LR
  subgraph SRC[Power in]
    DC["DC terminal<br/>3.6–24 V, 3.3 A"]
    USB["USB-C<br/>laptop"]
  end
  subgraph PWR[Power]
    CHG["BQ25798<br/>charger + MPPT"]
    BAT["18650 cells<br/>(off-board)"]
    HOLD["Hold-off<br/>on 3.6 V / off 3.3 V"]
    BOOST["TPS61089<br/>5 V boost"]
    BUCKS["TLV62569 bucks<br/>0.88 / 1.35 / 1.8 / 3.3 V"]
  end
  SOC["RV1106G3<br/>Linux"]
  SD["microSD<br/>boot"]
  HALOW["HT-HC01 V2<br/>HaLow 915 MHz"]
  C5["ESP32-C5<br/>2.4 GHz"]
  GPS["ATGM336H<br/>GNSS"]
  FPC["2 × FPC<br/>expansion"]

  DC --> CHG
  USB -- VBUS --> CHG
  CHG <--> BAT
  CHG --> HOLD --> BOOST --> BUCKS --> SOC
  USB -- "USB 2.0 data" --> SOC
  SOC -- SDMMC --> SD
  SOC -- SDIO --> HALOW
  SOC -- "SPI + UART" --> C5
  SOC -- "UART + 1PPS" --> GPS
  SOC -- "I²C" --> CHG
  SOC --- FPC
```

### Mesh

```mermaid
flowchart TB
  LAPTOP["Laptop"] -- "USB-C (CDC-NCM)" --> USB0["usb0"]
  subgraph NODE["LinkNode (Linux on RV1106)"]
    BR["br0 bridge"]
    BAT0["bat0 (batman-adv BATMAN_V)"]
    MESH0["HaLow interface: 802.11s<br/>(mesh_fwding=0)"]
    C5IF["c5 link: SPI ↔ TAP bridge"]
    USB0 --- BR --- BAT0
    BAT0 --- MESH0
    BAT0 --- C5IF
  end
  MESH0 -. "HaLow 902–928 MHz<br/>long range" .- OTHER1["other nodes"]
  C5IF -- "SPI, Ethernet frames" --> ESP["ESP32-C5<br/>ESP-NOW + hotspot"]
  ESP -. "2.4 GHz" .- OTHER2["other nodes / phones"]
```

batman-adv picks the best link per hop. The ESP32-C5 only sends and receives single-hop frames; path selection stays in
Linux. The GPS gives every node UTC time, so nodes can share scheduled wake windows (see [Power](#power)).

### Interfaces on the RV1106

| Function | Interface | Notes |
|---|---|---|
| microSD (boot) | SDMMC0, SD 2.0 at 3.3 V | card detect selects SD over JTAG/UART at boot; ESD on all lines |
| HaLow | SDIO_M0 (GPIO2_A0–A5) | 10k pull-ups on CMD/DATA, RESET and WAKE out, BUSY in on GPIO0 (wakes the SoC from suspend) |
| ESP32-C5 | SPI1_M0 + UART5_M1 | handshake and data-ready lines (data-ready on GPIO0, wakes the SoC); EN and BOOT open drain for `esptool` |
| GNSS | UART3_M1 + 1PPS on GPIO1_C4 | |
| Charger | I2C4_M2 (1.8 V domain) + CHG_INT on GPIO0 | |
| Laptop | USB 2.0 OTG (device) | VBUS detect, CC sense on SARADC_IN1 for the USB-C current limit |
| Power control | GPIO | one enable per radio, the HaLow front-end and the GPS; all off at boot (100k pull-downs) |
| Debug | UART2_M1 header (not fitted), RECOVERY pad on SARADC_IN0 | |

Full pin map: [`docs/rv1106-pinmap.md`](docs/rv1106-pinmap.md).

## Power

```mermaid
flowchart LR
  USB["USB-C VBUS"] --> CHG
  DC["DC 3.6–24 V<br/>reverse P-FET + SMAJ24A"] --> CHG["BQ25798"]
  CHG -- "VSYS 3.0–4.2 V" --> HOLD["Hold-off<br/>LM2903 + AO3401A"]
  CHG <--> BAT["18650 1S<br/>DW01A + FS8205A<br/>ship FET"]
  CHG -- VSYS --> GPSLDO["ME6211 LDO"] --> GPS["GNSS"]
  HOLD -- VSYS_SW --> BOOST["TPS61089<br/>VCC5V0_SYS 5 V"]
  USB -. "bypass: a laptop always<br/>brings the node up" .-> BOOST
  BOOST --> B09["VDD_0V9 0.88 V"]
  BOOST --> BDDR["VCC_DDR 1.35 V"]
  BOOST --> B18["VCC_1V8"]
  BOOST --> B33["VCC_3V3"]
  BOOST --> BC5["VCC3V3_C5"]
  BOOST --> BHL["VCC3V3_HALOW"]
  BOOST --> FEM["VDD_FEM 5 V<br/>(P-FET)"]
```

The SoC rails come up RC-sequenced in Rockchip's order (0.9 V, then 1.8 V and DDR, then 3.3 V, each step > 1 ms apart).
The radio rails stay off until Linux turns them on.

**Power budget** (datasheet figures and estimates, [`docs/power-budget.md`](docs/power-budget.md)):

| State | From the battery | Per day |
|---|---|---|
| SoC idle only (estimate) | 0.47 W | 11.3 Wh |
| + HaLow listening (4 MHz) | +0.23 W | |
| + ESP32-C5 receiving | +0.35 W | |
| + GPS tracking | +0.13 W | |
| **Everything listening** | **1.19 W** | **28.6 Wh** |
| Node off (hold-off open) | ≈ 2.4 mW | 0.06 Wh |

A handheld 2–3.5 W panel harvests about 5.4–9.5 Wh a day (4 peak-sun hours, estimate), enough for **19–33 % listening**.
So the node duty-cycles: GPS-timed wake windows shared by the mesh, and every radio powered off between them. With a
large panel or a DC supply it can stay on. Two 3.5 Ah cells cover about three days without sun at 25 % duty.

### Power states

```mermaid
stateDiagram-v2
  [*] --> Ship: cells fitted / firmware power-off
  Ship: Ship mode (Q13 off, cell isolated)
  Charging: Charging only (load held off)
  Running: Linux running
  Window: Radios on (wake window)
  Sleep: Radios off, SoC suspend
  Ship --> Charging: sun / DC / USB connected, or PWR button
  Charging --> Running: VBAT above about 3.6 V (or USB present: at once)
  Running --> Window: GPS-timed window
  Window --> Sleep: window over
  Sleep --> Window: timer or radio wake (GPIO0)
  Running --> Charging: VBAT below about 3.3 V (hold-off cut)
  Running --> Ship: firmware shutdown at about 3.4 V, or power-off
```

- **Cold start (P-8, P-9):** with a flat battery and no firmware, the BQ25798 charges from the panel with its power-on
  defaults while the hold-off keeps the 5 V boost and everything behind it off. At about 3.63 V the LM2903 hold-off turns
  the load on and Linux boots; it turns it off again at about 3.32 V.
- **USB bypass (P-13):** with USB-C power present the node comes up at once, even with a flat battery.
- **Ship mode (F-4):** firmware switches the node off with the charger's ship FET (Q13). Sun, USB, DC or the PWR button
  ends it. A clean shutdown at about 3.4 V (F-5) comes before the 3.3 V hardware cut-off.
- **Suspend:** the SoC can sleep in suspend-to-RAM and wake on GPIO0: charger interrupt, HaLow BUSY and the ESP32-C5
  data-ready line are all on GPIO0.

## Connectors and pinouts

| Ref | Connector | Pins |
|---|---|---|
| J1 | USB-C receptacle (HRO TYPE-C-31-M-12) | USB 2.0 device + VBUS charging; CC sense for the current limit; ESD (USBLC6-2SC6) |
| J2 | DC input, Kefa KF2EDGR-3.81-2P (plug KF2EDGK-3.81-2P shipped loose) | 1 = + (3.6–24 V, max 3.3 A), 2 = GND |
| J3 | Battery, JST XH 2-pin side entry (3 A) | 1 = cell + (VCELL), 2 = cell − (to the protection FETs). Use AWG 22; firmware keeps charge current ≤ 2.5 A (F-9) |
| J4 | Pack NTC, JST PH 2-pin | 1 = TS, 2 = GND. 10k B3435 NTC (MF52A103F3435) taped to the cells |
| J401 | microSD push-push socket | boot card |
| J901 | U.FL | HaLow antenna (902–928 MHz) |
| J20 | U.FL | GNSS active antenna (L1) |
| U801 | U.FL on the ESP32-C5-WROOM-1U module | 2.4 GHz antenna |
| J501 | Debug UART pads (not fitted), bottom | 1 = TX (UART2_TX_M1), 2 = RX, 3 = GND; 115200 baud, 3.3 V |
| J1001 | FPC A, 24-pin 0.5 mm, bottom | see below |
| J1002 | FPC B, 24-pin 0.5 mm, bottom | see below |

<details>
<summary><b>Expansion FPC pinouts (click to open)</b></summary>

**FPC A (J1001, under the GNSS module):** Ethernet, SPI0, I²C, GPIO

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1 | ETH_TXP (0R) | 13 | GND |
| 2 | ETH_TXN (0R) | 14 | I2C0_SDA |
| 3 | GND | 15 | I2C0_SCL |
| 4 | ETH_RXP (0R) | 16 | I2C2_SDA |
| 5 | ETH_RXN (0R) | 17 | I2C2_SCL |
| 6 | GND | 18 | GPIO1_C7 |
| 7 | VCC_3V3 | 19 | GPIO1_B1 |
| 8 | VCC_3V3 | 20–22 | GND |
| 9 | SPI0_CS0 | 23 | VCC5V0_SYS |
| 10 | SPI0_CLK | 24 | VCC5V0_SYS |
| 11 | SPI0_MOSI | MP | GND |
| 12 | SPI0_MISO | | |

The Ethernet pins are the RV1106's 10/100 PHY lines; the magnetics and RJ45 go on the add-on board.

**FPC B (J1002, under the microSD socket):** audio codec

| Pin | Signal | Pin | Signal |
|---|---|---|---|
| 1–2 | GND | 13 | MIC1P (AC-coupled) |
| 3–4 | VCC5V0_SYS | 14 | MIC1N (AC-coupled) |
| 5–9 | GND | 15 | GND |
| 10–11 | VCC_3V3 | 16 | MIC0P (AC-coupled) |
| 12 | GND | 17 | MIC0N (AC-coupled) |
| 18–20 | GND | 21 | MICBIAS |
| 22–23 | GND | 24 | LINEOUT |

All FPC signal lines have ESD protection (TPD4E05U06DQAR). There are no power switches on the FPC supplies.

</details>

## Test points, button and LED

| Ref | Net | Side | | Ref | Net | Side |
|---|---|---|---|---|---|---|
| TP1 | VBUS | top | | TP15 | VDD_0V9 | top |
| TP2 | VDCIN | top | | TP16 | VCC_DDR | top |
| TP3 | VSYS | top | | TP17 | VCC_1V8 | bottom |
| TP4 | VBAT | bottom | | TP18 | VCC_3V3 | top |
| TP5 | GND | top | | TP20 | VCC3V3_C5 | top |
| TP6 | CELL_N (cell −) | top | | TP21 | VCC3V3_HALOW | top |
| TP7 | 5V0 | top | | TP22 | VDD_FEM | top |
| TP31 | VSYS_SW | top | | TP23 | VCC3V3_GPS | top |
| TP501 | RECOVERY (SARADC_IN0) | bottom | | | | |

- **SW1 PWR:** the charger's QON input. A press ends ship mode.
- **D2 CHG:** the charger's STAT LED.
- **TP501 RECOVERY:** short to GND while powering up to enter Rockchip's USB download mode (Rockusb).

## Schematics

Built with **KiCad 10**. 13 A4 sheets plus the root sheet, one function per sheet. Each block has notes on what it does,
its settings, the design decisions (with dates and requirement IDs) and what to check on board 1.

📄 **Full schematic PDF: [`docs/linknode_schematic.pdf`](docs/linknode_schematic.pdf)**

<p align="center"><img src="docs/images/schematic/00_root.png" alt="Root sheet" width="90%"/><br><b>Root sheet: block diagram and sheet map</b></p>

<details>
<summary><b>All sheets (click to open)</b></summary>

| | |
|---|---|
| <img src="docs/images/schematic/01_soc.png" alt="SoC"/><br><b>SoC</b>: RV1106G3, crystals, boot, debug | <img src="docs/images/schematic/11_soc_power.png" alt="SoC Power"/><br><b>SoC Power</b>: RC-sequenced bucks and decoupling |
| <img src="docs/images/schematic/02_usb_and_charger.png" alt="USB and Charger"/><br><b>USB and Charger</b>: USB-C, DC input protection, BQ25798 | <img src="docs/images/schematic/03_battery.png" alt="Battery"/><br><b>Battery</b>: protection, ship FET, NTC |
| <img src="docs/images/schematic/04_power.png" alt="Power"/><br><b>Power</b>: 5 V boost | <img src="docs/images/schematic/10_holdoff.png" alt="Hold-off"/><br><b>Hold-off</b>: cold-start comparator and USB bypass |
| <img src="docs/images/schematic/05_radio_power.png" alt="Radio Power"/><br><b>Radio Power</b>: radio bucks, HaLow front-end switch | <img src="docs/images/schematic/06_halow.png" alt="HaLow"/><br><b>HaLow</b>: HT-HC01 V2 on SDIO |
| <img src="docs/images/schematic/09_antenna.png" alt="Antenna"/><br><b>Antenna</b>: HaLow low-pass filter and U.FL | <img src="docs/images/schematic/08_esp32c5.png" alt="ESP32-C5"/><br><b>ESP32-C5</b>: SPI, UART, EN/BOOT |
| <img src="docs/images/schematic/07_gps.png" alt="GPS"/><br><b>GPS</b>: ATGM336H, LDO, backup | <img src="docs/images/schematic/12_microsd.png" alt="microSD"/><br><b>microSD</b>: boot card, ESD |
| <img src="docs/images/schematic/13_expansion.png" alt="Expansion"/><br><b>Expansion</b>: two FPC connectors | |

</details>

KiCad project: [`hardware/kicad/linknode.kicad_pro`](hardware/kicad/linknode.kicad_pro), project library in
[`hardware/kicad/library`](hardware/kicad/library).

## Board

<p align="center"><img src="docs/images/linknode_turntable.gif" alt="LinkNode 3D turntable" width="60%"/><br><b>3D render</b></p>

| Top | Bottom |
|---|---|
| <img src="docs/images/linknode_3d_top.jpg" alt="3D top"/> | <img src="docs/images/linknode_3d_bottom.jpg" alt="3D bottom"/> |
| <img src="docs/images/linknode_pcb_top.png" alt="KiCad layout, top"/> | <img src="docs/images/linknode_pcb_bottom.png" alt="KiCad layout, bottom (seen from the top)"/> |

<p align="center"><img src="docs/images/linknode_pcb_inner.png" alt="Inner layers In1 and In2" width="90%"/><br><b>Inner layers: In1 solid GND | In2 5 V plane, with VDD_0V9 and VCC_1V8 islands under the RV1106 and GND reference zones under the microSD and HaLow SDIO buses</b></p>

<p align="center"><img src="docs/images/linknode_3d_back.jpg" alt="3D render from the back" width="70%"/></p>

**Floorplan:** power on the left (DC input, charger, battery, hold-off, boost), the RV1106 and its rails in the middle,
the radios on the right: HaLow above the RV1106, GNSS and the ESP32-C5 in the right column. USB-C, the DC terminal block,
microSD and the PWR button are on the bottom edge; the battery and NTC connectors on the left edge.

| Board | |
|---|---|
| Size | 80 × 74 mm, 1.6 mm, 4 × M3 |
| Stack-up | 4 layers, PCBWay standard (7628 prepreg 0.1855 mm, Er 4.74, 1 oz): F.Cu signals · In1 solid GND · In2 5 V plane · B.Cu signals |
| Controlled widths (nominal, no impedance control) | RF 50 Ω CPWG 0.28 mm · USB 90 Ω pair 0.21/0.127 mm · SD/SDIO 0.17 mm with GND reference zones |
| Min track / space | 0.12 / 0.12 mm |
| Vias | 0.2 mm drill / 0.5 mm pad (0.15 mm ring), tented; 710 vias |
| Routing style | 45° bends only, no track junctions under 90°, own routing scripts, KiCad's diff-pair router for USB |
| Power tracks | IPC-2221 width for each path's peak current at 10 °C rise |
| Parts | 303 placed (122 top, 181 bottom: most 0402 passives under the RV1106), 90 unique BOM lines |

## Bring-up and firmware

The firmware is not written yet. The plan (`firmware/esp32c5/` for the ESP32-C5, `linux/` for Buildroot, the SPI ↔ TAP
bridge and batman-adv):

- **Linux:** Luckfox Pico SDK / Buildroot for the RV1106, booting from the microSD card. Kernel needs batman-adv (it is in
  the Luckfox SDK tree) and Morse Micro's HaLow driver with the `bcf_mf08551.bin` board config (Heltec: other files can
  give abnormal RF output).
- **USB:** gadget mode with CDC-NCM (RNDIS for Windows), bridged with `bat0`.
- **ESP32-C5:** ESP-IDF firmware for ESP-NOW single-hop frames and the phone hotspot, talking to Linux over SPI with an
  Ethernet-frame protocol. Linux reflashes it: hold C5_BOOT low, pulse C5_EN low (both open drain with 10k pull-ups),
  then run `esptool` on UART5.
- **Debug:** UART2 on J501 at 115200 baud; Rockusb recovery with TP501.

**First power-up checklist:** check every rail at its test point (table above) with the radios off; then turn each radio
on (`C5_PWR_EN`, `HALOW_PWR_EN`, `HALOW_FEM_EN`, `GPS_PWR_EN`) and measure its rail; measure SoC idle and suspend
current, HaLow TX current at 27 dBm, the input FETs and charger temperature at full input current, and a cold start
from a 2 W panel.

**Firmware rules that come from the hardware** ([`docs/requirements.md`](docs/requirements.md) §6):

| ID | Rule |
|---|---|
| F-1 | Turn on the charger's solar MPPT at boot (`EN_MPPT` is off at power-up). |
| F-2 | Keep the charge voltage ≤ 4.2 V (below the DW01A overcharge trip). |
| F-3 | Service or disable the charger watchdog. |
| F-4 | Switch off with ship mode (`SFET_PRESENT` = 1 once, then `SDRV_CTRL` = 10); never by clearing `EN_CHG` or HIZ. |
| F-5 | Shut down cleanly at about 3.4 V, before the 3.3 V hardware cut-off. |
| F-6 | Adapt the radio and GPS duty cycle to the energy available; GPS-timed wake windows. |
| F-7 | Check VAC_OVP = 26 V; cap the input current limit (IINDPM) at 2.0 A at every input voltage. |
| F-8 | Own the charger after boot: timers and charge current per source. |
| F-9 | Charge current ≤ 2.5 A (battery connector rating). |
| F-10 | Read the USB-C CC level and raise the USB input limit to 1.5 A / 3.0 A only when the port advertises it. |
| F-11 | Keep the battery NTC on; charging pauses below 0 °C and above 45 °C (firmware) / 60 °C (hardware). |

## Manufacturing and cost

Fab and assembly files for **PCBWay** are in [`hardware/kicad/production`](hardware/kicad/production) (Gerbers, drill,
BOM with LCSC part numbers, pick-and-place, assembly drawings). The order settings are in its
[README](hardware/kicad/production/README.md). They are made by [`hardware/tools/t86_fab.py`](hardware/tools/t86_fab.py).

Estimated cost per board (LCSC part prices and PCBWay instant quotes, December 2026; ENIG; no shipping or duties):

| Boards | Parts | PCB | Assembly | Total per board |
|---|---|---|---|---|
| 10 | ≈ $51 | $8.75 | $50.41 | **≈ $110** |
| 50 | ≈ $45 | $3.31 | $19.66 | **≈ $68** |
| 100 | ≈ $44 | $2.19 | $10.52 | **≈ $57** |

The RV1106G3 is about half of the parts cost. The HT-HC01 V2 is not stocked by LCSC: the assembler buys it from Heltec
(the link is in the BOM).

## Bill of materials

Full BOM: [`hardware/kicad/production/TeapotlabsLinknode_BOM.csv`](hardware/kicad/production/TeapotlabsLinknode_BOM.csv)
(90 lines plus a DNP line; every part with a distributor, product link and datasheet: LCSC, and Heltec for the HaLow module). Datasheets index: [`hardware/datasheets`](hardware/datasheets/README.md).

| Part | Function | LCSC |
|---|---|---|
| RV1106G3 | SoC | C5328706 |
| HT-HC01 V2 | Wi-Fi HaLow module | (Heltec) |
| ESP32-C5-WROOM-1U | 2.4 GHz module | see BOM |
| ATGM336H-5NR32-G | GNSS | C49233943 |
| BQ25798 | charger | see BOM |
| TPS61089 / TLV62569 | 5 V boost / bucks | see BOM |
| Kefa KF2EDGR-3.81-2P + KF2EDGK plug | DC input | C441182 + C440858 |

Not on the board: 18650 cells, solar panel or DC source, antennas and U.FL pigtails, microSD card.

## Design decisions

| Decision | Why | When |
|---|---|---|
| RV1106G3 on the board, not a module | cheapest Linux SoC with RAM in package; the RK3566 + DRAM was compared and rejected on cost | 2026-11-20 |
| HaLow 902–928 MHz, 27 dBm | long-range mesh link | 2026-11-20 |
| ESP32-C5 on 2.4 GHz, ESP-NOW | ESP-IDF has no 802.11s; the C6-MINI-1U was only $1.24 cheaper | 2026-11-20 |
| GPS instead of a second ESP32 | position and UTC off-grid; GPS-timed wake windows | 2026-11-20 |
| Boot from microSD only | no flash part, cheapest | 2026-11-20 |
| BQ25798 charger | two inputs, power path, MPPT and telemetry in one part | 2026-11-20 |
| 5 V bus + one buck per rail and per radio | simple sequencing, every radio switchable; the Luckfox Core1106 PMIC (EA3036C) is rated only 1 A per channel | 2026-11-20 |
| Hold-off comparator, USB bypass | a flat node charges first and doesn't brown out; a laptop always brings it up | 2026-11-20 |
| External ship FET | firmware power-off that the PWR button or any input ends | 2026-11-21 |
| Pluggable terminal block, 3.6–24 V, 3.3 A | any DC source or panel; the panel is the user's choice | 2026-11-23 |
| Two FPC expansion connectors | Ethernet, SPI, I²C, GPIO and audio without a header | 2026-11-24 |
| PCBWay default stack-up, no impedance control | cheapest; widths retargeted for it | 2026-11-26 |
| Power-first layout, 80 × 74 mm (board B) | room for wide power paths | 2026-12-01 |
| 45° routing, no junctions under 90°, no silk near the edge | clean, reviewable layout | 2026-11-23 / 12-02 |
| Standard tented vias (no via-in-pad fill) | cheapest | 2026-12-05 |
| One 100 nF part (50 V) | 90 BOM lines keeps PCBWay's assembly price below its 91-line step | 2026-12-06 |

## How the design was checked

- **Schematic:** ERC clean; the netlist is compared after every change; text kept at least 0.6 mm from parts and wires.
- **Board:** DRC clean apart from 4 footprint-library warnings, schematic/board parity 0, nothing unconnected. Custom
  rules in [`linknode.kicad_dru`](hardware/kicad/linknode.kicad_dru) from Rockchip's design guide: USB skew, via count
  and spacing, SD/SDIO skew, length and 3W spacing, plus solid (no thermal relief) ground pads for the RF parts and
  switchers.
- **Own checks** ([`hardware/tools`](hardware/tools)): every bend exactly 45° (`bend45.py --check`), no track junction
  under 90° (`angles.py --check`), no silkscreen text within 1 mm of the edge (`silkedge.py --check`), clean zone outlines
  (`zonecorners.py`), length and skew per KiCad (`kicad_lengths.py`, `pathlen.py`).
- **Reviews:** three full reviews before ordering (T113, T117, T119) covering power paths and trace currents, thermal,
  signal integrity, manufacturing limits and the facts in the schematic notes. Every finding is fixed or recorded in
  [`docs/todo.md`](docs/todo.md).
- **Not verifiable without a board:** currents, temperatures, RF performance, cold start and sleep power. These are the
  board-1 measurements listed above.

## Open questions and known limits

- Deployment region for HaLow (Q-7, R-1): 902–928 MHz is configured.
- External antennas for HaLow, 2.4 GHz and GNSS (Q-6).
- Number of 18650 cells and the enclosure (Q-5).
- The phone hotspot on the ESP32-C5 shares its radio with the mesh link (Q-8).
- The input FETs run warm at high current from a low-voltage source; firmware caps the input at 2.0 A (F-7). Measure.
- The hold-off can trip on long HaLow TX bursts at a low battery; the filter was lengthened (T118). Measure.
- RV1106 sleep power is not published by Rockchip. Measure.

## Repository layout

| Path | What |
|---|---|
| [`hardware/kicad`](hardware/kicad) | KiCad 10 project, library, production files, install backups |
| [`hardware/tools`](hardware/tools) | Python scripts for placement, routing, checks (45° bends, angles, silk-to-edge, clean zones), figures and fab output |
| [`hardware/datasheets`](hardware/datasheets/README.md) | Datasheet index (the PDFs are kept local) |
| [`docs/requirements.md`](docs/requirements.md) | Product requirements with IDs (G-, N-, P-, H-, R-, F-) |
| [`docs/power-budget.md`](docs/power-budget.md), [`docs/solar-panels.md`](docs/solar-panels.md) | Energy budget and panel sizing |
| [`docs/rv1106-pinmap.md`](docs/rv1106-pinmap.md) | RV1106 pin assignment |
| [`docs/reports`](docs/reports) | Design review pages (placement, routing, reviews, cost, SoC comparison) |
| [`docs/todo.md`](docs/todo.md), [`docs/worklog`](docs/worklog) | Task list with the check for each task, and the running worklogs |
| [`docs/hat`](docs/hat/README.md) | Study of a cheaper variant: a carrier board for the Luckfox Pico Pro |

## Revision history

- **Rev 1** (December 2026), not yet built:
  - first layout 78 × 62 mm (November 2026), then **board B**, the power-first re-layout at 80 × 74 mm;
  - fixes from the three reviews (input FET thermal limit, VDD_ARM margin, inductor rating, hold-off filter, HaLow
    front-end enable moved off an input-only pin, stitching vias, via rings to PCBWay standard);
  - schematic tidy with notes and diagrams;
  - one 100 nF part (90 BOM lines).

## References

- Rockchip RV1103G/RV1106G Hardware Design Guide V1.1, RV1106 datasheet and TRM, Rockchip RV1106G-AI-IPC reference design.
- Luckfox Pico RV1106 board schematics (power tree and SoC reference).
- TI application circuits and layout guides: BQ25798, TPS61089, TLV62569.
- Heltec HT-HC01 V2 datasheet and SDIO reference; Morse Micro HaLow driver.
- Espressif ESP32-C5 datasheet and hardware design guidelines.
- ZHONGKEWEI ATGM336H datasheet.
- Every part's datasheet is indexed in [`hardware/datasheets/README.md`](hardware/datasheets/README.md).
- A cheaper variant was studied: a carrier board for the Luckfox Pico Pro ([`docs/hat`](docs/hat/README.md),
  [cost report](docs/reports/hat/index.html)). At 100 boards it is cheaper only if the Pico costs about $23 or less.
