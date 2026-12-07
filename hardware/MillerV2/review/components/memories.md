# Memories review: U10/U11 (PSRAM), U2 (RP2040 boot flash), U5 (FPGA config flash, DNP)

## 1. Header

| Ref | Value / fields (netlist `q.py val`) | Exact variant assumed | Datasheet(s) used |
|---|---|---|---|
| U10, U11 | `LY68S3200SLT`, symbol `OLIMEX_IC:LY68S3200SLT(SOIC-8_150mil)`, fp `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm` | Lyontek LY68S3200SLT = 8-pin 150 mil SOP, tape & reel, 1.8 V, 100 MHz, -25..85 °C (LY68S3200SLT.pdf p11, Ordering Information) | `datasheets/LY68S3200SLT.pdf` Rev 1.2 (Dec 2015), read in full (PDF pp1-12). PDF page numbers are cited below; the printed page number is one lower. |
| U2 | `ZD25WQ16C`, symbol `Memory_Flash:W25Q16JVSS`, fp `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm`, Datasheet field `lcsc.com/datasheet/C5353597.pdf` | Zetta ZD25WQ16C. The package code is **not in the value field**. The footprint implies code **S** (208 mil SOP8). | `datasheets/ZD25WQ16C.pdf` (revision history p87: v1.3, 2022-10-18). Read pp1, 4-5, 10-12, 14, 22-23, 73-74, 77-79, 82-87. |
| U5 (DNP) | Value `NA`, field `Value 2M = ZD25WQ16CSIGT(SOIC-8_208mils)`, symbol `OLIMEX_IC:W25Q16BV`, fp `Package_SO:SOIC-8_5.3x5.3mm_P1.27mm`, no Datasheet field | Intended fit (per the `Value 2M` field) is ZD25WQ16CSIGT, 208 mil. As requested, I also checked it against the W25Q16JV the symbol name suggests. | `datasheets/W25Q16JV.pdf` Rev D (12 Aug 2016): p5 (features), p6 (Fig 1a and pin description), p57 (9.2 Operating Ranges), p58 (9.3 Power-up), p59 (DC). Also ZD25WQ16C.pdf as above. |

Supporting sources:
- `GateMate_DS1001.pdf`: p140 Table 3.1 (CFG_MD), p141 Table 3.2 (config pins and reset categories), p142 Fig 3.6/3.7, p148 §3.4.4, p157 Table 4.1, p161 Table 4.5.
- `references/gatemate_pin_list/gatemate-ccgm1a1-pinlist.csv` (bank and VDD_WC/VDD_WA balls).
- `RP2040.pdf`: p132 §2.8.1.2, p295-297 PADS_QSPI reset values, p592-593 Table 646.
- `RP2040_hw_design.pdf` §"Flash" (pdftotext page 10: QSPI_SS pull-up and the 1 kΩ BOOTSEL resistor).
- `MIC5219.pdf`: p5 (Vout accuracy), p17 Eq. 4-14.
- Olimex `GateMateA1-EVB_Rev_C.pdf`, used as a reference design only.
- One distributor lookup: lcsc.com/product-detail/C5353597.html reports MPN **ZD25WQ16CSIGT, SOP-8-208mil**. This is a distributor page, not a primary source.
- PCB coordinates were read from `MillerV2.kicad_pcb` only to see which decoupling capacitor sits next to which IC (informational).

Rails (rails.md and the netlist):
- `+1V8` comes from U9 MIC5219-ADJ. R57 and R58 are both `ToDo`, so the voltage is **undefined**.
- `+2V5` comes from U12 MIC5219-ADJ. R67 and R68 are both `ToDo`, so the voltage is **undefined**.
- Bank WC (VDD_WC balls A2, C2, D5, F2, F5; the pin list has exactly 5) is all on `+1V8`.
- Bank WA (VDD_WA balls N5, P3, P5, T1, U3) is all on `+2V5`.
- RP2040 U7 IOVDD (pins 1, 10, 22, 33, 42, 49) is on `+2V5`.

## 2. Pin tables

### U10 LY68S3200SLT (pinout: LY68S3200SLT.pdf p2 "Pin Configuration" and "PIN DESCRIPTION"; package p10)
Footprint SOIC-8 3.9x4.9 P1.27 matches the 150 mil SOP outline (p10: E1 = 3.90 BSC, E = 6.00 BSC, D = 4.90 BSC, e = 1.27; JEDEC MS-012 AA). The footprint has 8 pads with no exposed pad. All 8 pads carry the same nets as the schematic (pins/U10.md).

| Pin | Name (DS) | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | CE# | `PSRAM_CS#` (U1.E3 IO_WC_A4, U11.1, R48 10k → +1V8) | OK / CHECK | Pin matches (p2). The pull-up goes to the PSRAM's own VCC rail, so CE# tracks VCC at power-up as required (p3 "CE# should remain HIGH (track VCC within 200mV)"). Leakage is ≤1 µA × 2 PSRAMs (p4 ILI) plus ≤1 µA for the FPGA (DS1001 p161 IIH), so the drop across 10k is <30 mV. CE# is shared with U11; see MEM-6. |
| 2 | SO/SIO[1] | `PSRAM_DATA1` → U1.D2 IO_WC_B5 | OK | p2. Bank WC. |
| 3 | SIO[2] | `PSRAM_DATA2` → U1.D3 IO_WC_A6 | OK | p2. |
| 4 | VSS | `GND` | OK | p2. |
| 5 | SI/SIO[0] | `PSRAM_DATA0` → U1.D1 IO_WC_A5 | OK | p2. The DATA0..3 ↔ SIO0..3 order is consistent and matches the Olimex EVB ball map (D1..D4). |
| 6 | SCLK | `Net-(U10-SCLK)` → R62 33 Ω → `PSRAM_SCLK` (U1.E4 IO_WC_B4) | OK / NOTE | p2. Uses a series terminator. SCLK is shared with U11 through R63 (MEM-6). It is not held LOW during power-up (MEM-5). |
| 7 | SIO[3] | `PSRAM_DATA3` → U1.D4 IO_WC_B6 | OK | p2. |
| 8 | VCC | `+1V8` (U9 out, plus VDD_WC ×5, C34/C68/C69 100n, C35/C70 4u7) | **ERROR** | Requires 1.65-1.95 V (p4 DC table), with an absolute maximum of 2.3 V (p2). Rail voltage is undefined: R57/R58 = ToDo (MEM-1). C68 100n sits about 5.5 mm from U10 on the PCB. The datasheet gives no decoupling requirement. |

### U11 LY68S3200SLT (same datasheet references as U10)
| Pin | Name (DS) | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | CE# | `PSRAM_CS#` (shared with U10, R48 10k → +1V8) | OK / CHECK | As U10.1; see MEM-6. |
| 2 | SO/SIO[1] | `PSRAM_DATA5` → U1.C4 IO_WC_B7 | OK | p2. |
| 3 | SIO[2] | `PSRAM_DATA6` → U1.B1 IO_WC_A8 | OK | p2. |
| 4 | VSS | `GND` | OK | p2. |
| 5 | SI/SIO[0] | `PSRAM_DATA4` → U1.C3 IO_WC_A7 | OK | p2. |
| 6 | SCLK | `Net-(U11-SCLK)` → R63 33 Ω → `PSRAM_SCLK` (U1.E4) | OK / NOTE | Same as U10.6. |
| 7 | SIO[3] | `PSRAM_DATA7` → U1.B2 IO_WC_B8 | OK | p2. |
| 8 | VCC | `+1V8` | **ERROR** | As U10.8 (MEM-1). C69 100n sits about 5.4 mm from U11. |

### U2 ZD25WQ16C (pinout: ZD25WQ16C.pdf p5 Fig "8-LEAD VSOP/SOP" and Table-1)
The footprint is SOIC-8 5.3x5.3 (208 mil). The pad centres are at ±3.5875 mm and each pad is 1.625 mm long, so pads span 2.78-4.40 mm from the centreline (from the .kicad_pcb). There are 8 pads and no exposed pad, and the pad nets match the schematic. The package question is covered in MEM-2.

| Pin | Name (DS) | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | CS# | `/DirtyJtag/CSn` → U7.56 QSPI_SS, R14 10k → +2V5, R15 1k → RP-BOOT1 → GND | OK | p5. The pull-up goes to the flash's own VCC rail, as the RP2040 HW design guide requires ("chip-select input to be at the same voltage as its own … supply pin as the device is powered up"). The 1 kΩ BOOTSEL resistor also matches the guide. |
| 2 | SO (IO1) | `/DirtyJtag/IO1` → U7.55 QSPI_SD1 | OK | p5. |
| 3 | WP# (IO2) | `/DirtyJtag/IO2` → U7.54 QSPI_SD2 | CHECK | p5. No pull-up is fitted. QE = 0 by default (p10 "QE bit"; p77 §5.2: status register delivered as 00h), so this pin acts as WP#. See MEM-8. |
| 4 | VSS | `GND` | OK | p5. |
| 5 | SI (IO0) | `/DirtyJtag/IO0` → U7.53 QSPI_SD0 | OK | p5. |
| 6 | SCLK | `/DirtyJtag/CLK` → U7.52 QSPI_SCLK | OK | p5. |
| 7 | HOLD# (IO3) | `/DirtyJtag/IO3` → U7.51 QSPI_SD3 | CHECK | p5. The part has no hardware RESET# function (p74: "has no hardware reset pin"; SFDP p73 "HW Reset# pin 0b"), so the symbol name `~HOLD/~RESET/IO3` is cosmetic only. No pull-up is fitted; see MEM-8. |
| 8 | VCC | `+2V5` | CHECK | Any value from 1.65 to 3.6 V is acceptable (p1, p4, p78 Table-17). 2.5 V falls in the faster "2.3-3.6 V" column (p11 note: "R means VCC range=2.3V~3.6V"; p79 Table-18). The rail is undefined (R67/R68 ToDo); see MEM-1b. C5 100n sits about 4.5 mm away. |

### U5 (DNP; intended ZD25WQ16CSIGT; symbol W25Q16BV) (pinout: W25Q16JV.pdf p6 Fig 1a, "SOIC 150/208-mil … Package Code SN, SS, ST"; ZD25WQ16C.pdf p5)
Both candidate parts have the same SOIC-8 pinout. The 208-mil footprint matches W25Q16JV package code SS (p65 §10.3) and ZD code S (p82).

| Pin | Name (DS) | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | /CS | `/FpgaMisc/FPGA_SPI_CSN` → U1.N3 SPI_CS_N | OK | W25Q p6 / ZD p5. The FPGA pin has an internal pull-up (DS1001 p141 Table 3.2: N3 "pull-up"; p161 RPU 50 kΩ). That pull-up is on VDD_WA = +2V5, the same rail as U5 VCC, so /CS tracks VCC (W25Q p58 Fig 58a). With U5 not fitted the net is held high by that pull-up and does not float. |
| 2 | DO (IO1) | `/FpgaMisc/FPGA_SPI_D1` → U1.P1 SPI_D1 | OK / NOTE | Flash output to FPGA input (DS1001 p141: P1 SPI_D1 is "I", category 4). With U5 DNP this FPGA input floats with no pull (MEM-10). |
| 3 | /WP (IO2) | `/FpgaMisc/FPGA_SPI_D2` → U1.R2, R28 10k DNP → +2V5 | NOTE | DS1001 p142 Fig 3.6 shows 10k pull-ups on IO2/IO3 for single/dual mode. If U5 is fitted with a QE = 0 part, R28 must also be fitted (MEM-9). With U5 DNP the pin floats (MEM-10). |
| 4 | GND | `GND` | OK | |
| 5 | DI (IO0) | `/FpgaMisc/FPGA_SPI_D0` → U1.P2 SPI_D0 | OK | FPGA output in SPI-master mode (DS1001 p141, category 3). |
| 6 | CLK | `/FpgaMisc/FPGA_SPI_CLK` → U1.N4 SPI_CLK, R24 10k DNP → +2V5 | OK / NOTE | Floats when U5 is DNP and the FPGA is not the SPI master (MEM-10). |
| 7 | /HOLD (IO3) | `/FpgaMisc/FPGA_SPI_D3` → U1.R1, R27 10k DNP → +2V5 | NOTE | As pin 3 (MEM-9, MEM-10). |
| 8 | VCC | `+2V5` (decoupling C37 100n, also DNP, about 6.5 mm away) | CHECK | The intended ZD25WQ16CSIGT works at 2.5 V (1.65-3.6 V). A W25Q16JV, which the symbol name suggests, does **not**: it needs 2.7-3.6 V (W25Q p5; p57 §9.2). See MEM-3. |

## 3. Findings

**MEM-1. ERROR: U10.8 / U11.8 (and U1 VDD_WC A2/C2/D5/F2/F5), net `+1V8`. The PSRAM supply voltage is undefined.**
- Design: `+1V8` is the output of U9 MIC5219YM5 (adjustable). The feedback divider R57 (`+1V8` → ADJ) and R58 (ADJ → GND) are both value `ToDo`. Nothing else on the net sets the voltage.
- Spec:
  - LY68S3200: VCC 1.65-1.95 V (LY68S3200SLT.pdf p4 DC table); absolute maximum VT1 2.3 V (p2).
  - GateMate VDDIO 1.1-2.7 V (DS1001 p161 Table 4.5). Bank WC and the PSRAM share the rail, so their I/O levels match only if the rail really is 1.8 V.
  - MIC5219: Vout = 1.242 V × (1 + Rtop/Rbot) (MIC5219.pdf p17 Eq. 4-14), with ±2 % accuracy over temperature (p5).
- Fix: Rtop/Rbot = 0.449. Example: R57 = 4.53 kΩ and R58 = 10.0 kΩ (both 1 %) give 1.242 × 1.453 = **1.805 V**. The worst case (±2 % regulator, ±1 % resistors) is about 1.76-1.85 V, inside 1.65-1.95 V. Confirm the R1/R2 naming against MIC5219 Fig 4-7 in the regulator review. Any choice that produces ≥2.3 V will damage both PSRAMs.

**MEM-1b. CHECK: U2.8 / U5.8, net `+2V5`. Undefined (R67/R68 ToDo). Owned by the regulator review.**
- For these flashes, any value from 1.65 to 3.6 V works (ZD25WQ16C.pdf p78). The ≥2.3 V speed grade applies only at 2.3 V or above (p79).

**MEM-2. WARNING: U2 (all pins). The package code is not specified. The footprint is 208 mil, but the only outline in the datasheet is 150 mil.**
- Design:
  - Value is `ZD25WQ16C` with no suffix.
  - Footprint is `SOIC-8_5.3x5.3mm` (208 mil). Its pads lie 2.78-4.40 mm from the centreline.
  - The Datasheet field points at LCSC C5353597. LCSC's product page lists this as **ZD25WQ16CSIGT, SOP-8-208mil** (distributor, not primary).
  - The Olimex EVB Rev C uses `ZD25WQ16CSIGT(SOIC-8_208mils)` in the same position.
- Spec:
  - Ordering code: "S: 208mil SOP8, T: 150mil SOP8, O: 173mil TSSOP8, U/E: USON8" (ZD25WQ16C.pdf p82 §6).
  - The package list on p4 and §7 (p83-86) document only SOP8 **150 mil** (E 5.80-6.20, L 0.50-0.80), TSSOP8 and USON. No 208-mil outline is given, so the 208-mil dimensions are **UNVERIFIED – datasheet needed**.
  - A 150-mil ("T") part on this footprint would put the lead toe at 2.9-3.1 mm from the centreline. That overlaps the pad by only about 0.1-0.3 mm of a 0.5-0.8 mm foot, which is not a reliable joint.
- Fix: set an explicit MPN field `ZD25WQ16CSIGT` (or ...CSIGR). Get Zetta's 208-mil package drawing to confirm the land pattern. Alternatively, change to the 150-mil part and a SOIC-8_3.9x4.9 footprint.

**MEM-3. CHECK: U5 (DNP), net `+2V5`. A W25Q16-family part must not be fitted on +2V5.**
- Design: symbol `OLIMEX_IC:W25Q16BV`, value `NA`, field `Value 2M = ZD25WQ16CSIGT(SOIC-8_208mils)`, VCC = `+2V5`. The FPGA side is VDD_WA = `+2V5`.
- Spec:
  - W25Q16JV: "Single 2.7V to 3.6V supply" (W25Q16JV.pdf p5). Operating range VCC 2.7-3.0 V or 3.0-3.6 V (p57 §9.2). It is out of spec at 2.5 V.
  - ZD25WQ16C: 1.65-3.6 V (p78), so it is fine.
  - The pinout and 208-mil footprint fit either part (W25Q p6 Fig 1a, package code SS; ZD p82 code S).
- Fix: make the value and BOM field the 2.5 V-capable part (for example `ZD25WQ16CSIGT`) and keep it marked DNP. Do not substitute W25Q16JV or W25Q16BV. The 1.8 V Winbond "JW" parts are also excluded, because they cannot run at 2.5 V.

**MEM-5. NOTE: U10.6 / U11.6 and the PSRAM_DATA0..7 nets. Power-up pin states are not held LOW.**
- Design:
  - PSRAM_SCLK and DATA0..7 have no pulls.
  - The FPGA bank WC pins are "disabled / high-z" until configuration (pin list rows E4, D1…: reset category 1). Configuration is by JTAG from the RP2040 and can happen much later than PSRAM power-up.
  - CE# is held high by R48.
- Spec: "From the beginning of power ramp to the end of the 150µs period, SCLK should remain LOW, CE# should remain HIGH … and SI/SO/SIO[3:0] should remain LOW. After the 150µs period, the device requires at least one clock during CE# high to properly reset the device" (LY68S3200SLT.pdf p3, Power-Up Initialization).
- Assessment: CE# is guaranteed high, so any noise on SCLK is seen while the device is deselected. Gateware must issue the post-init clock with CE# high. The Olimex EVB has the same arrangement: no SCLK pull-down, only a CE# pull-up and 22 Ω series resistors.
- Fix (optional): add a 100 kΩ pull-down on `PSRAM_SCLK` at the FPGA side of R62/R63 to meet the "should remain LOW" wording.

**MEM-6. CHECK: U10.1/U11.1 `PSRAM_CS#` and U10.6/U11.6 via R62/R63 from one ball, U1.E4. The two PSRAMs share CE# and SCLK.**
- Design:
  - One CE# ball (E3) and one SCLK ball (E4). E4 fans out through two 33 Ω resistors.
  - Separate nibbles: U10 is on DATA0..3, U11 on DATA4..7.
  - A single 10k pull-up (R48) serves both chips. The EVB used one per chip; one is sufficient (see the leakage calculation in the U10.1 row).
- Implication: the two devices can only be operated in lockstep, as one 8 MB memory with an 8-bit "dual-QPI" bus. Every command must be driven on both SI lines (DATA0 and DATA4) at once, including Enter-QPI 35h (p3 command table). Neither device can be addressed alone, and in SPI mode both SO outputs return data together. This is a valid architecture with the same ball map as the Olimex EVB, so the gateware must match it.
- Firmware constraints (p4 Command Termination; p5 AC table):
  - CE# low time ≤ 5 µs (tCEM), or refresh is blocked.
  - Fast read/QPI ≤ 100 MHz; normal read 03h ≤ 33 MHz.
- Question for designer: is lockstep operation intended? Independent access would need a second CE# ball.

**MEM-7. CHECK: U1 CFG_MD[3:0] (R5/T5/U4/V4), with U5 DNP. The default configuration mode is SPI Active from a flash that is not fitted.**
- Design: R72-R75 are 10k pull-downs and CFG_SET1 switches pull to +2V5. With all switches open, CFG_MD = 0000.
- Spec:
  - 0x0 = "SPI Active Mode CPOL=0, CPHA=0" (DS1001 p140 Table 3.1). In that mode the FPGA drives SPI_CLK, SPI_CS_N and SPI_D0 (p141 reset category 3) and reads SPI_D1, which floats here.
  - "JTAG configuration works independently of the configuration mode pins … However, in order to avoid conflicts, the pins should be set to 0xC" (p148 §3.4.4).
- Fix: document that CFG_SET1 must be set to MD3 = MD2 = 1 and MD1 = MD0 = 0 when U5 is not fitted. Alternatively, change the default straps for the DNP build. Cross-reference the FPGA config review.

**MEM-8. CHECK: U2.3 WP#/IO2 and U2.7 HOLD#/IO3. No pull-ups, and QE = 0 at delivery.**
- Design: these pins connect only to U7.54 and U7.51. There are no resistors.
- Spec:
  - QE = 0 by default, so "both WP# and HOLD# pins are enabled" (ZD25WQ16C.pdf p10). The status register is delivered as 00h (p77 §5.2).
  - RP2040 PADS_QSPI GPIO_QSPI_SD0..3 reset with PUE = 0 and PDE = 0 (RP2040.pdf p295-297).
  - The bootrom XIP-exit sequence briefly applies pull-ups to IO[3:0]. It then reads boot2 with 03h while "all other IOs Hi-Z" (p132 §2.8.1.2). The datasheet does not say whether the pull-ups are still active during that read.
  - If HOLD# floats low, the 03h boot2 read is paused (p8, HOLD description).
- Assessment: the Raspberry Pi and Olimex EVB reference designs also have no pull-ups and work in practice. The risk is low but is not guaranteed by the documents.
- Fix (optional): add 10k pull-ups to +2V5 on IO2 and IO3. Alternatively, accept the risk based on reference-design practice. The boot2 image must set QE. ZD25WQ16C supports 35h and 01h with two bytes (p14), so `boot2_w25q080` is command-compatible.

**MEM-9. NOTE: U5.3/U5.7/U5.6 with R27/R28/R24 and C37, all DNP. Population rule if U5 is fitted.**
- If U5 is fitted, also fit C37 (100n, U5's only nearby decoupling) and R27/R28 (10k to VDD_WA). DS1001 p142 Fig 3.6: IO2/IO3 "should have pull-up resistors" in single/dual mode, because a QE = 0 ZD25WQ16C would otherwise see floating WP#/HOLD#. R24 on CLK is optional.
- Also confirm that CFG_MD is set to SPI Active (0x0-0x3).

**MEM-10. NOTE: U1.P1/R2/R1 (SPI_D1/D2/D3, category 4 inputs) and N4/P2 (SPI_CLK/D0 in non-master modes), with U5 DNP. These inputs float.**
- Design: with U5, R24, R27 and R28 all DNP, these nets have no other connection. Only N3 has an internal pull-up (DS1001 p141).
- Spec: GateMate GPIO "IDD,max 158 µA maximum supply current at GPIO input at transition point" (p161 Table 4.5). A floating input costs bias current only. No functional input on these pins is used in JTAG mode (p148).
- Fix: none required. Fitting R24/R27/R28 (and a pull on SPI_D1) would tie them off at negligible cost.

**MEM-11. NOTE: U7 QSPI outputs → U2 inputs. VOH is not guaranteed by the datasheets at rated drive.**
- Spec: RP2040 VOH(min) = 1.78 V at IOVDD = 2.5 V with IOH = 2-12 mA (RP2040.pdf p593 Table 646). ZD25WQ16C VIH(min) = 0.8 × VCC = 2.0 V (p78 Table-17).
- At the flash's CMOS load (ILI ≤ 1 µA, p78) the RP2040 output will sit near the rail, so this works in practice. The table values simply do not close the margin.
- In the other direction: ZD VOH = VCC − 0.2 V = 2.3 V against RP2040 VIH 1.7 V, which is OK. VOL 0.2 V against VIL 0.7 V is OK.

**MEM-12. CHECK: U1 bank WC → U10/U11 inputs. The FPGA VOH/VOL is not specified in DS1001.**
- Spec: LY68S3200 needs VIL ≤ 0.4 V and VIH ≥ VCC − 0.4 V (p4). These are tight CMOS limits.
- DS1001 Table 4.5 (p161) gives input thresholds only. There is no VOH/VOL entry, so FPGA→PSRAM levels are **UNVERIFIED – datasheet needed**. CMOS rail-to-rail at microamp loads is expected.
- PSRAM→FPGA levels are OK: VOH ≥ 0.8 × VCC and VOL ≤ 0.2 × VCC (p4), against GateMate thresholds of 0.43-0.51 × VDDIO.

**MEM-13. NOTE: U2 firmware and clock limits.**
- With DC = 0 (default), EBh uses 6 dummy cycles and is limited to 68 MHz. 86 MHz needs DC = 1 and 10 dummy cycles at VCC ≥ 2.3 V (ZD25WQ16C.pdf p11 dummy table; p79 Table-18 fQ).
- The SDK default (CLKDIV = 2) is ≤ 68 MHz only while clk_sys ≤ 136 MHz. Use CLKDIV ≥ 4, or set DC, if clk_sys is higher.

## 4. Open questions for designer
1. What are the target values for R57/R58 (+1V8) and R67/R68 (+2V5)? +1V8 must land within 1.65-1.95 V with margin (MEM-1).
2. U2: will the MPN be fixed as ZD25WQ16CSIGT (208 mil)? Can Zetta's 208-mil outline be obtained to verify the land pattern (MEM-2)?
3. U5: should the value be changed from `NA`/W25Q16BV to the intended 2.5 V-capable ZD25WQ16CSIGT so that a 2.7 V-minimum W25Q16 cannot be substituted (MEM-3)? If U5 is ever fitted, will R27/R28/C37 be fitted too (MEM-9)?
4. Are the PSRAMs intentionally operated in lockstep (shared CE#/SCLK, 8-bit dual-QPI), or is independent access needed (MEM-6)?
5. With U5 DNP, what is the intended default CFG_SET1 position? Default 0000 = SPI Active; the datasheet recommends 0xC for JTAG (MEM-7).
6. DESIGN_INTENT (ASSUMED) says the FPGA is configured "via JTAG and/or SPI". The FPGA SPI configuration pins connect only to U5 and its DNP resistors, with SPI_FWD on J4.23; the RP2040 has no path to them. Only JTAG configuration is possible from the RP2040. Is that intended?
7. `+1V8` also goes to J4.2. Is the header intended to source or accept 1.8 V? An external supply there would back-feed U9 and the PSRAMs.
