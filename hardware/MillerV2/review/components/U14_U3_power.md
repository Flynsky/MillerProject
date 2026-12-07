# U14 (VDD_CORE buck) and U3 (ISO load switch): component review

## 1. Header

| Item | U14 | U3 |
|---|---|---|
| Part / symbol | TPS62A02ADRL (`Regulator_Switching:TPS62A02ADRL`) | TPS22919DCK (`Power_Management:TPS22919DCK`) |
| Exact variant assumed | TPS62A02ADRLR: 2 A, **FPWM** (forced PWM, no PSM), pin 6 = PG, SOT-563-6 (DRL). The MPN field in the design is empty. | TPS22919DCKR: SC-70-6 (DCK). This is the only package. The MPN field is empty. |
| Footprint | `Package_TO_SOT_SMD:SOT-563`, 6 pads, no EP | `Package_TO_SOT_SMD:SOT-363_SC-70-6`, 6 pads, no EP |
| Datasheet | `datasheets/TPS62A02A.pdf`, TI SLUSEG9E (Dec 2021, rev. Jun 2024) | `datasheets/TPS22919.pdf`, TI SLVSEN5B (Oct 2018, rev. May 2019) |
| Pages read | p1, p3 (Device Comparison Table 4, Fig 5-1, Table 5-1), p4 (6.1 Abs Max, 6.3 ROC), p5–6 (6.5 EC), p8–10 (7.2–7.4, Table 7-1), p11–13 (8.2, Table 8-2, Eq. 2, Table 8-3, 8.2.2.3) | p1, p3 (Pin Functions), p4 (6.1, 6.3), p5–6 (6.5, 6.6), p12 (8.2 Functional Block Diagram, rendered to an image), p13–14 (8.3.1, 8.3.3, Table 1, Table 2), p16–17 (9.2.2, 10) |

Supporting sources:
- `datasheets/MIC5219.pdf` (Microchip DS20006021A): p5 Abs Max; p7 ENABLE Input table.
- `datasheets/GateMate_DS1001.pdf`: p131, p136 (§3.2.1 POR, Fig 3.2), p137, p157 (Table 4.1 Abs Max), p158 (Table 4.2 Operation range), p161 (GPIO DC table).
- `datasheets/RP2040.pdf`: p589 (pin table; RUN = Digital In (FT), pull-up), p592–593 (VPIN, RPU).
- `datasheets/SS12_Vishay.pdf`: VF.
- Olimex GateMateA1-EVB Rev C schematic, used as a reference design and not as a specification. Text was extracted with pdftotext.

The netlist from `scripts/q.py` is the ground truth for connectivity. I grepped `Power.kicad_sch` and `MillerV2.kicad_sch` only for property fields and text notes: there are no voltage, tolerance or dielectric fields on the passives, and I read the text note "Vout=0.6*(1+Ra/Rb)".

---

## 2. Pin tables

### U14 (TPS62A02ADRL, SOT-563)

Pin numbers and names are from SLUSEG9E p3 Fig 5-1 (left, DRL) and Table 5-1. Footprint pads 1–6 are present, and the PCB pad nets equal the schematic nets (`pins/U14.md`).

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | GND | GND | OK | Table 5-1: GND = pin 1 (SOT563). |
| 2 | SW | Net-(U14-SW) → L3.1 only | OK | Table 5-1: SW = pin 2. L3 = DFE252012F-1R0M, 1.0 µH, matching the ROC nominal L of 1.0 µH (p4 §6.3). Inductor saturation current: see U14U3-6. |
| 3 | VIN | +5V | OK | Table 5-1: VIN = pin 3. ROC VIN is 2.5–5.5 V (p4). +5V is USB VBUS: directly from J2, or about 4.3–4.75 V through D2 (SS12, VF ≤ 0.50 V at 1 A per SS12_Vishay.pdf). Both are in range. Input capacitance on +5V is C33/C64/C75/C78 4µ7, C65 22µ and C36 100n. The recommendation is 4.7 µF X5R/X7R (p13 §8.2.2.3). Voltage rating and placement: see U14U3-9. |
| 4 | EN | +5V | OK | Table 5-1: EN = pin 4, "do not leave floating". VEN(R) is 1.2 V min to enable (p5). Abs max for EN is 6.5 V (p4). Tying EN to VIN is allowed (Fig 8-2 ties EN to VIN through 499k, but a direct tie is within abs max). The rail always starts when +5V exceeds UVLO (2.4 V typ, p5). |
| 5 | FB | Net-(U14-FB): R53 1k to VDD_CORE; R54 2k, R61 3.01k, R64 6.04k **DNP** to GND | CHECK | VFB = 0.600 V (591–609 mV, p5). Vout = **1.099 V** nominal (calculation in U14U3-3). This is Speed mode per DS1001 p158 Table 4.2 (1.05–1.15 V). R2(eff) = 1.20 kΩ, below the 100 kΩ limit (p12). Intent: see U14U3-3. The fit option that reaches abs max: see U14U3-4. |
| 6 | PG | Net-(U14-PG) → R85 0R → PG_Core | ERROR | Open drain (Table 5-1). The pull-up is R84 100k to +5V, which is ≤ 5.5 V (Table 5-1 note) and within abs max 6.5 V. The PG_Core node, however, also carries R76 10k to ~{RST_FPGA} and two MIC5219 EN inputs. See U14U3-1 and U14U3-2. |

### U3 (TPS22919DCK, SC-70-6)

Pin numbers and names are from SLVSEN5B p3 Pin Functions. Footprint pads 1–6 are present, and the PCB pad nets equal the schematic nets (`pins/U3.md`).

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | IN | +5V | OK | p3: IN = pin 1. ROC VIN is 1.6–5.5 V (p4). The recommended CIN is 1 µF (p17 §10), and the shared +5V net is well above that. |
| 2 | GND | GND | OK | p3: GND = pin 2. |
| 3 | ON | isoV0: U1.G16 (IO_EA_A8, bank EA, VDD_EA = +2V5), R29 10k to GND | CHECK | ON thresholds (p4 §6.3) are VIH ≥ 1.0 V and VIL ≤ 0.35 V, with abs max 6 V. FPGA bank EA runs at +2V5, so the drive-high margin is large. R29 plus the internal smart pull-down (530 kΩ, p5) keep the switch off while the FPGA is unpowered. The state before configuration is unknown: see U14U3-8. |
| 4 | NC | unconnected-(U3-NC-Pad4) | OK | p3: "No connect pin, leave floating." |
| 5 | QOD | unconnected-(U3-QOD-Pad5) | OK (with note) | p3 and p14 Table 2: an open QOD disables quick discharge, and VOUT floats when off. **This is correct for this topology.** Tying QOD to OUT would put RPD,QOD = 24 Ω (p5) on ISO whenever ON is low, which loads U4 (MIC5219) when U4 is the ISO source. The discharge behaviour this leaves: see U14U3-11. |
| 6 | VOUT | ISO (also U4.5 MIC5219 OUT, U6.19 TXB0108 VCCB, J1.2, C38/C63 4µ7, R34 ToDo) | CHECK | p3: VOUT = pin 6. The power FET's body diode conducts OUT→IN (p12 Functional Block Diagram) and there is no reverse-current blocking. See U14U3-7 and U14U3-10. |

---

## 3. Findings

### U14U3-1: ERROR. R76 couples PG_Core (MIC5219 enables) to ~{RST_FPGA}. The reset button turns off +2V5/+1V8, and +2V5 may never start.
- **Ref.Pin / Net:** U14.6 → R85 → PG_Core, then R76 (10k) to ~{RST_FPGA}. ~{RST_FPGA} connects to U1.T15 (RST_N), R10 100R to U7.26 (RP2040 RUN), R1 1k to the FPGA_RST1 button (pin 2 = GND), R45 2k plus the FPGA_RST2 LED to +2V5, C4 100n, and J4.25.
- **Evidence (design):**
  - PG_Core = R84 100k to +5V, R76 10k to ~{RST_FPGA}, U9.3 EN, U12.3 EN, C73 4µ7 DNP, and R85.
  - U9 supplies +1V8 and U12 supplies +2V5. +2V5 also powers RP2040 IOVDD, FPGA VDD_CLK (U1.T14) and VDDIO.
- **Evidence (spec):**
  - MIC5219 EN (MIC5219.pdf p7, ENABLE Input): VENL ≤ 0.4 V and VENH ≥ 2.0 V. Between those values the state is undefined.
  - GateMate RST_N has an internal pull-up and is supplied from VDD_CLK (DS1001 p131, p136 §3.2.1). The pull-up value and the pin's behaviour with VDD_CLK = 0 V are not given: **UNVERIFIED**.
  - RP2040 RUN is "Digital In (FT)" with a pull-up to IOVDD (RP2040.pdf p589).
- **Case (c), button pressed (deterministic):**
  - ~{RST_FPGA} is pulled through 1k to GND, so PG_Core = 5 V × (10k + 1k) / (100k + 10k + 1k) = **0.50 V**, before subtracting EN current.
  - 0.50 V is above VENL max 0.4 V and below VENH 2.0 V, so the state is undefined, and with the EN sink current it falls further.
  - Pressing the FPGA reset button therefore drops or may drop +2V5 and +1V8. That browns out the FPGA I/O and the RP2040 (programmer). An external reset driven through J4.25 behaves the same way.
- **Case (a), power-up:**
  - U14 releases PG after soft start (1 ms, SLUSEG9E p5) while +2V5 = 0 V, because U12 waits on this same PG_Core.
  - Every pull-up on ~{RST_FPGA} then goes to an unpowered rail. If RST_N or RUN clamp to +2V5 (≈0 V) through ESD structures, ~{RST_FPGA} sits near 0.3–0.7 V.
  - In that case PG_Core ≈ 0.6 V + 4.4 V × 10k / 110k ≈ **1.0 V**, which is undefined for MIC5219 EN, so +2V5 may never come up (a deadlock).
  - The RP2040 RUN pin is fault tolerant (little current below 3.63 V with IOVDD = 0, p589). The GateMate RST_N clamp behaviour is UNVERIFIED, so this sub-case depends on silicon that is not documented.
- **Case (b), normal operation:** R84 pushes ~{RST_FPGA} above +2V5. That violates VIN ≤ VDDIO + 0.4 V (DS1001 p161, GPIO table, assumed to apply to RST_N) and is above RP2040 VPIN ≤ IOVDD + 0.5 V (p592). The current is limited to about 20 µA, so this is a stress issue, not damage.
- **Reference:** Olimex Rev C uses D1 = 1N5819 ("Power-Good Reset") in this position. A diode passes only PG-low to RST_N and blocks the other two directions.
- **Fix:**
  - Replace R76 with a small Schottky diode: anode on ~{RST_FPGA}, cathode on PG_Core. PG low then pulls RST low, but RST low cannot pull PG_Core down and PG_Core cannot drive RST above 2.5 V. Alternatively, remove R76.
  - Also apply U14U3-2.

### U14U3-2: WARNING. A 100 kΩ pull-up on PG_Core is too weak for the worst-case EN current of two MIC5219s.
- **Ref.Pin / Net:** R84 (100k, +5V to PG_Core); U9.3 and U12.3 EN.
- **Evidence (design):** PG_Core is pulled up only by R84 = 100k. The PG output itself sources nothing.
- **Evidence (spec):** MIC5219.pdf p7: IENH is 2 µA min, 5 µA typ, 20 µA max at 25 °C, and 25 µA max over temperature, at VEN ≥ 2.0 V. VENH min is 2.0 V.
- **Calculation:**
  - Typical: 5.0 V − 100k × 2 × 5 µA = 4.0 V. This works.
  - Worst case at 25 °C: 5.0 V − 100k × 40 µA = 1.0 V, below 2.0 V. Over temperature (2 × 25 µA) the result is ≈ 0 V.
  - The R84 current available at 2.0 V is (5 − 2) / 100k = 30 µA, which is less than the 40–50 µA the two EN inputs can sink.
- **Fix:** Use 10k–22k for R84. With 10k, at most 0.5 mA flows into PG when it is low, within IPG ≤ 1 mA (SLUSEG9E p4 §6.3), and VOL ≤ 0.4 V at 1 mA (p5) still meets VENL ≤ 0.4 V. With 10k, worst case: 5 V − 10k × 50 µA = 4.5 V.

### U14U3-3: CHECK. VDD_CORE is set to 1.10 V (Speed mode). DESIGN_INTENT says "normal" mode, which does not exist in DS1001.
- **Ref.Pin / Net:** U14.5 FB. R53 1k (top). R54 2k and R61 3.01k (bottom, fitted). R64 6.04k is **DNP** (confirmed with q.py).
- **Evidence (design):**
  - Rbot = 2k ∥ 3.01k = 1.2016 kΩ.
  - Vout = 0.6 × (1 + 1k / 1.2016k) = **1.099 V**.
- **Tolerance:** VFB is 591–609 mV (SLUSEG9E p5), and 1 % resistors are assumed because no tolerance field exists in the design. Vout ranges from 0.591 × (1 + 0.99 / 1.2136) = **1.073 V** to 0.609 × (1 + 1.01 / 1.1896) = **1.126 V**, inside DS1001 p158 Table 4.2 Speed mode (1.05–1.15 V). Ripple and load transients consume part of the remaining ±24 mV and are not included.
- **The fit options form a selectable scheme. R54 is always fitted:**

| Fitted bottom resistors | Rbot | Vout nominal | DS1001 p158 mode |
|---|---|---|---|
| R54 only | 2.000 k | 0.900 V | Low power (0.85–0.95). The schematic note says SerDes needs ≥ 0.95 V. |
| R54 + R64 | 1.5025 k | 0.999 V | Economy (0.95–1.05) |
| **R54 + R61 (as fitted)** | **1.2016 k** | **1.099 V** | **Speed (1.05–1.15)** |
| R54 + R61 + R64 | 1.0022 k | 1.199 V (max ≈ 1.23 V) | Above the operating range, at or over abs max 1.20 V (DS1001 p157 Table 4.1). See U14U3-4. |

- **Reference:** Olimex Rev C uses the same 1k / 2k / 6.04k / 3.01k values with the same mode table (0.90 / 1.00 / 1.10 V).
- **Question for the designer:** Confirm that Speed mode (1.1 V) is the intent. DESIGN_INTENT's "normal mode" is not a DS1001 term. No mismatch is flagged beyond that; the core-voltage choice is reviewed elsewhere.

### U14U3-4: WARNING. The resistor options allow a 1.20 V core, which is the GateMate abs max.
- **Ref.Pin / Net:** R61 and R64 are both on Net-(U14-FB).
- **Evidence (design):** These are independent 0402 positions. Nothing prevents fitting both, and R64 is only a DNP flag on the BOM.
- **Evidence (spec):** Vout = 1.199 V nominal and up to about 1.23 V worst case (previous table). The VDDcore abs max is 1.20 V (DS1001 p157 Table 4.1).
- **Reference:** Olimex Rev C used a 3-pin jumper (1-2 / 2-3), which makes the options mutually exclusive.
- **Fix:**
  - Use a 3-pad shared footprint or a solder jumper so that only one of R61 or R64 can be fitted.
  - Alternatively, add a silkscreen or schematic note "fit R61 XOR R64".

### U14U3-5: WARNING. VDD_CORE output capacitance (about 102 µF) is outside the TPS62A02 characterized range.
- **Ref.Pin / Net:** VDD_CORE: C71 22µ (0805) and 17 × 4µ7 (0402): C41–C43, C44, C46, C50, C52–C61, C40. Caps behind the 1 Ω filters (C47, C48, C49, C72) are not counted.
- **Evidence (design):** 22 + 17 × 4.7 = **101.9 µF** nominal. No feed-forward capacitor is fitted, which is acceptable because it is optional.
- **Evidence (spec):**
  - SLUSEG9E p13 §8.2.2.3: "designed to operate with an output capacitor of 10µF to 47µF".
  - p12 Table 8-3: for 0.6 ≤ Vout < 1.2 V with L = 1 µH, only 22 µF (+) and 2×22 µF (++) are proven. p4 §6.3 gives a nominal COUT of 44 µF for Vout < 1.2 V.
  - At 1.1 V, DC-bias derating on X5R is small, so the effective capacitance stays about 2× above the maximum.
- **Risk:** The loop bandwidth and phase margin are not guaranteed by TI with roughly 100 µF. Olimex Rev C also exceeded the range (22 + 47 + 10 µF bulk plus BGA decoupling), so it is probably workable, but it is unverified.
- **Fix:**
  - Reduce the bulk near U14 to the 2 × 22 µF recommendation and keep the 4µ7 BGA decoupling, which is partially isolated by trace inductance.
  - Alternatively, verify with a load-step test on the prototype (0 → 0.5 A step, check ringing and overshoot) or with TI WEBENCH.

### U14U3-6: CHECK. The L3 saturation current is unverified against the TPS62A02 current limit. TI lists DFE252012F-1R0M for the 1 A part.
- **Ref.Pin / Net:** L3 (DFE252012F-1R0M, 1008 footprint `L_1008_2520Metric`), between Net-(U14-SW) and VDD_CORE.
- **Evidence (spec):**
  - SLUSEG9E p12 Table 8-2 lists "DFE252012F-1R0M (1A) / XGL3520-102MEC (2A)".
  - The TPS62A02 high-side peak current limit is 2.7 A min and 3.4 A typ, and the low-side valley limit is 4.2 A typ for DRL (p5).
  - There is no Murata datasheet in `datasheets/`, so L3 Isat and Irated are **UNVERIFIED – datasheet needed**.
- **Calculation:**
  - ΔIL = Vout × (1 − Vout/Vin) / (L × fsw) = 1.1 × (1 − 0.22) / (1 µH × 2.4 MHz) = 0.36 A p-p.
  - At the assumed 0.5 A core load, the peak current is 0.68 A, which is fine in normal operation.
  - In overload or short circuit, the inductor must carry the current up to the HS limit (≤ 3.4 A typ, with no max specified). If Isat is lower, the inductor saturates before HICCUP engages.
- **Fix:**
  - Confirm that the DFE252012F-1R0M Isat is at least about 3.4 A, or accept it with a documented core-load limit.
  - Alternatively, use the TI 2 A recommendation (XGL3520-102MEC), or use the 1 A TPS62A01A if the core load is ≤ 1 A.

### U14U3-7: CHECK. ISO has two sources with no hardware interlock. If isoV0 and isoV1 are both high, 5 V reaches a class B/C card.
- **Ref.Pin / Net:**
  - U3.6 VOUT and U4.5 (MIC5219 OUT) are both on ISO.
  - U3.3 ON = isoV0 (U1.G16). U4.3 EN = isoV1 (U1.G17).
- **Evidence (design):** The two outputs are tied directly together. Selection is by FPGA firmware only.
- **Evidence (spec):**
  - The TPS22919 has no reverse blocking. The body diode conducts OUT→IN (p12 Functional Block Diagram), and the datasheet states no reverse-current specification.
  - With U3 on (RON 89 mΩ typ at 5 V, p5), ISO ≈ +5V. U4 is then back-driven to its own VIN level. No current flows into U3 in either direction, because IN ≥ OUT always holds: both are fed from +5V.
  - With U3 off and U4 on (1.8 or 3 V), IN = 5 V > OUT, so the body diode is reverse-biased. There is no back-feed, and the leakage with OUT > 0 V is not specified.
- **Risk:** The failure is a firmware fault, not a circuit fault. If both enables are high, a 1.8 V or 3 V card gets 5 V. This depends on the DESIGN_INTENT assumption "only one source enabled at a time".
- **Fix:**
  - Implement a firmware or RTL interlock and document it.
  - Optionally add a hardware interlock, for example by deriving U4 EN from isoV1 AND NOT isoV0.

### U14U3-8: CHECK. The isoV0 state before FPGA configuration is not specified, and R29 10k only works if the I/O pull-up is off or weak.
- **Ref.Pin / Net:** isoV0: U1.G16 (bank EA, +2V5), R29 10k to GND, U3.3.
- **Evidence (spec):**
  - TPS22919 VIL ≤ 0.35 V and VIH ≥ 1.0 V (p4 §6.3).
  - The GateMate I/O pull-up RPU is 50 kΩ typ (DS1001 p161). Whether it is enabled before or during configuration is not stated in DS1001: **UNVERIFIED**.
- **Calculation:** If the 50k pull-up is active: 2.5 V × 10k / 60k = 0.42 V. That is above VIL 0.35 V and below VIH 1.0 V, so U3's state is undefined, and 5 V could partially reach J1 during configuration. If the I/O is high-Z or pulled down, U3 stays OFF (OK).
- **Fix:** Confirm the unconfigured I/O state with Cologne Chip. If needed, reduce R29 to 4.7k, which gives 0.21 V even with a 50k pull-up.

### U14U3-9: CHECK. No capacitor voltage rating or dielectric is specified for the U14 input/output caps or the ISO caps, and the location of the input cap at U14 cannot be verified.
- **Ref.Pin / Net:** C33, C64, C75 and C78 (4µ7, 0402) and C65 (22µ, 0805) on +5V. C71 (22µ, 0805) and the 4µ7 0402s on VDD_CORE. C38 and C63 (4µ7, 0402) on ISO.
- **Evidence (design):** The symbols carry only a value; there are no voltage, tolerance or dielectric fields. The R53/R54/R61/R64 tolerance is also unspecified, although the Vout calculation assumes 1 %.
- **Evidence (spec):**
  - SLUSEG9E p13 §8.2.2.3 asks for an X7R/X5R 4.7 µF input cap "as close as possible between VIN and GND" (Table 5-1).
  - TI's example uses 10 V X7R 0805 parts (Table 8-2).
  - A 4.7 µF 0402 6.3 V part at 5 V bias typically retains well under half its value. That figure is an assumption, because no capacitor datasheet is in the folder.
- **Fix:**
  - Specify ≥ 10 V X5R/X7R for the 5 V caps.
  - Use 1 % for the FB resistors.
  - Dedicate one input cap to U14 (ideally 0603/0805) and confirm its placement in layout.

### U14U3-10: NOTE. The U3 body diode can back-feed +5V from J1.2.
- **Ref.Pin / Net:** U3.6 / ISO / J1.2. The body diode runs OUT→IN to +5V (SLVSEN5B p12 diagram).
- **Evidence:** If a self-powered device on the J1 cable drives ISO while the board is unpowered, it back-powers +5V and every regulator on it. With a passive card socket (DESIGN_INTENT, ASSUMED) this cannot happen; the only stored charge is C38 + C63 = 9.4 µF.
- **Fix:** None needed for a passive card socket. Document that J1 VCC is an output only.

### U14U3-11: NOTE. ISO discharge relies on U4's ToDo feedback divider.
- **Ref.Pin / Net:** U3.5 QOD open, so VOUT floats when off (SLVSEN5B p14 Table 2). The only discharge paths on ISO are R34/R35 (ToDo) and U6 VCCB.
- **Evidence:** With 9.4 µF on ISO, the fall time on deactivation, or when switching from class A (5 V) to class B/C, depends on the undefined R34 + R35 value. For example, 100k gives τ ≈ 0.94 s.
- **Additional risk:** When U4 is enabled after U3 turns off, the 5 V left on ISO is above U4's setpoint. The card sees 5 V until the divider bleeds it down.
- **Fix:**
  - Do not tie QOD to OUT, because that loads U4 through 24 Ω whenever U3 is off (p5 RPD,QOD; p14 Table 2).
  - Define R34/R35 low enough for the required deactivation time, or add a separate FPGA-controlled discharge FET.
  - In firmware, wait for ISO to discharge before enabling another class.

### U14U3-12: NOTE. Class A (5 V) ISO supply level when powered from J5 through D2.
- **Ref.Pin / Net:** U3.1 = +5V. D2 (SS12): anode = J5 VBUS, cathode = +5V. J2 VBUS is tied directly to +5V.
- **Evidence:**
  - With power from J5 only: VBUS (min 4.75 V) − VF (≤ 0.50 V at 1 A, SS12_Vishay.pdf) − U3 RON drop (≤ 0.2 Ω × 60 mA ≈ 12 mV, SLVSEN5B p5) gives an ISO of about 4.2–4.7 V.
  - Typical ISO 7816 class A requires 4.5–5.5 V. That limit is not in `datasheets/` (UNVERIFIED), so this is graded against DESIGN_INTENT only.
- **Fix:** Accept it, or document that class A cards are guaranteed only with J2 power.

### U14U3-13: NOTE. U14 variant and BOM.
- **Evidence:**
  - SLUSEG9E p3 Device Comparison Table: TPS62A02ADRLR = 2 A, FPWM, pin 6 = PG, SOT-563. The pinout (p3 Fig 5-1 and Table 5-1: 1 GND, 2 SW, 3 VIN, 4 EN, 5 FB, 6 PG) matches the symbol and footprint.
  - FPWM means constant 2.4 MHz switching at light load. That gives no PSM ripple or overshoot (p8 §7.3.1) at a cost of lower light-load efficiency, which suits an FPGA core.
  - The MPN field is empty on U14, U3 and L3.
  - VIN abs max is 6.5 V and PG must not be pulled above 5.5 V (Table 5-1). +5V meets both, provided USB VBUS stays ≤ 5.5 V.
- **Fix:** Fill in the MPNs (TPS62A02ADRLR, TPS22919DCKR, DFE252012F-1R0M).

### Optional, not a finding
- C73 (4µ7, DNP) on PG_Core would add a delay of τ = R84 × C73 = 0.47 s with 100k, or 47 ms with 10k.
- GateMate states "No restrictions concerning order of voltage switch-on" (DS1001 p136). The VDD_CORE → +2V5/+1V8 sequencing through PG is therefore optional. Tying U9/U12 EN to +5V is a valid simplification if U14U3-1 and U14U3-2 are hard to fix.

---

## 4. Open questions for the designer
1. Is R76 meant to hold the FPGA in reset until VDD_CORE is good (the Olimex D1 function)? If so, a Schottky diode is needed, not 10k (U14U3-1). Was it intended that the FPGA reset button turns off +2V5/+1V8 and the RP2040?
2. Which core mode is intended: Speed (1.10 V, as fitted), Economy or Low power? Will A2/A4 builds use different fits? Make R61 and R64 mutually exclusive (U14U3-3 and U14U3-4).
3. What is the maximum VDD_CORE load current? It decides whether the DFE252012F-1R0M is adequate (U14U3-6) and whether TPS62A02A or TPS62A01A is the right choice.
4. Is the ISO source selection interlocked in RTL? What is the required ISO 7816 deactivation and fall time, and what are the intended R32/R34/R35 values (U14U3-7 and U14U3-11)?
5. Is J1 always a passive card socket, with no powered reader on the cable (U14U3-10)?
6. Can Cologne Chip confirm the GateMate I/O pull state before configuration (U14U3-8)?
7. Should class A cards be supported when powered only from J5 through D2 (U14U3-12)?
