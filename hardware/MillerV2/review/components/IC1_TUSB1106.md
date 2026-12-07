# IC1 — TI TUSB1106PWR USB full-speed transceiver (+ R33, R36, R37, R38, R55, R56, C51, C45, path to J2)

## 1. Header

| Item | Value |
|---|---|
| Part | IC1 TUSB1106PWR, lib symbol `:TUSB1106PWR_1` (user-imported; all pins "passive", so ERC checked nothing) |
| Exact variant assumed | TUSB1106, **PW** package (TSSOP-16, 0.65 mm pitch), reel of 2000. Orderable part `TUSB1106PWR` is listed in TUSB1106.pdf p1 ordering table (line "TSSOP – PW Reel of 2000 TUSB1106PWR TU1106") and in the package option addendum and tape-and-reel info (p22–23) |
| Footprint | `New_Libary:SOP65P640X120-16N` (`Library/Library.pretty/SOP65P640X120-16N.kicad_mod`) |
| Datasheet | `datasheets/TUSB1106.pdf` = TI **SCAS818E** (May 2006, rev. Sep 2010), TUSB1105/TUSB1106 |
| Pages read | p1 (features, ordering), p2 (PW pinout, top view), p3–4 (Table 1 Terminal Functions), p5–6 (Tables 2–7, function and power-supply modes), p7 (Table 8 input options, ESD, Abs Max, Rec. Op. Cond.), p8 (supply-pin characteristics), p9 (digital-pin characteristics), p10 (analog I/O characteristics), p13 (Fig. 7 D± load), p14 (Fig. 8 Peripheral-side full-speed regulator bypass mode, plus text), p25 (PW0016A package outline), p26 (PW0016A land pattern example) |
| Other sources | `datasheets/GateMate_DS1001.pdf` (DS1001, Nov 2026): p161 Table 4.5 (GPIO single-ended characteristics), p185–187 Table 5.3 (CCGM1A1 pin list with reset category; category 1 = "Pin disabled, high-z"). `datasheets/USB4216-03-A_GCT.pdf` p1 (pin table: A6 = Dp1, A7 = Dn1, B6 = Dp2, B7 = Dn2). `software/usb_phy_test/usb_phy_test_top.vhd` (gateware intent) and `usb_phy_test.ccf` (pin constraints) |
| Netlist | `python3 scripts/q.py ref IC1 R33 R36 R37 R38 R55 R56 C51 J2 U13 U12 D2`, `q.py net`, `q.py ref U1` (VDD_WB pins) |

Design topology (from the netlist):
- IC1.15 VREG(3.3) and IC1.16 VCC(5.0) are both on `+3V3` (U13 MIC5219, R70/R71 = ToDo). This is the datasheet's **regulator-bypass** mode.
- IC1.9 VCC(I/O) is on `Net-(IC1-V_C_C_(_I_/O_))`. It gets `+2V5` through R55 (0 Ω, fitted), or alternatively `+1V8` through R56 (0 Ω, DNP). It is decoupled by C51 (100 nF).
- The FPGA WB bank supply pins (U1 VDD_WB = H5, J2, K5, M2, M5) are all on **`+2V5`** (q.py ref U1). The bank voltage therefore matches VCC(I/O).
- D+ path: IC1.12 → R38 (33 Ω) → J2.A6/B6 (Dp). D− path: IC1.11 → R37 (33 Ω) → J2.A7/B7 (Dn).
- Pull-ups from IC1.1 VPU(3.3): **R36 1.5k (fitted) goes to D− (J2 side)**. **R33 1.5k (DNP) goes to D+ (J2 side)**.
- J2 VBUS (A4/A9/B4/B9) connects directly to the board `+5V` rail. J5 VBUS also feeds `+5V`, through D2 SS12 (anode on J5, cathode on +5V).

## 2. Pin table

PW pin numbers and names were checked against TUSB1106.pdf p2 (PW package, top view) and p3–4 Table 1 (TUSB1106 "PW" column). Symbol pin numbers equal footprint pad numbers for all 16 pins (pins/IC1.md "PCB pad" = y, and the pad net matches the schematic net for every pin).

| Pin | Datasheet name (p2/p4) | Symbol name | Net | Status | Reason + citation |
|---|---|---|---|---|---|
| 1 | Vpu(3.3) | VPU(3.3) | `/VPU(3.3)` → R36 (1.5k, to D−), R33 (1.5k DNP, to D+) | **ERROR** | Number and name OK (p4 Table 1: Vpu(3.3) PW = 1). The fitted pull-up goes to **D−**, which makes the device low-speed, but the gateware runs full speed. See IC1-1 |
| 2 | SOFTCON | SO_FTCO_N (garbled) | `TranFTCO_N` → U1.K1 (IO_WB_A5) | WARNING | The number is OK (p4 Table 1: SOFTCON PW = 2, input). The garbled name, and the "_N" that suggests active-low, are wrong: SOFTCON is **active HIGH** (p4: "A HIGH level applies 3.3 V to pin Vpu(3.3)"). The pin floats while the FPGA is unconfigured. See IC1-2 and IC1-6 |
| 3 | OE (active low) | ~{OE} | `Tran~{OE}` → U1.K4 (IO_WB_B4) | WARNING | Number and name OK (p3 Table 1: OE PW = 3, active LOW). It floats while the FPGA is unconfigured, and a floating-low OE lets the driver drive D±. See IC1-2 |
| 4 | RCV | RCV | `TranRCV` → U1.K3 (IO_WB_A4) | OK | p3 Table 1: RCV PW = 4, output, push-pull at VCC(I/O). Levels are OK (see section 3, I/O levels) |
| 5 | VP | VP | `TranVP` → U1.J3 (IO_WB_A6) | OK | p3 Table 1: VP PW = 5, output |
| 6 | VM | VM | `TranVM` → U1.J4 (IO_WB_B6) | OK | p3 Table 1: VM PW = 6, output |
| 7 | SUSPND | SUSPND | `TranSUSPDN` → U1.H1 (IO_WB_A7) | WARNING | p3 Table 1: SUSPND PW = 7, input, active HIGH. It floats during configuration (IC1-2). The net name typo "SUSPDN" is cosmetic |
| 8 | GND | GND | `GND` | OK | p4 Table 1: GND PW = 8. Note (2) on p4: the TUSB1106 die pad is open. The PW package has no exposed pad (p25), and the footprint has none |
| 9 | VCC(I/O) | V_C_C_(_I_/O_) (garbled) | `Net-(IC1-V_C_C_(_I_/O_))` = +2V5 via R55 (0 Ω); +1V8 via R56 (DNP); C51 100 nF | OK / CHECK | p4 Table 1: VCC(I/O) PW = 9, range 1.65–3.6 V, "must never exceed the Vreg(3.3) voltage". The +2V5 option matches FPGA bank WB (VDD_WB on +2V5). The actual +2V5 value depends on U12 R67/R68 = ToDo (IC1-4). C51 100 nF matches the p14 Fig. 8 0.1 µF on VCC(I/O). The R55/R56 option is a rail-to-rail short if both are fitted (IC1-8) |
| 10 | SPEED | SPEED | `TranSpeed` → U1.L3 (IO_WB_A2) | OK / WARNING | p4 Table 1: SPEED PW = 10. HIGH = full speed, LOW = low speed. Gateware drives '1' (`usb_phy_test_top.vhd:39`), which contradicts the D− pull-up (IC1-1). It floats during configuration (IC1-2, harmless on its own) |
| 11 | D− | D- | `Net-(IC1-D-)` → R37 33 Ω → J2.A7/B7 (Dn1/Dn2) | OK (path) | p4 Table 1: D− PW = 11. J2 mapping per USB4216-03-A_GCT.pdf p1: A7 = Dn1, B7 = Dn2. The D+/D− mapping is not swapped. The pull-up issue is under pin 1 |
| 12 | D+ | D+ | `Net-(IC1-D+)` → R38 33 Ω → J2.A6/B6 (Dp1/Dp2) | OK (path) | p4 Table 1: D+ PW = 12, "For full-speed mode, connect to pin Vpu(3.3) via a 1.5-kΩ resistor". J2 A6 = Dp1, B6 = Dp2 (USB4216 p1) |
| 13 | VPO | VPO | `TranVPO` → U1.L4 (IO_WB_B2) | OK / WARNING | p4 Table 1: VPO PW = 13, Schmitt input. Floats during configuration (IC1-2) |
| 14 | VMO | VMO | `TranVMO` → U1.L1 (IO_WB_A3) | OK / WARNING | p4 Table 1: VMO PW = 14, Schmitt input. Floats during configuration (IC1-2) |
| 15 | Vreg(3.3) | VREG(3.3) | `+3V3` (tied to pin 16) | CHECK | p4 Table 1: Vreg(3.3) PW = 15, "used as a supply-voltage input for 3.3 V ± 10 % operation"; ≥ 0.1 µF is required in bypass mode. p7 ROC: VCCreg(3.3) 3.0–3.6 V. The +3V3 value is undefined because U13 R70/R71 = ToDo (IC1-4). Decoupling: C45 100 nF on +3V3 at about 4.1 mm from IC1 (PCB origin coordinates, informational only), plus C80/C82 4.7 µF on the net. Meets the ≥ 0.1 µF requirement |
| 16 | VCC(5.0) | VCC_(5.0) | `+3V3` (tied to pin 15) | OK | p4 Table 1: VCC(5.0) PW = 16, "regulator bypass option. Connect to Vreg(3.3)". p7 Table 8 regulator bypass: VCC(5.0) is "connected to Vreg(3.3) with maximum voltage drop of 0.3 V" (2.7–3.6 V). The pins are tied directly on the same net, which is valid. A 3.3 V supply on the "5.0" pin is explicitly allowed |

Footprint vs PW0016A (TUSB1106.pdf p25 outline, p26 land pattern):

| Parameter | PW0016A | Footprint | Status |
|---|---|---|---|
| Pad count / exposed pad | 16, no EP | 16, no EP | OK |
| Pitch | 0.65 (14× 0.65) | 0.65 (y = −2.275 … +2.275) | OK |
| Pad size | 16× (0.45 × 1.5) | 0.45 × 1.475 | OK |
| Row centre-to-centre | (5.8) | 5.876 (±2.938) | OK; outer extent 7.351 vs 7.3, inner gap 4.40 vs 4.3 |
| Numbering | 1–8 down the left, 9–16 up the right (p2 top view) | pad 1 at (−2.938, −2.275) … pad 8 at (−2.938, +2.275); pad 9 at (+2.938, +2.275) … pad 16 at (+2.938, −2.275) | OK (counter-clockwise) |

## 3. Findings

### IC1-1 — ERROR — R36 / R33 / IC1.1 — pull-up on D− (low-speed attach), but the design is full-speed
- **Problem:** The only fitted 1.5 kΩ pull-up connects VPU(3.3) to **D−**. The D+ pull-up R33 is DNP. A host sees a low-speed device attach. The gateware sets SPEED = HIGH and clocks 12 Mbit/s, so the host will try low-speed (1.5 Mbit/s) signalling and enumeration fails. The design intent is a "USB FS PHY" (DESIGN_INTENT.md, after Sonata usbdev, which is full-speed).
- **Evidence (design):** R36[1.5k].1 = `/VPU(3.3)` (IC1.1); R36.2 = `Net-(J2-D--PadA7)` (J2.A7/B7, R37.1). R33[1.5k **DNP**].2 = `Net-(J2-D+-PadA6)` (J2.A6/B6, R38.1). J2 A6 = Dp1 and A7 = Dn1 per USB4216-03-A_GCT.pdf p1. `software/usb_phy_test/usb_phy_test_top.vhd:39`: `usb_speed <= '1'; -- Full-Speed`. RX and TX modules are commented "Full-Speed, 12 Mbit/s".
- **Evidence (spec):** TUSB1106.pdf p4 Table 1: D+ "For full-speed mode, connect to pin Vpu(3.3) via a 1.5-kΩ resistor"; D− "For low-speed mode, connect to pin Vpu(3.3) via a 1.5-kΩ resistor". p3 functional block diagram note A. p14 Fig. 8 text: "While operating at full speed, the 1.5-kΩ resistor must be connected between the D+ line and VPU(3.3)".
- **Fix:** Fit R33 (1.5k, D+) and set R36 to DNP. Keeping both footprints as a speed option is fine, but never fit both.

### IC1-2 — WARNING — IC1.2/3/7/10/13/14 — all PHY control and data inputs float while the FPGA bank is unconfigured or unused
- **Problem:** SOFTCON, ~OE, SUSPND, SPEED, VPO and VMO are driven only by FPGA WB GPIOs. These pins are high-Z during reset and configuration, and whenever a loaded bitstream leaves them unused (e.g. the blinky designs). The TUSB inputs are plain CMOS with no internal pull, and the datasheet specifies only ±1 µA leakage. Consequences:
  - A floating SOFTCON can apply VPU, so the host sees a connect before the gateware exists.
  - A floating-low ~OE enables the D± drivers, which then put undefined VPO/VMO states (including SE0) on the bus.
  - Floating inputs can also raise supply current.
- **Evidence (design):** The nets `TranFTCO_N`, `Tran~{OE}`, `TranSUSPDN`, `TranSpeed`, `TranVPO`, `TranVMO` each have exactly two pins (IC1 + U1). There is no resistor on any of them (pins/IC1.md, q.py ref IC1).
- **Evidence (spec):** GateMate_DS1001.pdf p185–187 Table 5.3: H1, J3, J4, K1, K3, K4, L1, L3, L4 are reset category **1 = "Pin disabled, high-z"**. TUSB1106.pdf p3–4 Table 1: OE "active LOW. Enables the transceiver to transmit"; SOFTCON "A HIGH level applies 3.3 V to pin Vpu(3.3)". p5 Table 2: SUSPND = L with OE = L gives "Normal driving". p9: ILI ±1 µA, so there is no keeper.
- **Fix:** Add a pull-up on ~OE to VCC(I/O) (10k–100k), so the transmitter is off by default. Add a pull-down on SOFTCON to GND, so there is no attach by default. Optionally add a pull-up on SUSPND to VCC(I/O), for low power until the gateware is running. GateMate internal 50 kΩ pulls (p161 Table 4.5) exist only after configuration, so they cannot replace external resistors.

### IC1-3 — WARNING — J2.A4/A9/B4/B9 — J2 VBUS is hard-wired to the board +5V rail, which J5 also feeds, so it back-feeds the J2 host VBUS
- **Problem:** When the board runs from J5 (RP2040 port) and a cable to a host (powered or not) is plugged into J2, the board drives about 4.6 V (+5V minus the D2 drop) onto the upstream VBUS. A USB device must not source VBUS. With both ports plugged in, the two host supplies are also paralleled through D2 in one direction. D2 protects J5's host but not J2's host.
- **Evidence (design):** Net `+5V` contains J2.A4/A9/B4/B9 together with D2.1 (cathode); D2.2 (anode) = J5 VBUS. There is no diode, switch or sense resistor on J2 VBUS. The schematic note in DirtyJtag.kicad_sch says "Diode to prevent problems with the other USB-C jack" (text read from the .kicad_sch), so the diode exists only on J5.
- **Evidence (spec):** TUSB1106.pdf p14, Peripheral-side regulator bypass text: "The VBUS pin of the USB connector, if left unused at the peripheral side, should be terminated with a 0.1-µF capacitor" (Fig. 8). The reference design does not connect VBUS to a local supply. The rule that a device must not drive VBUS comes from the USB 2.0 spec, which is **UNVERIFIED – USB 2.0 spec not in datasheets/**.
- **Fix:** Add a Schottky (like D2) or an ideal-diode/load switch between J2 VBUS and +5V. Alternatively, do not power from J2 at all: terminate J2 VBUS with 0.1 µF (per Fig. 8) and route it through a divider to an FPGA pin for VBUS sense (see IC1-5).

### IC1-4 — CHECK — IC1.15/16 (+3V3) and IC1.9 (+2V5) — supply voltages undefined (feedback resistors "ToDo")
- **Problem:** IC1's core supply and I/O supply are set by U13 R70/R71 and U12 R67/R68. All four values are "ToDo", so compliance cannot be verified.
- **Evidence (design):** R70[ToDo] (+3V3 to U13-ADJ), R71[ToDo] (U13-ADJ to GND), R67[ToDo], R68[ToDo] (q.py ref).
- **Evidence (spec):** TUSB1106.pdf p7 ROC: VCCreg(3.3) **3.0–3.6 V** in bypass mode, VCC(I/O) 1.65–3.6 V. p7 Table 8: bypass VCC(5.0) 2.7–3.6 V. p4: VCC(I/O) must never exceed Vreg(3.3). p10 VTERM 3.0–3.6 V for the upstream-port pull-up (via Vpu). GateMate_DS1001.pdf p161 Table 4.5: VDDIO max 2.7 V.
- **Fix:** Choose R70/R71 for 3.3 V (worst case including resistor and Vref tolerance within 3.0–3.6 V) and R67/R68 for 2.5 V. Cross-check in the U12/U13 reviews.

### IC1-5 — CHECK — VBUS detection for J2 absent
- **Problem:** Nothing tells the FPGA whether a host is present on J2. IC1 runs from the board +3V3 in bypass mode, so the TUSB "VBUS disconnection indication through VP and VM" (sharing mode) never triggers on a J2 unplug. The gateware therefore cannot gate SOFTCON on VBUS. Combined with IC1-3, the pull-up can also be applied to an unpowered host's D+/D−. Whether that is acceptable depends on intent (lab use) and the USB 2.0 "no pull-up without VBUS" rule (**UNVERIFIED – spec not in datasheets/**).
- **Evidence (design):** J2 VBUS is on `+5V` only. There is no divider or net to any U1 pin (q.py net '^\+5V$': no U1 pin).
- **Evidence (spec):** TUSB1106.pdf p1 Features ("VBUS Disconnection Indication Through VP and VM"); p6 sharing mode (VP = VM = H only when VCC(5.0)/Vreg(3.3) are not connected); p6 Table 7.
- **Fix:** Optional. Add a VBUS divider (e.g. 100k/100k from a separated J2 VBUS to a 2.5 V WB-bank pin) and gate SOFTCON in gateware.

### IC1-6 — NOTE — IC1 symbol pin names garbled / misleading
- **Problem:** Pin 2 is named "SO_FTCO_N" (net `TranFTCO_N`); the datasheet name is SOFTCON (active HIGH). The "_N" suffix suggests active-low and invites a gateware polarity error. Pin 9 is "V_C_C_(_I_/O_)". All pins are "passive", so ERC cannot detect unpowered supplies or output conflicts. Numbers are correct (section 2).
- **Evidence (design):** pins/IC1.md. **Evidence (spec):** TUSB1106.pdf p4 Table 1.
- **Fix:** Rename the pins to SOFTCON and VCC(I/O), and the net to `TranSOFTCON`. Set pin types: power_in for 9/15/16/8, input for 2/3/7/10/13/14, output for 4/5/6, bidirectional for 11/12, power_out (or passive) for 1.

### IC1-7 — NOTE — R37/R38 33 Ω without tolerance specification
- **Problem:** The datasheet driver-impedance spec (ZDRV 34–44 Ω, which the USB spec needs at 28–44 Ω) assumes the external resistors are 33 Ω ±1 %. The BOM gives only "33" with no tolerance field.
- **Evidence (design):** R37[33], R38[33], Resistor_SMD:R_0402_1005Metric; parts.md has no tolerance or MPN.
- **Evidence (spec):** TUSB1106.pdf p10, Analog I/O characteristics, note (2): "Includes external resistors of 33 Ω ±1% on both D+ and D–". p14 Fig. 8 shows 33 Ω on each line.
- **Fix:** Specify 33 Ω 1 % in the value or MPN field.

### IC1-8 — NOTE — R55/R56 VCC(I/O) select: fitting both shorts +2V5 to +1V8
- **Problem:** R55 (to +2V5, fitted) and R56 (to +1V8, DNP) share the VCC(I/O) node. The current state (R55 only) is correct because the WB bank is on +2V5. The 1.8 V option is valid only if the WB bank is also moved to 1.8 V. Otherwise TUSB outputs (VOH ≈ 1.8 V) feed a 2.5 V bank: VIH max with Schmitt is 0.67 × 2.5 = 1.675 V, so it is marginal, and FPGA outputs of 2.5 V into a 1.8 V VCC(I/O) part exceed the VI abs-max of VCC(I/O) + 0.5 = 2.3 V.
- **Evidence (design):** R55[0].2 = +2V5; R56[0 DNP].1 = +1V8; U1 VDD_WB (H5/J2/K5/M2/M5) = +2V5.
- **Evidence (spec):** TUSB1106.pdf p7 Abs Max VI ≤ VCC(I/O) + 0.5 V; p9 VOH at 1.8 V; GateMate_DS1001.pdf p161 Table 4.5.
- **Fix:** Add a schematic note "fit exactly one of R55/R56; must equal the WB bank voltage". Alternatively, drop R56 entirely.

### IC1-9 — NOTE — VCC(I/O) ≤ Vreg(3.3) sequencing: acceptable
- **Problem:** None expected, recorded for completeness. +2V5 (U12) is enabled by PG_Core (U14 PG). +3V3 (U13) is enabled by R69 100k from +5V. In normal power-up +3V3 therefore precedes +2V5. During power-down both LDOs share the +5V input, so +3V3 stays at or above +2V5 until both collapse. If VCC(I/O) is ever present while Vreg is absent, that is the datasheet's defined **sharing mode** (D± high-Z), which is not a damage case.
- **Evidence (design):** U12.3 = PG_Core (R85 0 Ω from U14.6 PG); U13.3 = Net-(U13-EN) (R69 100k from +5V, C79 DNP).
- **Evidence (spec):** TUSB1106.pdf p4 (VCC(I/O) "must never exceed the Vreg(3.3) voltage"); p6 sharing mode and Table 7.
- **Fix:** None required.

### I/O levels (all OK at VCC(I/O) = VDDIO_WB = 2.5 V)
- TUSB → FPGA (RCV, VP, VM): VOH ≥ 1.9 V at 2 mA, VOL ≤ 0.4 V at 2 mA (TUSB1106.pdf p9, 2.5 V ± 0.2 V row). GateMate VIH ≤ 0.51 × VDDIO = 1.275 V (no Schmitt) or 0.67 × VDDIO = 1.675 V (Schmitt). VIL ≥ 0.45 × VDDIO = 1.125 V or 0.31 × VDDIO = 0.775 V (DS1001 p161 Table 4.5). Margins are OK in both modes.
- FPGA → TUSB (SOFTCON, OE, SUSPND, SPEED, VPO, VMO): TUSB VIH = 0.6 × 2.5 = 1.5 V, VIL = 0.3 × 2.5 = 0.75 V (p9). GateMate VOH/VOL are not specified in DS1001 Table 4.5. Both sides are on the same +2V5 rail, so the outputs swing rail-to-rail under the µA input load. VI abs-max VCC(I/O) + 0.5 V (p7) cannot be exceeded because the rail is shared.
- D+/D−: VI/O 0–3.6 V (p7 ROC). Host signalling is ≤ 3.6 V. Built-in ESD is ±15 kV HBM and ±8 kV IEC-61000-4-2 contact on D±/VCC(5.0)/GND (p7 ESD table). There is no external ESD array on J2; this is acceptable for the lab environment (ASSUMED in DESIGN_INTENT).

## 4. Open questions for the designer
1. Is the J2 port meant to be full-speed (as the gateware and DESIGN_INTENT say) or low-speed? If full-speed, swap R33/R36 fitting (IC1-1).
2. Is J2 meant to power the board? If not, separate J2 VBUS from +5V (IC1-3). If it is, add a diode so J5 cannot back-feed J2.
3. Do you want VBUS-sense on J2 for SOFTCON gating (IC1-5)?
4. Will the WB bank ever run at 1.8 V (the reason for R56)? If not, remove R56 (IC1-8).
5. Target values for R70/R71 (+3V3) and R67/R68 (+2V5) (IC1-4).
6. Confirm the gateware drives SOFTCON active-HIGH. The current `.ccf` comment says "SOFTCON (Pin 2)", which is correct, but the schematic net name `TranFTCO_N` suggests active-low.
