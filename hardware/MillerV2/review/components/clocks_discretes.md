# Component review: CR1 (FPGA oscillator), D2 (J5 VBUS Schottky), Q1 (+2V5 indicator NPN)

## 1. Header

| Ref | Design value / symbol / footprint / BOM field | Exact variant assumed | Datasheet used |
|---|---|---|---|
| CR1 | Value `ECS-TXO-3225MV-100-TR`; symbol `OLIMEX_Devices:Oscillator-100MHZ_TXC-7W` (library not in sym-lib-table, ERC erc.md:102); footprint `Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm_HandSoldering`; no MPN/LCSC field; sheet /FpgaMisc/ | ECS-TXO-3225MV, frequency code 100 = **10.000 MHz**, stability blank = ±2.5 ppm, temp blank = -30…+85 °C, TR = tape & reel | `datasheets/ECS-TXO-3225MV.pdf` (2 pages; no revision printed, PDF created 2019-12-31). Read p.1 (electrical table, part-numbering guide) and p.2 (Fig.1 package, Fig.2 land pattern, Pin Connections, Tri-State Function, Developed Frequencies). |
| D2 | Value `SS12`; symbol `Diode:SS12` (KiCad lib default footprint is `Diode_SMD:D_SMA`); footprint `Diode_SMD:D_SOD-123`; LCSC `C84354`; Datasheet field Vishay SS12; Description "20V 1A Schottky Diode, SMA"; sheet /DirtyJtag/ | **Conflict.** The value and Datasheet field give Vishay SS12 in SMA (DO-214AC). LCSC C84354 is **MCC B5819W-TP, SOD-123, 40 V, 1 A** (per the lcsc.com product page, a secondary source). No datasheet for B5819W is in `datasheets/`. | `datasheets/SS12_Vishay.pdf` (doc 88746, rev 23-Apr-2020). Read p.1 (package, max ratings), p.2 (VF, IR, thermal) and p.4 (SMA outline). It covers SS12/SMA only, so the B5819W-TP is UNVERIFIED (datasheet needed). |
| Q1 | Value `MMBT2222A`; symbol `Transistor_BJT:MMBT2222A` (Sim.Pins 1=B 2=E 3=C); footprint `Package_TO_SOT_SMD:SOT-23`; LCSC `C916372`; Datasheet field Nexperia; sheet / | **Three different sources.** The Datasheet field names Nexperia, the review copy is Diodes Inc DS30041, and LCSC C916372 is **JSMSEMI MMBT2222A SOT-23** (lcsc.com product page). The Diodes datasheet is used as the reference. The JSMSEMI pinout is UNVERIFIED (datasheet needed). | `datasheets/MMBT2222A.pdf` (Diodes DS30041 Rev.18-2, June 2025). Read p.1 (SOT23 top-view pinout figure), p.2 (abs-max), p.4 (electrical characteristics), and pp.6–7 (package outline, pad layout). |

Supporting sources:
- `GateMate_DS1001.pdf` (DS1001, November 2026): §2.6.1 pp.102–104 (PLL reference clock sources: CLK0 = 2nd function of N14) and Table 4.5 p.161 (GPIO single-ended VIH/VIL, VDDIO 1.1–2.7 V).
- `gatemate-ccgm1a1-pinlist.csv`: N14 = IO_SB_A8 / CLK0, bank SB.
- Olimex GateMateA1-EVB Rev C schematic: its CR1 is "Q10MHz/30ppm/1.62V-3.63V/4P (SX5M10.000M20F30TNN)".

The netlist (`scripts/q.py`) is the source for all connectivity.

---

## 2. Pin tables

### CR1 (ECS-TXO-3225MV-100-TR)

Footprint pad positions (footprint coordinates, y down, top view): pad 1 (−1.375, +1.1) bottom-left, pad 2 (+1.375, +1.1) bottom-right, pad 3 (+1.375, −1.1) top-right, pad 4 (−1.375, −1.1) top-left. The ECS p.2 Fig.1 top view has #1 bottom-left, #2 bottom-right, #3 top-right and #4 top-left, so the pads **match**. The symbol pin numbers match the pad numbers, and all pad nets equal the schematic nets (pins/CR1.md).

| Pin | Name (symbol) | Datasheet name | Net | Status | Reason + citation |
|---|---|---|---|---|---|
| 1 | E/D | #1 Tri-State | `+2V5` | OK | ECS p.2 Tri-State Function: "High or NC: Output Active; Low: Disable High-Z". Tied to VDD, so the output is always on. As a result it can never be tri-stated (see CR1-4). |
| 2 | VSS | #2 Ground | `GND` | OK | ECS p.2 Pin Connections. |
| 3 | OUT | #3 Output | `Net-(CR1-OUT)` → R5 (100 Ω) → `CLK0` = U1.N14 (CLK0/IO_SB_A8), and also R50 (100 Ω) → J4.27 | CHECK | HCMOS output, VOH ≥ 0.9·VDD and VOL ≤ 0.1·VDD into 15 pF max (ECS p.1). R5 is a source series termination. The second branch to header J4.27 is covered in CR1-4 and CR1-5. Level compatibility is conditional on the +2V5 value (CR1-3). |
| 4 | VDD | #4 VDD | `+2V5` | CHECK | Range is 1.7–3.6 V (ECS p.1 "Input Voltage"). 2.5 V is inside it, but the rail's actual value depends on U12 feedback resistors R67 and R68, which are both "ToDo" (rails.md). Decoupling: C2 100 n (same sheet /FpgaMisc/, +2V5–GND). ECS p.2 Fig.2 shows 0.01 µF + 0.1 µF at VDD (CR1-6). |

### D2 (SS12 / LCSC C84354)

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | K | `+5V` (J2 VBUS A4/A9/B4/B9, U3/U4/U9/U12/U13/U14 inputs, PWR_LED1/2 anodes, C65 22 µ, etc.) | WARNING | The cathode on the board rail is the correct orientation for OR-ing J5 VBUS into +5V. The KiCad symbol pin 1 = K maps to SOD-123 pad 1, and the pad nets match (pins/D2.md). The cathode mark of the actually placed B5819W-TP is UNVERIFIED (datasheet needed). Package mismatch: D2-1. Back-feed: D2-2. |
| 2 | A | `Net-(D2-A)` = J5 VBUS A4/A9/B4/B9 only | OK (polarity) | The anode on the connector VBUS is correct. Note that pcb_parity.md:28/30 reports that J5 symbol pins A9 and B9 have no footprint pad. VBUS then rides on the A4/B4 pads only; this belongs to the J5 review. |

### Q1 (MMBT2222A)

The Diodes p.1 "Top View Pinout" drawing shows the single lead as C, with E and B on the opposite side, and carries **no pin numbers**. The mapping was therefore made by geometry. Rotating the top view 180° (no mirroring) puts C on the right, B top-left and E bottom-left. KiCad SOT-23 has pad 3 at (+0.94, 0), pad 1 at (−0.94, −0.95) and pad 2 at (−0.94, +0.95). That gives pad 1 = B, pad 2 = E and pad 3 = C, which **matches** the symbol (1=B, 2=E, 3=C) and the netlist pad nets (pins/Q1.md). This is the standard JEDEC SOT-23 BJT order. The JSMSEMI BOM part is UNVERIFIED.

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | B | `Net-(Q1-B)` → R49 1.5 k → `+2V5` | OK (NOTE) | IB ≈ (2.5 − 0.7)/1.5 k ≈ 1.2 mA. The VEB reverse rating of 6 V is never approached (Diodes p.2). Base current is oversized (Q1-1). |
| 2 | E | `GND` | OK | Diodes p.1 pinout (geometric mapping above). |
| 3 | C | `Net-(Q1-C)` → R83 2 k → PWR_LED2 K; PWR_LED2 A = `+5V` | OK | IC ≈ (5 − VF,LED − VCE(sat))/2 k ≈ 0.8–1.5 mA for VF 2.0–3.3 V. The LED has no MPN or datasheet, so its VF is UNVERIFIED. VCEO is 40 V and IC max 600 mA (Diodes p.2). Forced β ≈ 1, so Q1 is deeply saturated with VCE(sat) < 0.3 V (Diodes p.4 at 150 mA/15 mA, conservative). |

**Circuit purpose (from netlist).** Q1's base is driven only from +2V5 through R49, so Q1 is on whenever +2V5 is up. Q1 sinks PWR_LED2, which is fed from +5V through R83 2 k. PWR_LED2 is therefore a "+2V5 rail present" indicator, as opposed to PWR_LED1 (via R65 2 k), which lights whenever +5V is present. Driving the LED from +5V allows a green LED with VF around 3 V that 2.5 V could not light.

---

## 3. Findings

**CR1-1 — NOTE — CR1 (symbol) — symbol name and library are misleading or missing**
- Design: The value is `ECS-TXO-3225MV-100-TR`, but the lib_id is `OLIMEX_Devices:Oscillator-100MHZ_TXC-7W`. The OLIMEX_Devices library is not in the project's sym-lib-table (erc.md:102: "current configuration does not include the symbol library 'OLIMEX_Devices'"). The symbol is used from cache. CR1 has no MPN or LCSC field.
- Spec: In the ECS part number, "100" means 10.000 MHz (ECS p.2 "Developed Frequencies" table: Abbreviation 100 → 10.000 MHz; p.1 part-numbering guide: "250 = 25.000 MHz"). The series range is 8.000–60.000 MHz (ECS p.1), so a 100 MHz version does not exist. The symbol pin numbers and names do match ECS p.2 Pin Connections.
- Fix: Rename or relink the symbol to a local library entry, such as "ECS-TXO-3225MV 10 MHz". Add MPN `ECS-TXO-3225MV-100-TR` and a distributor part number.

**CR1-2 — CHECK — CR1.3 → U1.N14 (CLK0) — confirm 10 MHz is the intended reference**
- Design: CR1 has frequency code 100 (10.000 MHz). It drives `CLK0` = U1.N14 through R5 100 Ω. The Olimex reference also uses a 10 MHz oscillator on its CR1 (SX5M10.000M).
- Spec: DS1001 §2.6.1 p.102 lists CLK0 (N14 2nd function) as a PLL reference source. DS1001 gives only fDCO ranges (p.104) and divider maximum input frequencies (Table 2.63 p.105). No minimum or maximum for the PLL reference input was found, so the PLL reference range is **UNVERIFIED** (datasheet needed).
- Fix: Confirm that the gateware/PLL constraints assume 10 MHz, not 100 MHz (the symbol name suggests 100 MHz).

**CR1-3 — CHECK — CR1.4 / U1 VDD_SB — the supply and level match depend on the undefined +2V5 divider**
- Design: CR1.4 VDD = `+2V5`. FPGA bank SB: U1.N11, N13 and R15 on `+2V5`; N18 and T18 on `+2V5` through R16 and R18 (0 Ω); VDD_CLK T14 on `+2V5`. The +2V5 rail is U12 (MIC5219) with R67 and R68 both "ToDo" (rails.md).
- Spec, assuming VDD = 2.5 V:
  - CR1 supply 1.7–3.6 V (ECS p.1): OK.
  - VOH ≥ 0.9·2.5 = 2.25 V against GateMate VIH ≤ 0.67·VDDIO = 1.675 V with Schmitt on (0.51·VDDIO = 1.275 V with Schmitt off): OK.
  - VOL ≤ 0.25 V against VIL ≥ 0.31·VDDIO = 0.775 V: OK (DS1001 Table 4.5 p.161).
  - VDDIO max is 2.7 V (DS1001 Table 4.5).
  - The oscillator and the bank share one rail, so the levels track automatically.
- Fix: None, as long as U12 ends up at 2.5 V. See the U12 review for the R67/R68 values.

**CR1-4 — CHECK — CR1.3 / CLK0 / J4.27 — the oscillator cannot be disabled, but CLK0 is also routed to a header**
- Design: `CLK0` (U1.N14, R5.1) → R50 100 Ω → `Net-(J4-Pin_27)` → J4.27 (2×15 header). CR1.1 E/D is hard-tied to `+2V5`.
- Spec: The output is active whenever pin 1 is high or NC (ECS p.2 Tri-State Function). If J4.27 is meant as an *external* clock input, the external driver and CR1 fight through only R5 + R50 = 200 Ω, about 12.5 mA at 2.5 V. ECS does not specify output drive or short-circuit current (UNVERIFIED).
- Fix: State the purpose of J4.27. If it is a clock output or monitor, R50 is fine. If it is an external clock input, connect E/D to a jumper or pull-up so it can be pulled low, or make R5 DNP when the external clock is used.

**CR1-5 — NOTE — CR1.3 — the header stub adds load**
- Design: As in CR1-4, the oscillator output also drives the R50 branch and the J4 header pin plus any attached cable.
- Spec: Output load is 15 pF CMOS max, and rise/fall time is 5 ns max at that load (ECS p.1). R5 isolates the oscillator from the line capacitance to some extent. With an external cable on J4.27, edge rate at N14 degrades and reflections can return to CLK0.
- Fix: Make R50 DNP by default, or note in the documentation that J4.27 should only be lightly loaded.

**CR1-6 — NOTE — CR1.4 — decoupling is a single 100 nF**
- Design: C2 100 n (0402, +2V5–GND, sheet /FpgaMisc/) is the local decoupling cap.
- Spec: ECS p.2 Fig.2 land pattern shows a 0.01 µF and a 0.1 µF bypass capacitor at the VDD pad.
- Fix: This is acceptable as is. Optionally add a 10 nF in parallel next to pin 4.

**CR1-7 — NOTE — CR1 footprint — the Abracon ASE hand-soldering land pattern is used instead of ECS's**
- Design: The footprint has pads 1.95 × 1.65 mm at 2.75 × 2.2 mm pitch.
- Spec: ECS p.2 Fig.1 terminals are 1.0 mm wide with a 1.2 mm gap, 0.75 mm high with a 1.0 mm gap. The Fig.2 recommended land is 1.3 × 1.1 mm pads. The footprint pads fully cover the package terminals, and the numbering matches (see pin table).
- Fix: None required. The larger pads suit hand soldering.

**D2-1 — WARNING — D2 — the value and Datasheet field (SS12, SMA) conflict with the footprint (SOD-123) and LCSC part (B5819W-TP)**
- Design: D2 value `SS12`, Datasheet field Vishay SS12, Description "20V 1A Schottky Diode, SMA". The footprint is `Diode_SMD:D_SOD-123`, with pads 0.9 × 1.2 mm at ±1.65 mm. LCSC is `C84354`, which is MCC B5819W-TP, SOD-123, 40 V, 1 A according to the lcsc.com product page.
- Spec: SS12 exists only in SMA (DO-214AC). Its body is 3.99–4.50 mm long, overall 4.93–5.28 mm with leads, and the mounting pad layout has 5.28 mm reference span with 1.68 mm wide pads (Vishay p.1 and p.4). It cannot be placed on SOD-123 pads. The board only works if the assembler uses the LCSC number. If they order by value or datasheet, the part will not fit.
  - The B5819W-TP's VF, IR, thermal resistance and cathode marking are **UNVERIFIED** (datasheet needed).
  - The SS12 figures do not transfer to it. For reference, SS12 is VF ≤ 0.50 V at 1 A, IF(AV) 1 A, RθJA 88 °C/W on 5 × 5 mm pads (Vishay p.2).
- Fix: Change the value, Datasheet and Description to B5819W-TP (or another SOD-123 Schottky ≥ 1 A, ≥ 20 V), and add its datasheet to the review. Alternatively, keep SS12 and change the footprint to `Diode_SMD:D_SMA`.

**D2-2 — WARNING — J2 VBUS / +5V / D2 — J2 VBUS is tied directly to +5V, so the board can back-drive J2 VBUS and into J2's host**
- Design: `+5V` contains J2.A4/A9/B4/B9 (VBUS) directly, with no diode or switch, together with D2.K. J5 VBUS reaches +5V only through D2 (anode `Net-(D2-A)`). J2 CC1 and CC2 have R8 and R80 5.1 k pull-downs (Rd), so J2 presents as a sink.
- Spec:
  - J5 only: +5V ≈ VBUS_J5 − VF appears on J2's VBUS pins. A Type-C sink then has voltage on VBUS, which a source expects at vSafe0V before it attaches. A cable to a powered-off host back-powers that host's VBUS.
  - Both ports connected: if VBUS_J5 − VF > VBUS_J2, D2 conducts and J5's host drives current into J2's host VBUS output. USB host VBUS can legitimately differ, for example 4.75 vs 5.25 V at the port, which exceeds the low-current Schottky VF.
  - D2 only blocks the reverse direction into J5.
- Fix: Add the same OR-ing on J2, such as a second Schottky or ideal-diode/load switch. This also makes the two inputs symmetric.

**D2-3 — CHECK — +5V — Schottky drop and current budget (depends on ASSUMED loads)**
- Design:
  - +5V feeds U14 (core buck), U9, U12 and U13 (MIC5219 LDOs), U3 (TPS22919 → ISO), U4, and the LEDs.
  - Powered from J5 only, +5V = VBUS − VF(D2). With VBUS at 4.40–5.25 V at the device end of a USB 2.0 cable and VF around 0.3–0.5 V, +5V can be about 3.9–4.95 V.
  - Load, using the DESIGN_INTENT ASSUMED figures: LDO input current equals output current, so 300 + 100 + 100 mA, plus ISO 60 mA, plus core 500 mA × 1.2 V / (5 V · η≈0.85) ≈ 140 mA. That totals about 700 mA from +5V.
- Spec:
  - This is within the 1 A IF(AV) of SS12 (Vishay p.1). The B5819W-TP rating is UNVERIFIED.
  - It exceeds the 500 mA USB 2.0 default budget. J5 uses Rd only, with no Type-C current advertisement detection.
  - At 0.7 A × ~0.45 V ≈ 0.3 W in SOD-123, the dissipation is not negligible (UNVERIFIED without the datasheet).
  - ISO 7816 class A VCC requires ≥ 4.5 V. Through U3 (a load switch, no regulation), ISO may fall below that when powered from J5 only. Cross-reference the U3 review.
- Fix: Confirm the real load, and whether J5-only operation must support the smart-card ISO supply. Consider an ideal-diode controller or a lower-VF part.

**Q1-1 — NOTE — Q1.1 / R49 — the base drive is about 20× more than needed**
- Design: R49 1.5 k from `+2V5` gives IB ≈ 1.2 mA. IC through R83 2 k is about 1–1.5 mA.
- Spec: hFE ≥ 50 at 1 mA (Diodes p.4). For hard saturation with forced β ≈ 10, IB ≈ 0.15 mA is enough, which means R49 ≈ 10–12 k. The current design wastes about 1.1 mA continuously on +2V5. This is harmless.
- Fix: Optionally change R49 to 10 k.

**Q1-2 — NOTE — Q1 — inconsistent part sourcing in the BOM fields**
- Design: The Datasheet field is a Nexperia URL, while LCSC C916372 is JSMSEMI MMBT2222A (lcsc.com).
- Spec: The pinout was verified against Diodes DS30041 p.1 (geometric mapping, since the figure has no pin numbers). The JSMSEMI pinout is UNVERIFIED, although it is the industry-standard SOT-23 B-E-C order.
- Fix: Align the Datasheet field with the BOM part, and check the JSMSEMI datasheet pin order before ordering.

---

## 4. Open questions for designer
1. Is 10 MHz the intended FPGA reference frequency? The value code 100 means 10.000 MHz, while the symbol name says 100 MHz.
2. What is J4.27 (through R50) for: a clock output/monitor, or an external clock input? If it is an input, CR1 needs a way to be disabled (CR1-4).
3. Which D2 part is intended: B5819W-TP SOD-123 (the LCSC field) or SS12 SMA (value and datasheet)? Please supply the datasheet of the chosen part.
4. Should the board run from J5 only (programmer port) with the full FPGA and ISO 7816 load? See the voltage and current budget in D2-3.
5. Is J2 meant to power the board at all? If so, add OR-ing to stop the back-feed (D2-2). If not, isolate J2 VBUS from +5V and use it only as a VBUS-detect sense.
6. What is the MPN and VF of PWR_LED2 (GREEN 0402)? It is needed to confirm LED current (about 1 mA expected).
