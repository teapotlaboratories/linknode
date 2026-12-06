# Luckfox Pico Pro/Max header pin map (H1) and power path (H2)

Status: draft, 2026-12-06. Not yet reviewed by the owner. Sources:

- **SCH**: Luckfox Pico Pro/Max schematic, `resources/resource/board_reference/Luckfox-Pico-Pro-Max-087b9515b5f90513ffea1e6ebe15848f.pdf`
  (one A4 page, title "Luckfox Pico Max"; the Pro is the same board with an RV1106G2). Block names below are the
  schematic's own: header U3 ("UART" block), SoC parts A/B/2/D, POWER/Type-C, Step 1 (VDD_0V9), RECOVERY Key, Power Reset.
- **WIKI**: Luckfox pin-out image on https://wiki.luckfox.com/Luckfox-Pico-Pro-Max/GPIO
  (`LUCKFOX-PICO-PROMAX-GPIO-ec76af2f1ba3f65f42f5c98fd324fb3a.webp`, read 2026-12-06).
- **XLS**: `resources/resource/rv1103_rv1106/Rockchip RV1106G_PinOut_V1.1_20220507.xlsx`, sheets 06 (type, reset pull,
  interrupt) and 07 (functions).
- **R1**: LinkNode Rev 1 pin map `reference/linknode_rev1/docs/rv1106-pinmap.md` (klepon b14f439) and power budget
  `reference/linknode_rev1/docs/power-budget.md` §RV1106 low-power modes (T104/T105).

The SCH header U3 and the WIKI image agree on every pin.

## Answer in short

- **All 29 host signals fit, but only with an I²C GPIO expander** for the seven slow outputs (power enables, C5 EN/BOOT,
  HaLow reset). That leaves no spare 3.3 V SoC GPIO; the debug console UART2 and two 1.8 V ADC pins stay free.
- **SDIO reaches the header.** Both pin options do: SDIO_M0 (GPIO2_A0-A5) on pins 21, 22, 24-27, and SDIO_M1
  (GPIO1_C0-C5) on pins 12, 14, 15, 16, 7, 6. Rev 1 already uses SDIO_M0 for the HaLow module, the same SoC pins.
- **No GPIO0 (PMU domain) pin is on the header.** In suspend-to-RAM (`mem`) only GPIO0 and the PMU timer wake the
  RV1106 (R1 T104/T105), so HALOW_BUSY and C5_DATA_READY **cannot wake a sleeping Pico**. Timed wakes still work.
- **Every header GPIO is 3.3 V** (VCCIO1, VCCIO5, VCCIO6 all on VCC_3V3) except pins 31/32 (VCCIO2, 1.8 V only, ADC).

## Header U3 (2 × 20, 2.54 mm, Raspberry Pi Pico layout)

Reset state is from XLS sheet 06 (all header GPIOs reset as inputs). Interrupt: XLS says every GPIO here supports
interrupts.

| Pin | Header label (WIKI) | RV1106 pin | GPIO | IO domain (SCH) | Reset state (XLS) | Alternate functions (XLS, SCH) | Used on the Pico (SCH) |
|---|---|---|---|---|---|---|---|
| 1 | UART2_TX_M1 | 79 | GPIO1_B2 | VCCIO1 3.3 V | in, pull-down | UART2_TX_M1, JTAG_CPU_TCK_M1, JTAG_HPMCU/LPMCU_TCK_M0 | **Linux debug console TX** |
| 2 | UART2_RX_M1 | 80 | GPIO1_B3 | VCCIO1 3.3 V | in, **pull-up** | UART2_RX_M1, JTAG_CPU_TMS_M1 | **Linux debug console RX** |
| 3 | GND | | | | | | |
| 4 | GPIO1_C7 | 84 | GPIO1_C7 | VCCIO6 3.3 V | in, pull-down | UART4_CTS_M1, PWM11_IR_M1, LCDC_D0, CIF_D9_M1 | free |
| 5 | GPIO1_C6 | 83 | GPIO1_C6 | VCCIO6 3.3 V | in, pull-down | UART4_RTS_M1, PWM10_M1 | free |
| 6 | GPIO1_C5 | 90 | GPIO1_C5 | VCCIO6 3.3 V | in, pull-down | UART4_TX_M1, **SDIO_D2_M1**, PWM9_M1 | free |
| 7 | GPIO1_C4 | 91 | GPIO1_C4 | VCCIO6 3.3 V | in, pull-down | UART4_RX_M1, **SDIO_D3_M1**, PWM8_M1 | free |
| 8 | GND | | | | | | |
| 9 | GPIO1_D2 | 86 | GPIO1_D2 | VCCIO6 3.3 V | in, pull-down | UART5_RX_M1, I2C3_SDA_M1, SPI0_CS1_M0, PWM0_M1 | free |
| 10 | GPIO1_D3 | 85 | GPIO1_D3 | VCCIO6 3.3 V | in, pull-down | UART5_TX_M1, I2C3_SCL_M1, PWM11_IR_M2 | free |
| 11 | GPIO2_B1 | 104 | GPIO2_B1 | VCCIO5 3.3 V | in, pull-down | UART0_TX_M1, I2C1_SDA_M1, PWM6_M1 | free |
| 12 | GPIO1_C0 | 95 | GPIO1_C0 | VCCIO6 3.3 V | in, pull-down | SPI0_CS0_M0, **SDIO_D1_M1**, PWM2_M2 | free |
| 13 | GND | | | | | | |
| 14 | GPIO1_C1 | 94 | GPIO1_C1 | VCCIO6 3.3 V | in, pull-down | SPI0_CLK_M0, **SDIO_D0_M1**, PWM4_M2 | free |
| 15 | GPIO1_C2 | 93 | GPIO1_C2 | VCCIO6 3.3 V | in, pull-down | SPI0_MOSI_M0, **SDIO_CLK_M1**, I2C4_SCL_M1, PWM5_M2 | free |
| 16 | GPIO1_C3 | 92 | GPIO1_C3 | VCCIO6 3.3 V | in, pull-down | SPI0_MISO_M0, **SDIO_CMD_M1**, I2C4_SDA_M1, PWM6_M2 | free |
| 17 | GPIO2_B0 | 105 | GPIO2_B0 | VCCIO5 3.3 V | in, pull-down | UART0_RX_M1, I2C1_SCL_M1, PWM5_M1 | free |
| 18 | GND | | | | | | |
| 19 | GPIO1_D0 | 89 | GPIO1_D0 | VCCIO6 3.3 V | in, pull-down | UART3_TX_M1, UART5_RTS_M1, PWM3_IR_M2 | free |
| 20 | GPIO1_D1 | 87 | GPIO1_D1 | VCCIO6 3.3 V | in, pull-down | UART3_RX_M1, UART5_CTS_M1, PWM10_M2 | free |
| 21 | GPIO2_A4 | 113 | GPIO2_A4 | VCCIO5 3.3 V | in, pull-down | **SDIO_D3_M0**, UART1_TX_M1, I2S0_SDO0 | free |
| 22 | GPIO2_A5 | 114 | GPIO2_A5 | VCCIO5 3.3 V | in, pull-down | **SDIO_D2_M0**, UART1_RX_M1, I2S0_SDI0 | free |
| 23 | GND | | | | | | |
| 24 | GPIO2_A0 | 109 | GPIO2_A0 | VCCIO5 3.3 V | in, pull-down | **SDIO_D1_M0**, I2C4_SDA_M0, UART1_CTS_M1 | free; **22 Ω series R25** on the Pico |
| 25 | GPIO2_A1 | 110 | GPIO2_A1 | VCCIO5 3.3 V | in, pull-down | **SDIO_D0_M0**, I2C4_SCL_M0, UART1_RTS_M1 | free |
| 26 | GPIO2_A2 | 111 | GPIO2_A2 | VCCIO5 3.3 V | in, pull-down | **SDIO_CLK_M0**, I2S0_MCLK | free; **22 Ω series R27** on the Pico |
| 27 | GPIO2_A3 | 112 | GPIO2_A3 | VCCIO5 3.3 V | in, pull-down | **SDIO_CMD_M0**, I2S0_SDO3_SDI1 | free |
| 28 | GND | | | | | | |
| 29 | GPIO2_A6 | 107 | GPIO2_A6 | VCCIO5 3.3 V | in, pull-down | I2C3_SCL_M0, UART0_RTS_M1, PWM2_M1 | free |
| 30 | RESET | - | nPOR (66) | VCC_3V3 | - | R12 1k pull-up + C38 10 nF on NPOR; R22 100 Ω to the RESET key | reset input; pull low to reset |
| 31 | GPIO4_C0 / SARADC_IN0 | 23 | GPIO4_C0 | **VCCIO2 1.8 V only** | high-Z (type AI) | SARADC_IN0 "with Recovery" (XLS sheet 07), GPIO | **RECOVERY key**: R21 10k to VCC_1V8, R23 100 Ω to Key2. Low at boot = recovery. |
| 32 | GPIO4_C1 / SARADC_IN1 | 22 | GPIO4_C1 | **VCCIO2 1.8 V only** | high-Z (type AI) | SARADC_IN1, PWM1_M1, GPIO | net also labelled CDS+ (light-sensor input on Luckfox camera boards) |
| 33 | GND | | | | | | |
| 34 | GPIO2_A7 | 106 | GPIO2_A7 | VCCIO5 3.3 V | in, pull-down | I2C3_SDA_M0, UART0_CTS_M1, PWM4_M1 | free |
| 35 | NC (WIKI) / Vref (SCH) | - | - | - | - | R26 (NC/0R) to VCC_1V8 | **not fitted** (WIKI shows NC) |
| 36 | 3V3(OUT) | - | - | VCC_3V3 | - | output of the Pico's 3.3 V buck U6 | I/O reference for the HAT |
| 37 | 3V3_EN | - | - | - | - | R24 0R → PWR_EN → R43 200k → U6 EN; R41 (1K/NC) to VCC5V0_SYS | enables the Pico's 3.3 V buck only |
| 38 | GND | | | | | | |
| 39 | VSYS | - | - | VCC5V0_SYS | - | feeds every Pico regulator (U4, U5, U6, U7) | 5 V system rail |
| 40 | VBUS | - | - | USB-C VBUS | - | before Schottky D1 (MBR230LSFT1G); divider R2 10k / R5 18k → USB_VBUSDET | raw USB-C VBUS |

SCH "DNP" text: the schematic prints "DNP" beside every 0 Ω part, including R32 (VDD_0V9 → VDD_ARM), which must be
fitted for the CPU to run. The mark is a symbol field, not a fitting decision. Fitting of R24 and R26 comes from the
WIKI (3V3_EN present, pin 35 NC). **Check on a real board:** R24 and R41 fitted, R26 not.

Not on the header (checked in SCH): GPIO0_A0-A6 (PMU domain; A1 = SDMMC_PWREN, A3 = LED_GREEN, the rest unused),
GPIO1_A0-A4/B0-B1 (Luckfox camera-board signals: SPK_CTRL, AVS_ARM, IRC_AIN/BIN, LED_PWM_IR/WHITE), GPIO3 (SDMMC
microSD on VCCIO4; camera MIPI/I²C/MCLK on VCCIO7 1.8 V; user LED GPIO3_C6), GPIO4_A/B (SPI NAND on FSPI, VCCIO3).

## Proposed HAT allocation

Kept from Rev 1 where the same SoC pin is on the header (R1): SDIO_M0 for HaLow, UART5_M1 for the C5 console,
GPIO2_A7 for HALOW_WAKE, GPIO1_C5 for C5_HANDSHAKE. Rev 1 put the C5 on SPI1 (EMMC pins, not on the header), so the
C5 moves to SPI0_M0. That is possible because HaLow uses SDIO_M0, not M1.

| Group | Signal | Dir (host) | Header pin | GPIO | Function | Note |
|---|---|---|---|---|---|---|
| HaLow | HALOW_SDIO_CLK | out | 26 | GPIO2_A2 | SDIO_CLK_M0 | 22 Ω already on the Pico (R27) |
| HaLow | HALOW_SDIO_CMD | io | 27 | GPIO2_A3 | SDIO_CMD_M0 | 10k-100k pull-up on the HAT |
| HaLow | HALOW_SDIO_D0 | io | 25 | GPIO2_A1 | SDIO_D0_M0 | pull-up on the HAT |
| HaLow | HALOW_SDIO_D1 | io | 24 | GPIO2_A0 | SDIO_D1_M0 | pull-up; 22 Ω on the Pico (R25) |
| HaLow | HALOW_SDIO_D2 | io | 22 | GPIO2_A5 | SDIO_D2_M0 | pull-up |
| HaLow | HALOW_SDIO_D3 | io | 21 | GPIO2_A4 | SDIO_D3_M0 | pull-up |
| HaLow | HALOW_WAKE | out | 34 | GPIO2_A7 | GPIO | same SoC pin as Rev 1 |
| HaLow | HALOW_BUSY | in, irq | 29 | GPIO2_A6 | GPIO | wakes from `freeze` only, not `mem` |
| C5 | C5_SPI_CS | out | 12 | GPIO1_C0 | SPI0_CS0_M0 | |
| C5 | C5_SPI_CLK | out | 14 | GPIO1_C1 | SPI0_CLK_M0 | |
| C5 | C5_SPI_MOSI | out | 15 | GPIO1_C2 | SPI0_MOSI_M0 | |
| C5 | C5_SPI_MISO | in | 16 | GPIO1_C3 | SPI0_MISO_M0 | |
| C5 | C5_UART_RX (host TX) | out | 10 | GPIO1_D3 | UART5_TX_M1 | same SoC pins as Rev 1 |
| C5 | C5_UART_TX (host RX) | in | 9 | GPIO1_D2 | UART5_RX_M1 | |
| C5 | C5_HANDSHAKE | in | 6 | GPIO1_C5 | GPIO | same SoC pin as Rev 1 |
| C5 | C5_DATA_READY | in, irq | 7 | GPIO1_C4 | GPIO | wakes from `freeze` only, not `mem` |
| GPS | GPS_UART_RX (host TX) | out | 19 | GPIO1_D0 | UART3_TX_M1 | |
| GPS | GPS_UART_TX (host RX) | in | 20 | GPIO1_D1 | UART3_RX_M1 | |
| GPS | GPS_PPS | in, irq | 4 | GPIO1_C7 | GPIO | |
| Charger + expander | I2C_SCL | out | 17 | GPIO2_B0 | I2C1_SCL_M1 | 3.3 V bus, pull-ups to 3V3(OUT); BQ25798 SDA/SCL abs. max 6 V, VIH 1.3 V (`TI_BQ25798_RevC_2026.pdf` p.7, p.15-16) |
| Charger + expander | I2C_SDA | io | 11 | GPIO2_B1 | I2C1_SDA_M1 | |
| Charger | CHG_INT | in, irq | 5 | GPIO1_C6 | GPIO | open drain, pull-up to 3V3(OUT) |
| Expander | HALOW_RESET_N, HALOW_PWR_EN, HALOW_FEM_EN, C5_PWR_EN, C5_EN, C5_BOOT, GPS_PWR_EN | out | (expander P0-P6) | - | I²C GPIO expander (TCA9534PWR, LCSC C783615, priced in H3) | P7 spare. C5_EN/C5_BOOT driven open-drain by switching the pin between output-low and input. **Check:** the expander's power-on state and whether it has internal pull-ups (it must keep every enable off at boot with the HAT's 100k pull-downs). |
| Debug | console | | 1, 2 | GPIO1_B2/B3 | UART2_M1 | left as the Pico's Linux console |
| Spare | | | 31, 32 | GPIO4_C0/C1 | ADC, 1.8 V | 1.8 V inputs only; never pull pin 31 low at boot (recovery) |

Count: 22 SoC pins (6 SDIO + 4 SPI + 2 + 2 UART + 2 I²C + 6 GPIO) + 7 expander outputs = 29 host signals.
**Spare 3.3 V SoC GPIOs: 0.** Any new signal needs the expander's P7, a 1.8 V ADC pin, or the console pins.

## Power path (H2)

From SCH, blocks POWER/Type-C, Step 1 and the 3.3 V buck:

```
USB-C VBUS ──┬────────────── header pin 40 (VBUS)
             ├─ R2 10k / R5 18k ─ USB_DET_IN → RV1106 USB_VBUSDET (pin 25)
             └─ D1 MBR230LSFT1G (Schottky) ─┬─ VSYS = VCC5V0_SYS ── header pin 39 (VSYS)
                                            ├─ U4 buck → VDD_0V9 (EN via R35 10k from VCC5V0_SYS: always on) → R32 → VDD_ARM
                                            ├─ U5 buck → VCC_1V8   (EN: VCC_DDR_1V8_EN network)
                                            ├─ U7 buck → VCC_DDR   (EN: same network)
                                            └─ U6 buck → VCC_3V3 ── header pin 36 (3V3 OUT)
                                                 EN ← R43 200k ← PWR_EN ← R24 0R ← header pin 37 (3V3_EN)
```

| Question | Answer | Source |
|---|---|---|
| How does the HAT power the Pico? | Drive 5 V into **pin 39 VSYS** (= VCC5V0_SYS). All four Pico regulators run from it. This is what Rev 1 does for its own SoC rails (bucks from the 5 V boost), so the conversion chain is unchanged. | SCH POWER, Step 1, U5/U6/U7 blocks; R1 power budget |
| Can the HAT get the laptop's VBUS? | Yes: **pin 40 is raw USB-C VBUS**, before D1. Wire it to the BQ25798 VBUS input (P-13), as J1 VBUS was on Rev 1. The Pico's USB-C has only 5.1k CC pull-downs (R3/R6), so the laptop gives default USB current only. | SCH Type-C |
| Diodes or switches? | **D1 Schottky** between VBUS and VSYS. With the laptop plugged in and the HAT boost off, the laptop runs the Pico through D1 (good for P-13) and **also back-feeds the HAT's VCC5V0_SYS** at VBUS minus D1's drop. With the boost on, whichever is higher feeds VSYS. No reverse path into the laptop (D1 blocks it). | SCH Type-C |
| Turning the Pico off | Pin 37 (3V3_EN) switches **only the 3.3 V buck**; VDD_0V9, VCC_DDR and VCC_1V8 stay on. Pulling it low alone breaks the RV1106 rail order, so don't use it as an off switch. A real off needs VSYS switched on the HAT (and the D1 back-feed handled). | SCH 3.3 V block, Step 1 (U4 EN tied to VCC5V0_SYS) |
| Input range | **Not stated.** The regulator part numbers are not printed in SCH, and the wiki and store give no input range ("USB Type-C connector for power supply"). Treat VSYS as **5 V nominal** until the parts are identified. | SCH, WIKI, https://www.luckfox.com/EN-Luckfox-Pico-Pro?tag=RV1106 |
| 3V3(OUT) load | Unknown rating (U6 unlabelled, L3 2.2 µH 2520). Use it only as the I/O reference, pull-ups and the expander; the radios keep their own regulators. | SCH 3.3 V block |
| Idle and sleep current | **No source.** Luckfox publishes none. Rev 1's community figure for whole Luckfox boards is 22-56 mA at 5 V, unverified (R1 power budget §T104). Pico-only loads besides the SoC: the VBUS divider (≈ 0.18 mA, only with USB in), the Ethernet PHY (inside the RV1106, power it down in the device tree), user LED GPIO3_C6, RTC diode path. **MEASURE** on a Pico: VSYS current in run, `freeze`, `mem`. | R1 `power-budget.md`; SCH |
| Wake from sleep | `mem` wakes only on GPIO0 or the PMU timer (R1 T104). The header has no GPIO0, so radio interrupts can't wake the Pico from `mem`; GPS-timed windows (F-6) still can, through the PMU timer. The PMU can also take an SDIO wake (TRM p.264-265), but the Luckfox kernel doesn't enable it. | R1 `power-budget.md` §RV1106 low-power modes |

## Open points

1. Owner: is a 0-spare GPIO budget acceptable, or should the expander be 16-bit?
2. Owner: duty cycling without radio wake from `mem` (timer-only wakes, or `freeze`, or the HAT switches VSYS off
   and the C5 wakes the Pico by power-up).
3. Check on a Pico: R24/R41/R26 fitting, VSYS current in each state, SDIO signal quality through the header at 50 MHz.
4. Identify the Pico's regulators (photo of the board) to get the VSYS input range.
