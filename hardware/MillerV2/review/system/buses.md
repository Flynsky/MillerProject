# Phase 2 — System review: buses, level compatibility, connectors (MillerV2)

## 1. Header

| Item | Value |
|---|---|
| Scope | Every inter-IC bus end to end, every cross-rail signal pair (including one side unpowered), clock distribution, connector pin-1/mirroring and current ratings. This is a system review: per-pin checks are in `components/*.md`. This file cross-references them and records only cross-part findings, escalations and severity reconciliations. |
| Revision | branch MergingOlimex @ 78e9b9b + uncommitted sheet edits (same netlist as Phase 1) |
| Connectivity source | `scripts/q.py` on `netlist.xml` (ground truth). Track lengths were computed by parsing `MillerV2.kicad_pcb` segments per net (informational only; layout is out of scope) |
| Phase 1 inputs read | IC1_TUSB1106, U7_RP2040, U1_config, U1_io, U1_power, U6_TXB0108, memories, connectors, clocks_discretes, MIC5219_LDOs, U14_U3_power, leds_buttons |
| Datasheets used here | `GateMate_DS1001.pdf` (DS1001, Nov 2026): p141 Table 3.2 (config pins + reset categories), p160 §3.4 + Fig 3.10 (JTAG scheme, "JTAG ... no longer available once the configuration bank is switched to user I/O"), p161 Table 4.5 (GPIO single-ended). `RP2040.pdf`: p14 Table 2 (GPIO functions), p149–150 §2.9.1 (IOVDD + Caution box), p151 §2.9.6 (supply sequencing), p591–592 Table 646 (IO levels: VIH/VIL on p591, VOH/VOL on p592), p598 Table 655 (IOVDD 1.62–3.63 V, note a: "If IOVDD < 2.5 V, GPIO VOLTAGE_SELECT registers should be adjusted"). `TUSB1106.pdf` (SCAS818E): p3–4 Table 1, p5 Tables 2/4, p6 power-supply configurations + Table 6. `TXB0108.pdf`, `LY68S3200SLT.pdf`, `ZD25WQ16C.pdf`, `USB4216-03-A_GCT.pdf`, `MIC5219.pdf`: as cited in the Phase 1 reports referenced |
| Other sources | `software/jtag_programmer/dirtyJtag.uf2` pin map as reconstructed in U7_RP2040 §2.2 (picotool + disassembly); `software/LAB_GUIDE.md` line 73; `software/usb_phy_test/usb_phy_test.ccf` (via U1_io CCF cross-check); Olimex GateMateA1-EVB Rev C (via Phase 1 comparisons) |
| Assumption for all level math | +2V5 = 2.5 V, +1V8 = 1.8 V, +3V3 = 3.3 V nominal. All four MIC5219 dividers are "ToDo" (LDO-1), so every level result below is conditional on that (see SYS-BUS-4) |

## 2. Bus inventory (end to end)

### 2.1 RP2040 ↔ FPGA configuration JTAG (bank WA, +2V5 both sides)

| Signal | RP2040 (fw pin) | Net | FPGA ball (DS1001 p141) | Direction | Pull | Route | Status |
|---|---|---|---|---|---|---|---|
| TCK | U7.29 GPIO18 (PIN_TCK 18) | JTAG_TCK | R3 JTAG_TCK, cat. 4 input | RP→FPGA | R23 10k → GND | 33.4 mm, 0 vias | OK |
| TMS | U7.30 GPIO19 | JTAG_TMS | T3 JTAG_TMS, cat. 4 input | RP→FPGA | R21 10k → +2V5 | 36.3 mm | OK |
| TDI | U7.27 GPIO16 | JTAG_TDI | T2 JTAG_TDI, cat. 4 input | RP→FPGA | R22 10k → +2V5 | 33.7 mm, 2 vias | OK |
| TDO | U7.28 GPIO17 | JTAG_TDO | U2 JTAG_TDO, cat. 2 output, "low, driver strength 12 mA" | FPGA→RP | none | 31.0 mm, 2 vias | OK |
| SRST | U7.31 GPIO20 (PIN_RST 20) | JTAG_RST | — (single-pin net) | — | — | — | see SYS-BUS-2 |
| TRST | U7.32 GPIO21 | JTAG_TRST | — (single-pin net) | — | — | — | OK (GateMate has no TRST) |

- Directions are correct, and each FPGA ball is the dedicated config-JTAG function (pin list CSV, DS1001 p141).
- The pull scheme equals DS1001 p160 Fig 3.10 exactly: 10k pull-ups to VDD_WA on TMS and TDI, 10k pull-down on TCK. TDO is a driven category-2 output and needs no pull. (Olimex used a TDO pull-up and a TCK pull-up, per U7_RP2040 rows 28/29; either is harmless.)
- Signal integrity: there is no series resistor. The traces are 31–36 mm, i.e. a flight time of about 0.2 ns. That is electrically short against RP2040 pad edges in the ns range, and the bus is point-to-point with one load. OK. A 22–33 Ω source resistor at U7.29 would be optional (NOTE only, SYS-BUS-8).
- Levels: same rail (+2V5) on both sides. See §3.

### 2.2 RP2040 ↔ FPGA UART (bank SA)

| Port | RP2040 | Fw function (U7 §2.2, disasm) | Net | FPGA ball | FPGA must use the ball as |
|---|---|---|---|---|---|
| /dev/ttyACM0 | U7.15 GPIO12 | UART0 **TX** (`cdc_uart_init(uart0, rx=13, tx=12)`; RP2040.pdf p14 Table 2: GPIO12 F2 = UART0 TX) | DBG-UART_TX | R9 (IO_SA_A6) | **input (FPGA RX)** |
| /dev/ttyACM0 | U7.16 GPIO13 | UART0 RX | DBG-UART_RX | T9 (IO_SA_B6) | **output (FPGA TX)** |
| /dev/ttyACM1 | U7.6 GPIO4 | UART1 TX | IBEX_~{RESET} (also J3.6, R25) | R7 | input |
| /dev/ttyACM1 | U7.7 GPIO5 | UART1 RX | GPIO5 | T7 | output |
| stdio | U7.2 GPIO0 / U7.3 GPIO1 | UART0 TX / RX (`stdio_uart_init_full(uart0,115200,0,1)`) | IBEX_~{TMS} / IBEX_~{TCK} | U5 / V5 | (Ibex JTAG — conflict, SYS-BUS-1) |

- The hardware crossover is correct: the RP TX net goes to one ball and the RP RX net to another, and the wiring is identical to Olimex (U7_RP2040 §2.2).
- The *documentation* is reversed: LAB_GUIDE.md line 73 says "T9 (FPGA RX), R9 (FPGA TX)". See SYS-BUS-3.
- GPIO0 and GPIO12 are both muxed to UART0 TX, so **every byte the host sends to ttyACM0 is also transmitted on IBEX_~{TMS}** (U5/J3.10). GPIO1 and GPIO13 are both UART0 RX. How the RP2040 combines two pads selected for one peripheral input is not documented (searched RP2040.pdf: no statement), so this is UNVERIFIED. Part of SYS-BUS-1.

### 2.3 RP2040 QSPI ↔ U2 ZD25WQ16C (+2V5 both)

U7.56 CSn → U2.1 (R14 10k pull-up to +2V5; R15 1k + RP-BOOT1 to GND = BOOTSEL). U7.52 SCLK → U2.6 (9.3 mm). U7.53/55/54/51 SD0..3 → U2.5/2/3/7. There are no series resistors. This matches the RP2040 minimal design topology. Levels: MEM-11 (RP VOH 1.78 V vs ZD VIH 0.8·VCC = 2.0 V on paper; the CMOS load closes it in practice). WP#/HOLD# float until QE: MEM-8 (CHECK). No system-level addition.

### 2.4 FPGA SPI configuration bus (bank WA)

- U1 N3 CS_N / N4 CLK / P2 D0 / P1 D1 / R2 D2 / R1 D3 connect **only** to U5 (DNP) and the DNP pulls R24/R27/R28. No RP2040 GPIO is on these nets.
- **Nobody can master or serve this bus as built.** SPI active mode (CFG_MD = 0x0–0x3, the board default 0000) has no flash. SPI passive mode (0x4–0x7) has no external master. JTAG is the only configuration path (U1_config-3/-4, MEM-7, CHECK).
- R4 SPI_FWD (cat. 2, "O, low, driver strength 12 mA", DS1001 p141) drives J4.23 low from reset (J4-6).

### 2.5 FPGA ↔ PSRAM U10/U11 (bank WC, +1V8 both)

- One CE# ball (E3, R48 10k pull-up to +1V8) and one SCLK ball (E4). E4 fans out through R62/R63 33 Ω, one per chip (each branch 3.8 mm after its resistor; trunk 29.3 mm, 5 vias).
- Data: U10 on DATA0..3, U11 on DATA4..7, point to point.
- This is a valid ganged ×8 QPI arrangement with both devices in lockstep (MEM-6 CHECK). Directions are bidirectional by protocol.
- Power-up SCLK/SIO-low requirement: U1_io-3 / MEM-5 (NOTE). Same rail, so no cross-rail level issue.

### 2.6 FPGA ↔ TUSB1106 (bank WB +2V5 ↔ IC1 VCC(I/O) = +2V5 via R55)

| IC1 pin | Datasheet function and direction (TUSB1106.pdf p3–4 Table 1) | Net | FPGA ball | CCF dir | Pull | Status |
|---|---|---|---|---|---|---|
| 2 SOFTCON | input, active HIGH | TranFTCO_N | K1 | out | none | floats until configured (IC1-2/U1_io-1, WARNING) |
| 3 ~OE | input, active LOW | Tran~{OE} | K4 | out | none | same |
| 4 RCV | output | TranRCV | K3 | in | — | OK |
| 5 VP | output | TranVP | J3 | in | — | OK |
| 6 VM | output | TranVM | J4 | in | — | OK |
| 7 SUSPND | input | TranSUSPDN | H1 | out | none | floats |
| 10 SPEED | input | TranSpeed | L3 | out | none | floats |
| 13 VPO | input | TranVPO | L4 | out | none | floats |
| 14 VMO | input | TranVMO | L1 | out | none | floats |

- All directions are consistent: the datasheet, the netlist and `usb_phy_test.ccf` agree on all 9 signals (U1_io CCF table).
- Leftover labels `RCV` (N2) and `SUSPEND` (N1) are single-pin nets on the FPGA only (U1_io-2), and are not connected to IC1. Harmless.
- System aggravation of IC1-2: the board has no configuration flash (§2.4), so "FPGA unconfigured" is the normal state from power-up until a host runs openFPGALoader. That can be indefinitely long, and the floating ~OE/SOFTCON window is not a short boot transient. This supports WARNING.

### 2.7 USB ports

| Item | J2 (TUSB1106, FS device) | J5 (RP2040 DirtyJTAG) |
|---|---|---|
| D+ path | IC1.12 → R38 33 Ω → J2.A6/B6 (Dp1/Dp2, USB4216 p1) | U7.47 USB_DP → R7 33 Ω → J5.A6/B6 |
| D− path | IC1.11 → R37 33 Ω → J2.A7/B7 (Dn1/Dn2) | U7.46 USB_DM → R6 33 Ω → J5.A7/B7 |
| Swap? | No | No |
| Series R | 33 Ω: matches TUSB1106 p10 note 2 (33 Ω ±1 %); tolerance not specified (IC1-7) | 33 Ω, but RP2040 requires 27 Ω (U7_RP2040-4) |
| Pull-up | **R36 1.5k on D− fitted, R33 on D+ DNP → low-speed attach** (IC1-1) | internal to RP2040 |
| Routed length (connector→R, R→IC) | D+ 5.6 + 2.2 mm, D− 7.0 + 2.2 mm (mismatch 1.4 mm, irrelevant at FS) | D+ 7.5 + 2.8 mm, D− 6.7 + 3.1 mm |
| CC1/CC2 | R8 / R80 5.1k to GND (UFP Rd) — OK | R3 / R79 5.1k to GND — OK |
| VBUS | directly on +5V (back-feed: IC1-3, USB-3, D2-2) | via D2 Schottky to +5V |
| ESD | none external; TUSB1106 integrated ±8 kV IEC contact on D± (p7) | none; RP2040 has no IEC rating (USB-7) |
| Shell | footprint pads "0", no PCB net (USB-1) | same |

### 2.8 ISO 7816 path (FPGA bank EA +2V5 → U6 TXB0108 → J1, VCCB = ISO)

| FPGA ball | A-side net | U6 A→B | B-side net | J1 pin | ISO 7816 function | Driver type needed |
|---|---|---|---|---|---|---|
| J18 | iso_rst | A1→B1 (1→20) | /ISO_RST | 3 | C2 RST | push-pull, out → OK on TXB |
| J17 | iso_clk | A2→B2 (3→18) | /ISO_CLK | 4 | C3 CLK | push-pull, out → OK |
| J16 | iso_IO | A3↔B3 (4↔17) | /ISO_IO | 5 | C7 I/O | **open-drain, bidirectional → TXB cannot (U6-2 ERROR)** |
| J15/H16/H15 | iso_ASO/AS1/AS2 | A4–A6 ↔ B4–B6 | /ISO_AS0..2 | 6–8 | not ISO 7816 contacts | unknown (J1-3 CHECK) |
| — | +2V5 | A7/A8 tied to VCCA, B7/B8 open | — | — | — | U6-5 NOTE |
| OE | +2V5 hard | — | — | — | — | U6-3 WARNING |
| — | ISO (U3 5 V / U4 adj.) | VCCB | ISO | 2 | C1 VCC | VCCA ≤ VCCB violated at 1.8 V (U6-1 ERROR) |

Enables: isoV0 (G16) → U3.3 with R29 10k pull-down. isoV1 (G17) → U4.3 with R26 10k pull-down. Both sources are off while the FPGA is unconfigured (OK). Both can be on together (U1_io-6/U14U3-7 CHECK).

### 2.9 J3 Ibex JTAG vs RP2040 GPIO0–4 (bank SA, +2V5)

| J3 pin (CCW footprint = ARM 10-pin position per connectors §3a) | Net | FPGA | RP2040 | Fw use of that GPIO | Contention with an external probe |
|---|---|---|---|---|---|
| 10 (TMS) | IBEX_~{TMS}, R30 10k↑ | U5 | GPIO0 | UART0 TX, push-pull, idle high | **yes** |
| 9 (TCK) | IBEX_~{TCK} | V5 | GPIO1 | UART0 RX (input) | no drive conflict; the probe TCK enters the RP2040 UART0 RX |
| 8 (TDO) | IBEX_~{TDO} | R6 | GPIO2 | unused (default input) | no |
| 7 (TDI) | IBEX_~{TDI} | T6 | GPIO3 | unused | no |
| 6 (nRESET) | IBEX_~{RESET}, R25 10k↑ | R7 | GPIO4 | UART1 TX, push-pull, idle high | **yes** |

See SYS-BUS-1.

### 2.10 Other RP2040 ↔ FPGA links (all +2V5)

- GPIO5–11, 14, 15, 26–29 → T7, U7, V7, R8, T8, U8, V8, R10, T10, R11, P11, U10, V10: a general bus with no series resistors. Only GPIO5 (UART1 RX) is used by the stock firmware.
- Clock links: GPIO22 = CLOCK GPIN1 ← FPGA N15 (net GPIN1). GPIO23 = CLOCK GPOUT1 → CLK1 (P12). GPIO24 = CLOCK GPOUT2 → CLK2 (P14) (RP2040.pdf p14 Table 2, F8). The directions are consistent with clock-capable functions on both ends. The stock firmware does not drive GPIO22–24, so CLK1/CLK2 sit at the RP2040 pad default.
- JTAG_LED: GPIO25 (fw LED output) and FPGA R14 are on the same net, so the FPGA must leave R14 as an input (U1_config-11 NOTE).
- RUN ↔ ~{RST_FPGA} via R10 100 Ω (U7_RP2040-2/-3, U1_config-12). See SYS-BUS-2.

### 2.11 J4 extension header

Covered pin by pin in connectors §5 (EB bank 2.5 V I/O, SerDes, ~{RST_FPGA}, SPI_FWD, CLK0 via R50, CLK3 via R59, +2V5, +1V8, 2 × GND). System additions: SYS-BUS-7 (back-powering), and the CLK0 stub severity in §6.

### 2.12 Clock distribution

| Clock | Source | Path | Load | Notes |
|---|---|---|---|---|
| CLK0 10 MHz | CR1 ECS-TXO-3225MV-100 (VDD +2V5, OE pin tied +2V5) | CR1.3 → 2.0 mm → R5 100 Ω → CLK0 trace 35.8 mm, 3 vias → U1.N14; branch R50 100 Ω → 9.6 mm → J4.27 (open) | FPGA N14 (SB bank +2V5) | The stub sits behind 100 Ω, and 9.6 mm ≈ 60 ps against ns edges, so it is electrically short. SI impact is negligible. The contention risk exists only if something drives J4.27 (§6 reconciliation) |
| CLK3 | J4.28 | R59 100 Ω → R13 | — | OK |
| CLK1/CLK2 | RP2040 GPOUT1/2 | 53.1 / 72.4 mm, 4 vias each | FPGA P12/P14 | Unused by stock fw. NOTE: long, no series R; add a source resistor if ever used as a clock |
| 12 MHz RP2040 | Y1 ABM8-272-T3 | XIN direct, XOUT via R9 100 Ω, C6/C7 18 pF | RP2040 | U7_RP2040-5 WARNING (load caps / R9 deviate from both references) |

## 3. Level compatibility (every IC pair; datasheet thresholds)

Thresholds used:
- GateMate (DS1001 p161 Table 4.5): VIH ≤ 0.51·VDDIO (no Schmitt, max) or 0.67·VDDIO (Schmitt, max); VIL ≥ 0.45·VDDIO (no Schmitt, min) or 0.31·VDDIO (Schmitt, min); VIN −0.4…VDDIO+0.4 V. **No VOH/VOL specified.**
- RP2040 at IOVDD 2.5 V (RP2040.pdf p591–592 Table 646): VIH ≥ 1.7 V, VIL ≤ 0.7 V, VOH ≥ 1.78 V, VOL ≤ 0.4 V at rated IOH/IOL; VIN ≤ IOVDD+0.3 V.

| Pair | Rails | Driver → receiver | Calc | Result |
|---|---|---|---|---|
| RP2040 → FPGA (JTAG TCK/TMS/TDI, UART TX, IBEX TMS/RESET, GPIOx, GPOUT) | +2V5 / +2V5 | VOH 1.78 V vs VIH 1.675 V (Schmitt) / 1.275 V; VOL 0.4 V vs VIL 0.775 / 1.125 V | high margin 0.1 V (Schmitt) at **rated** 2–12 mA; at the µA CMOS load the output is near the rail | OK |
| FPGA → RP2040 (JTAG_TDO, UART RX (T9), T7, GPIN1, IBEX TDO, any bidirectional GPIO) | +2V5 / +2V5 | FPGA VOH not in DS1001 vs RP2040 VIH 1.7 V = **0.68·VDDIO**, which is higher than GateMate's own worst-case Schmitt threshold | UNVERIFIED – datasheet needed | CHECK (SYS-BUS-5) |
| FPGA ↔ TUSB1106 | +2V5 / VCC(I/O) +2V5 | TUSB VOH ≥ 1.9 V, VOL ≤ 0.4 V (p9) vs FPGA thresholds; FPGA → TUSB VIH 0.6·VCC(I/O) = 1.5 V | same rail | OK (IC1 §I/O levels). FPGA VOH unspecified but 1.5 V needs only 0.6·VDDIO |
| TUSB1106 D± ↔ USB host | 3.3 V (Vreg) | USB signalling | — | OK (p7 ROC 0–3.6 V) |
| RP2040 USB ↔ host | USB_VDD +3V3 | — | — | OK |
| RP2040 QSPI ↔ U2 | +2V5 / +2V5 | RP VOH 1.78 V vs ZD VIH 2.0 V on paper | — | NOTE (MEM-11) |
| FPGA WC ↔ PSRAM | +1V8 / +1V8 | PSRAM VIH VCC−0.4 = 1.4 V; FPGA VOH unspecified | — | CHECK (MEM-12) |
| FPGA EA ↔ TXB A-side | +2V5 / VCCA +2V5 | TXB VIH 0.65·VCCA = 1.63 V; VOHA ≥ VCCA−0.4 = 2.1 V vs FPGA 1.675 V | — | OK (U1_io-4) |
| TXB B-side ↔ card | VCCB = ISO (5 / 3 / 1.8 V) | class C: VCCA 2.5 > VCCB 1.8 | — | **ERROR** (U6-1) |
| FPGA isoV1 → U4 EN | +2V5 → MIC5219 VENH ≥ 2.0 V | 2.5 V against 2.0 V, with 10k load | — | CHECK (U1_io-5) |
| FPGA isoV0 → U3 ON | +2V5 → TPS22919 VIH ≥ 1 V | — | — | OK |
| CR1 → FPGA CLK0 | +2V5 / VDD_CLK +2V5 | same rail | — | OK (CR1-3 CHECK only on the rail value) |
| ~{RST_FPGA} node → RP2040 RUN, FPGA RST_N | pulled from PG_Core (5 V via R84/R76) | can exceed IOVDD+0.3/+0.5 | — | WARNING (LDO-5, U7_RP2040-3) |
| J4 Extern / J3 / J1 ↔ external | 2.5 V I/O / ISO | VIN ≤ VDDIO+0.4 = 2.9 V | — | CHECK (U1_io-8, J4-4); SYS-BUS-7 |

## 4. One side unpowered

| Scenario | What happens | Source | Result |
|---|---|---|---|
| Power-up: VDD_CORE (U14 EN = +5V) and +3V3 (U13 EN via R69 from +5V) up; +2V5/+1V8 still off (gated by PG_Core) | TUSB1106: Vreg on, VCC(I/O) off → **Disable mode**: D± 3-state, Vpu off, so no spurious attach in this window | TUSB1106.pdf p6, Table 6 | OK |
| same | RP2040: USB_VDD/VREG_VIN/DVDD on, IOVDD off | RP2040.pdf p151 §2.9.6: "may be powered up or down in any order" | OK |
| same | ~{RST_FPGA} / RUN are pulled toward PG_Core (5 V-referenced) while IOVDD = 0 | LDO-2/-5, U1_config-1 | ERROR/WARNING (existing) |
| +2V5 up, FPGA unconfigured | TUSB inputs float; ~OE may enable drivers, SOFTCON may attach | IC1-2 | WARNING (existing; system-aggravated, §2.6) |
| ISO off (VCCB = 0), VCCA on | TXB B-side high-Z; A-side inputs float unless the FPGA drives them | TXB0108 p20 §9 (via U6-7) | OK / NOTE |
| External reader powering J1.2 (ISO) with the board off or the ISO source off | back-feeds U4 OUT and the U3 body diode into +5V | U14U3-10, LDO-11 | NOTE/CHECK (existing) |
| Powered device on J4 Extern / clock pins while the board is off | VIN > VDDIO + 0.4 V = 0.4 V → out of DS1001 Table 4.5; the board is back-powered through the bank clamps (clamp structure not documented in DS1001: UNVERIFIED) | DS1001 p161 | SYS-BUS-7 NOTE |
| Powered probe on J3 with the board off | J3.1 VTref = +2V5 = 0 V; a VTref-sensing probe will not drive. A fixed-voltage probe back-powers bank SA and RP2040 IOVDD | — | SYS-BUS-7 NOTE |
| Host on J2 with the board powered only from J5 | J2 VBUS is driven by the board; Vpu is applied with no VBUS sense | IC1-3, IC1-5, USB-3 | WARNING (existing) |

## 5. Connectors: pin-1 / mirroring / current ratings

| Conn | Symbol vs footprint | Physical pin-1 | Current | Status |
|---|---|---|---|---|
| J1 2×4 2.54 horiz. | Symbol `Conn_02x04_Counter_Clockwise`, footprint `PinHeader_2x04` odd/even. Pad n = pin n, so copper = netlist, but the drawing implies 1↔8 opposite while the board has 1↔2 opposite (GND pad 1 opposite ISO VCC pad 2) | silk at pad 1 (KiCad std) | ISO ≤ 60 mA (ASSUMED class A max); header rating UNVERIFIED (no datasheet), standard 2.54 mm headers are far above this | CHECK (J1-1): fix the symbol so a cable built from the schematic is not mirrored |
| J3 FTSH-105 2×5 1.27 | CCW symbol + CCW-numbered footprint. They agree, and the physical layout equals the ARM 10-pin positions (connectors §3a) | silk dot at pad 1; Samtec drawing UNVERIFIED (J3-3) | signal only | OK / CHECK (J3-3) |
| J4 2×15 2.54 socket | Odd_Even on odd/even | OK | +2V5/+1V8 exposed; rating UNVERIFIED (no datasheet); external load unbudgeted (J4-3) | NOTE |
| J2/J5 USB4216-03-A | footprint matches GCT layout; shell pads unnumbered (USB-1) | — | VBUS 5 A, GND 6.25 A, CC 1.25 A, others 0.25 A (GCT sheet 1) ≫ USB 2.0 load. Board load ≈ 0.7 A (ASSUMED) exceeds the 500 mA USB 2.0 default with Rd-only CC (D2-3) | OK (connector) / CHECK (budget, D2-3) |

## 6. Severity reconciliation (same issue, different Phase 1 grades)

| Issue | Phase 1 IDs (grade) | Phase 2 grade | Reason |
|---|---|---|---|
| D− 1.5k pull-up on J2 (low-speed attach) | IC1-1 (ERROR), USB-5 (CHECK) | **ERROR** | Intent is not open: the gateware sets `usb_speed <= '1'` (full-speed) and the RX/TX modules are 12 Mbit/s (IC1-1 evidence). A low-speed attach with FS signalling cannot enumerate. Fix: fit R33, DNP R36 |
| J3 ↔ RP2040 GPIO0/4 contention | U7_RP2040-1 (ERROR), J3-2 (CHECK), U1_config-8 (CHECK) | **ERROR** | The firmware disassembly proves GPIO0/GPIO4 are push-pull UART TX in the only supplied binary. The "does the firmware tri-state?" question is answered. SYS-BUS-1 |
| PG_Core ↔ ~{RST_FPGA} coupling via R76 | LDO-2/-3 (ERROR), U14U3-1 (ERROR), U1_config-1 (WARNING), U1_power-5 (WARNING), LB-2 (WARNING) | **ERROR** | The reset button drives the MIC5219 EN into the 0.4–2.0 V undefined region (U1_config-1 calculation, PG ≈ 0.78 V) and start-up is not guaranteed. This is the "won't work reliably" class |
| CLK0 stub to J4.27 via R50 | J4-2 (WARNING), CR1-4 (CHECK), U1_config-10 (NOTE) | **CHECK** | Measured: 9.6 mm behind 100 Ω (§2.12), so the SI effect is negligible. The only real risk is intent: an external clock into J4.27 fights CR1 through 200 Ω. Designer to state whether J4.27 is an output; if it is an input, route it to a separate clock ball like J4.28 → CLK3 |
| RP2040 USB series R 33 Ω vs 27 Ω | U7_RP2040-4 (WARNING), USB-6 (NOTE) | **WARNING** | RP2040.pdf p13 Table 1 / hw_design p12 says "required", and Olimex used 27 Ω. Out of spec → WARNING per the brief |
| J2 VBUS on +5V (back-feed) | IC1-3, USB-3, D2-2 (all WARNING) | WARNING | consistent |
| TUSB control inputs floating | IC1-2, U1_io-1 (WARNING) | WARNING | consistent; aggravated by the JTAG-only config (§2.6) |
| ISO_IO open-drain via TXB | U6-2 (ERROR), J1-2 (WARNING) | **ERROR** | TXB0108.pdf p15 §7.1 / p17 §7.3.5 explicitly exclude open-drain bidirectional use. The card I/O cannot work |
| VCCA > VCCB at class C | U6-1 (ERROR), U1_io-4 (CHECK), CHECKPOINT | **ERROR** | The schematic note states class C support ("Supports 3 classes: A,B,C", per U6-1). Dropping class C is a designer question (§8 Q6) |

## 7. Findings

**SYS-BUS-1 — ERROR — U7.2 (GPIO0) / U7.6 (GPIO4) / U7.3 (GPIO1) ↔ J3.10 / J3.6 / J3.9 ↔ U1.U5 / R7 / V5 — IBEX_~{TMS}, IBEX_~{RESET}, IBEX_~{TCK}**
- Problem: Three masters share the Ibex debug bus: the stock DirtyJTAG firmware, an external probe on J3, and the FPGA. The firmware drives GPIO0 and GPIO4 as push-pull UART TX outputs that idle high. Consequences:
  - A probe on J3 cannot drive TMS or pull nRESET low against a 4 mA driver.
  - Every byte sent on /dev/ttyACM0 (UART0) also toggles IBEX_~{TMS}, because GPIO0 and GPIO12 are both muxed to UART0 TX.
  - Every byte sent on /dev/ttyACM1 (UART1 TX = GPIO4) toggles IBEX_~{RESET}.
  - The probe's TCK enters the RP2040 UART0 RX in parallel with GPIO13. The combination behaviour is UNVERIFIED.
  - Even without J3, any use of ttyACM0 or ttyACM1 disturbs the soft core's TAP and reset.
- Evidence (design): q.py: U7.2 = IBEX_~{TMS} = J3.10, R30.2, U1.U5. U7.6 = IBEX_~{RESET} = J3.6, R25.2, U1.R7. U7.3 = IBEX_~{TCK} = J3.9, U1.V5. Track IBEX_~{TCK} 62.9 mm, 2 vias (a T to J3 and U7).
- Evidence (spec): RP2040.pdf p14 Table 2: GPIO0 F2 = UART0 TX, GPIO12 F2 = UART0 TX, GPIO4 F2 = UART1 TX. Firmware: U7_RP2040 §2.2, disassembly `stdio_uart_init_full(uart0,115200,0,1)` and `cdc_uart_init(uart1, rx=5, tx=4)`.
- Fix: Move the Ibex JTAG to FPGA balls that no RP2040 GPIO touches (e.g. spare SA/EB balls), or insert DNP-by-default 0 Ω links (or ≥1 kΩ series resistors) between U7.2–U7.6 and the IBEX nets. Alternatively rebuild the firmware without stdio-UART and UART1, which is weaker because it relies on software.

**SYS-BUS-2 — WARNING — U7.31 (GPIO20 JTAG_RST, NC), U7.26 RUN ↔ ~{RST_FPGA} (U1.T15), U1 bank WA — programming/recovery path**
- Problem: Several facts combine into a fragile programming path. Per bus, the Phase 1 reports noted each one individually:
  - (a) The RP2040 is the **only** configuration master. There is no flash (U5 DNP), no SPI master, and config JTAG is not on J3/J4 (§2.4).
  - (b) The host cannot reset the FPGA: the firmware's SRST pin GPIO20 is unconnected.
  - (c) The only FPGA reset, ~{RST_FPGA}, also resets the RP2040 through R10 100 Ω, so the programmer re-enumerates. It also drags PG_Core (the +2V5/+1V8 enables) through R76 (ERROR, §6).
  - (d) DS1001 p160: "The JTAG interface is always available after global reset. It will no longer be available once the configuration bank is switched to user I/O after configuration". A bitstream that uses bank WA as user I/O locks out JTAG until a reset. Per (c), a reset also kills the programmer and possibly the rails.
  
  Net effect: recovery from a bad bitstream is "unplug USB" (SRAM-only FPGA). That works, but openFPGALoader reset/reload flows (SIG_SRST) do not.
- Evidence (design): q.py: JTAG_RST = U7.31 only. R10.1 = U7.26, R10.2 = ~{RST_FPGA} (U1.T15, R1, R45, R76, C4, J4.25). U5 = NA DNP. FPGA_SPI_* nets = U1 + U5 only.
- Evidence (spec): DS1001 p160 §3.4 text above Fig 3.10. DS1001 p141 Table 3.2 (JTAG balls cat. 4, WA bank). Olimex wiring GPIO20 → R20 100 Ω → FPGA reset, with R52 RUN link NA (U7_RP2040-2).
- Fix: Wire GPIO20 to ~{RST_FPGA} through 100 Ω (as Olimex) and remove R10 (RUN gets its own pull-up and an optional button). Combine this with the R76 → diode fix from U1_config-1. Add a CCF/gateware rule "never use WA-bank balls R3/T2/T3/U2 as user I/O" to the lab guide.

**SYS-BUS-3 — CHECK — U1.R9 / U1.T9 ↔ U7.15 (GPIO12) / U7.16 (GPIO13) — DBG-UART_TX / DBG-UART_RX**
- Problem: The hardware matches the firmware and Olimex (R9 is the RP2040 TX, so the FPGA must receive on R9 and transmit on T9). But `software/LAB_GUIDE.md` line 73 states the opposite: "T9 (FPGA RX), R9 (FPGA TX)". A gateware/CCF written from the lab guide drives R9 against GPIO12, so two push-pull outputs share one net with no series resistor. Nothing communicates, and both 2.5 V drivers fight whenever the levels differ. RIGSoC's constraint file is not in the repo (submodule empty), so it could not be checked.
- Evidence (design): q.py: DBG-UART_TX = U7.15 + U1.R9; DBG-UART_RX = U7.16 + U1.T9. Track lengths 47.1 / 44.7 mm, no resistors.
- Evidence (spec): RP2040.pdf p14 Table 2 (GPIO12 F2 = UART0 TX, GPIO13 F2 = UART0 RX). Firmware disasm `cdc_uart_init(uart0, rx=13, tx=12)` (U7_RP2040 §2.2).
- Fix: Correct LAB_GUIDE.md to "R9 = FPGA RX, T9 = FPGA TX" and check the RIGSoC .ccf. Optionally add 100–330 Ω series resistors on both UART nets to limit current if the polarity is ever wrong. Alternatively rename the nets from the FPGA's point of view (e.g. FPGA_RX/FPGA_TX).

**SYS-BUS-4 — CHECK — U12 (R67/R68 "ToDo") → +2V5: setpoint window imposed by several parts at once**
- Problem: No single Phase 1 review constrains +2V5 from both sides:
  - GateMate needs VDDIO ≤ 2.7 V (Table 4.5; abs-max 2.75 V, U1_io).
  - RP2040 default pad thresholds are "valid when the digital IO is powered at a nominal voltage between 2.5 V and 3.3 V". Table 655 note a asks to adjust VOLTAGE_SELECT below 2.5 V. But the Caution box forbids the 1.8 V setting above a nominal 1.8 V ("may result in damage to the chip"), so the 2.5 V rail must keep the default setting and must not be designed below a 2.5 V nominal.
  - The divider proposed in LDO-1 (2.509 V nominal) gives 2.433–2.584 V over MIC5219 ±2 % Vref plus resistor tolerance. That is compliant as a "nominal 2.5 V", but the low corner erodes the only 0.1 V RP2040 → FPGA high margin (§3) and the FPGA → RP2040 VIH 1.7 V margin (SYS-BUS-5).
  - Whether the stock binary touches VOLTAGE_SELECT is UNVERIFIED (not checked in the .uf2).
- Evidence (design): +2V5 feeds U1 VDDIO banks + VDD_CLK, U7 IOVDD (pins 1, 10, 22, 33, 42, 49), U2, U6 VCCA, IC1 VCC(I/O) (via R55), CR1, J3.1 and J4.1 (rails.md). R67/R68 = ToDo.
- Evidence (spec): RP2040.pdf p150 §2.9.1 Caution box. RP2040.pdf p598 Table 655 note a. DS1001 p161 Table 4.5 (VDDIO max 2.7 V). MIC5219.pdf p5 (±2 % over temperature, via MIC5219_LDOs).
- Calc: A nominal of 2.55–2.60 V with ±3 % total gives 2.47–2.68 V. That stays ≤ 2.7 V and centres the RP2040 thresholds. TUSB VCC(I/O) ≤ Vreg(3.3) and TXB VCCA ≤ VCCB (classes A/B) still hold.
- Fix: Choose R67/R68 for a nominal 2.5–2.6 V using 1 % resistors (e.g. LDO-1 values or slightly higher). Never set the RP2040 VOLTAGE_SELECT to 1.8 V on this rail. Add a schematic note stating the 2.5–2.7 V window.

**SYS-BUS-5 — CHECK — all FPGA → RP2040 signals (U1.U2 JTAG_TDO → U7.28; U1.T9 → U7.16; U1.T7 → U7.7; U1.N15 GPIN1 → U7.34; U1.R6 → U7.4; bidirectional GPIO6–11/14/15/26–29)**
- Problem: The RP2040 needs VIH ≥ 1.7 V at IOVDD 2.5 V, i.e. 0.68·VDDIO. DS1001 gives no VOH for GateMate GPIO drivers. The only FPGA → RP2040 high-level guarantee is therefore missing. The loads are CMOS inputs (IIN ≤ 1 µA), so rail-to-rail swing is expected and the risk is low. But the margin is not documented, and it shrinks further if +2V5 sits low (SYS-BUS-4).
- Evidence (design): q.py ref U7 (pins listed above, all direct, no resistors).
- Evidence (spec): RP2040.pdf p591 Table 646 (VIH 1.7 V @ IOVDD 2.5 V). DS1001 p161 Table 4.5 (input thresholds only; no VOH/VOL rows).
- Fix: Get the VOH(IOH) figure from Cologne Chip or measure it on V1 hardware. Keep the FPGA drive strength at ≥ 4 mA on these outputs.

**SYS-BUS-6 — CHECK — U1 CFG_MD[3:0] default 0000 + U5 DNP + JTAG-only configuration (bus ownership)**
- Problem: This is the system-level statement of U1_config-3/-4 and MEM-7. As shipped, the configuration bus selected by the straps (SPI active) has no slave, so CFG_FAILED lights at every power-up. DS1001 p148 §3.4.4 recommends 0xC for JTAG. The 7 forbidden DIP codes are reachable.
- Evidence (design): R72–R75 10k pull-downs; CFG_SET1 to +2V5; U5 DNP.
- Evidence (spec): DS1001 p140 Table 3.1; p148 §3.4.4.
- Fix: Default straps = 0xC for the DNP build (e.g. fit pull-ups on MD3/MD2 instead of pull-downs), and silkscreen the DIP table.

**SYS-BUS-7 — NOTE — J4 (EB/WA/SB/SER balls), J3 (SA balls) — back-powering when the board is off**
- Problem: J4 and J3 connect bare FPGA balls (and the RP2040 on J3) to the outside world. With the board unpowered, any externally powered signal > 0.4 V violates VIN ≤ VDDIO + 0.4 V. It can also back-feed +2V5 through input structures (not documented: UNVERIFIED). There is no series resistance except on J4.27/J4.28 (100 Ω).
- Evidence (design): q.py ref J4, J3. Only R50/R59 are in series.
- Evidence (spec): DS1001 p161 Table 4.5 (VIN max VDDIO+0.4 V). RP2040.pdf p591 Table 646 (VIH max IOVDD+0.3 V).
- Fix: Document "power the board first / 2.5 V only" for J3/J4. Optionally add 100 Ω–1 kΩ series resistors on general-purpose J4 lines.

**SYS-BUS-8 — NOTE — JTAG_TCK (U7.29 → U1.R3), CLK1/CLK2 (U7.35/36 → U1.P12/P14) — source termination**
- Problem: The bus is point-to-point with no series resistor. TCK at 33.4 mm is fine. CLK1/CLK2 are 53.1 and 72.4 mm with 4 vias each. If the RP2040 GPOUT clocks are ever used, ringing on the FPGA clock inputs becomes possible.
- Evidence (design): track lengths from MillerV2.kicad_pcb (§2.1, §2.12).
- Evidence (spec): none (best practice only). Hence NOTE.
- Fix: Optional 22–33 Ω 0402 at U7.29, U7.35, U7.36.

**Verified OK (no finding):** JTAG config pin mapping, directions and pull scheme (DS1001 p160 Fig 3.10); RP2040 firmware ↔ FPGA ball map for JTAG/UART/LED (= Olimex); TUSB1106 directions vs datasheet/CCF; J2/J5 D+/D− not swapped; CC 5.1k on all four CC pins to GND; PSRAM ×8 lockstep wiring; QSPI boot flash wiring; TUSB Disable mode during the +3V3-before-+2V5 window; RP2040 supply order freedom; GPIO22/23/24 clock functions match FPGA GPIN1/CLK1/CLK2 directions; J3 CCW symbol/footprint = ARM 10-pin positions.

## 8. Open questions for the designer

1. Is J3 intended for use while the RP2040 runs the stock firmware? If so, which fix for SYS-BUS-1 (move balls / 0 Ω links / custom firmware)?
2. Confirm the UART direction used by RIGSoC (SYS-BUS-3), and correct LAB_GUIDE.md.
3. Should the host be able to reset the FPGA (GPIO20 SRST), and should the RP2040 RUN pin be decoupled from ~{RST_FPGA} (SYS-BUS-2)?
4. +2V5 nominal: 2.5 V or about 2.6 V (SYS-BUS-4)?
5. J4.27: CLK0 output to a daughterboard, or an external clock input (§6)?
6. Required ISO 7816 classes (C = 1.8 V?) and the J1 mating pinout (U6-1, J1-1/-3).
7. Intended CFG_MD default for the U5-DNP build (SYS-BUS-6).
