# MIC5219_LDOs — U4, U9, U12, U13 (Microchip MIC5219YM5, SOT-23-5, adjustable)

## 1. Header

- Parts: U4 (ISO card VCC, class B/C), U9 (+1V8), U12 (+2V5), U13 (+3V3). Associated: R32/R34/R35, R57/R58, R67/R68, R70/R71 (ADJ dividers);
  R76/R84/R85/C73 (PG_Core enable net for U9+U12), R69/C79 (U13 EN), R26 (U4 EN pull-down); output caps on ISO/+1V8/+2V5/+3V3; input caps on +5V.
- Exact variant assumed: **MIC5219YM5** (no voltage code), i.e. **adjustable, SOT-23-5**, ordering code `MIC5219YM5-TR`, marking `LGAA`.
  - DS p.29 Product Identification: Voltage "<blank> = ADJ (SOT23, MSOP, TDFN Packages)"; example list "MIC5219YM5-TR Adjustable". `-TX` = reverse pin-1 tape orientation only (same part).
  - DS p.2 Package Types: "MIC5219YM5 SOT23-5 (M5) Adjustable Voltage": pin 1 IN, 2 GND, 3 EN, **4 ADJ**, 5 OUT (marking LGAA). The fixed `MIC5219-x.xYM5` has **BYP** on pin 4.
  - DS p.12 Table 3-1: SOT23-5 pin 4 = BYP for FIXED, ADJ for ADJ.
  - Symbol field MPN is empty in all four parts (pins/U*.md header "MPN: "). See finding LDO-14.
- Datasheet: `datasheets/MIC5219.pdf`, Microchip **DS20006021A** (Rev A, May 2018). Pages read: 1–8 (features, package types, block diagrams p.4,
  abs-max/operating ratings p.5, electrical characteristics p.5–7 incl. ENABLE input p.7, thermal p.8), p.12 (Table 3-1),
  p.13–18 (§4.1 enable, §4.2 Cin, §4.3 Cout/ESR, §4.4, §4.6 thermal Table 4-1, Eq 4-2, §4.7, §4.9 Eq 4-14 p.17, Fig 4-7/4-8 p.18), p.29 (ordering).
  Eq 4-14 and the p.4 adjustable block diagram were checked as rendered images, not only the pdftotext output.
- Cross-referenced: `GateMate_DS1001.pdf` (Nov 2026) p.136 §3.2.1 (RST_N has a Schmitt trigger and an internal pull-up; POR), p.161 Table 4.5 (GPIO: VIN ≤ VDDIO+0.4 V, RPU 50 kΩ, Schmitt VIH 0.61–0.67·VDDIO);
  `TPS62A02A.pdf` SLUSEG9E p.4 (PG abs-max 6.5 V, IPG ≤ 1 mA), p.5 (PG VOL ≤ 0.4 V at 1 mA), p.9 §7.4.2 (PG open drain, pull-up to any voltage ≤ VIN);
  `LY68S3200SLT.pdf` Rev 1.2 p.2 (abs-max VCC −0.5…2.3 V), p.4 (VCC 1.65–1.95 V). `pins/U7.md` (U7.26 = RUN).
- Key datasheet facts used:
  - Operating VIN 2.5–12 V and VEN 0 V…VIN (p.5).
  - VENL ≤ 0.4 V (0.18 V over temperature); VENH ≥ 2.0 V. **IENH 2/5/20 µA min/typ/max, 25 µA over temperature, at VEN ≥ 2.0 V** (p.7). EN open = shutdown (p.12).
  - **Vout = 1.242 V·(R2/R1 + 1)**, with R1 = OUT→ADJ and R2 = ADJ→GND (Eq 4-14 p.17; R1 is at OUT in the p.4 block diagram and Fig 4-7 p.18). The bandgap is referenced to OUT, so ADJ regulates to Vout − 1.242 V.
    **This is the inverse of the "usual" Vref·(1+Rtop/Rbot) formula.** Keep R2 ≤ 470 kΩ (p.18).
  - Output accuracy ±1 % at 25 °C, ±2 % over temperature (p.5).
  - Dropout max 250 mV at 50 mA, 400 mV at 150 mA, 600 mV at 500 mA (over temperature, p.6).
  - IGND max: 0.9 mA at 50 mA, 3.0 mA at 150 mA, 25 mA at 500 mA (p.6).
  - Cout ≥ 1 µF without CBYP. **"For applications <3V, the output capacitor should be increased to 22 µF minimum to reduce start-up overshoot."**
    **ESR "about 1 Ω or less … Ultra-low ESR capacitors could cause oscillation and/or under-damped transient response"** (p.13 §4.3).
  - "Designed for 150 mA to 200 mA output current applications" (p.13 §4.0).
  - θJA (SOT23-5) = 220 °C/W on the minimum footprint and 170 °C/W with 1 in² of 2 oz copper; TJ max 125 °C (p.8, p.13 Table 4-1).
  - PD = (VIN−VOUT)·IOUT + VIN·IGND (Eq 4-2 p.14).
  - Pass device is a PNP: emitter at IN, collector at OUT (block diagram p.4).
  - **No reverse-current or output-above-setpoint specification exists anywhere in DS20006021A.** "Reversed-battery protection" (p.1) refers to negative VIN only. No abs-max is given for the ADJ or OUT pins.

## 2. Pin tables

### U4 (ISO card VCC)
| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | IN | +5V | OK | 5 V is within the 2.5–12 V operating range (p.5). Bulk on +5V: C33/C64/C75/C78 4u7, C65 22u, C36 100n, which meets §4.2 p.13 (1 µF is required only if >10 in from the filter cap). Symbol pin 1 = IN (p.2, Table 3-1 p.12). PCB pad present, net matches. |
| 2 | GND | GND | OK | p.2 / p.12. Pad present. |
| 3 | EN | isoV1 (U1.G17, bank EA = +2V5; R26 10k to GND) | OK / NOTE | R26 holds EN low (= shutdown, p.12) while the FPGA is unconfigured (G17 defaults to "disabled, high-z" per the gatemate pin list). Driven high, it is a 2.5 V CMOS output against VENH ≥ 2.0 V (p.7), a 0.5 V margin. GateMate VOH is not given in DS1001 Table 4.5 → VOH is UNVERIFIED. Load is 250 µA (R26) + ≤25 µA (IENH). If VDD_EA is ever lowered to 1.8 V, EN fails. |
| 4 | ADJ | /FB_I (R34 to ISO, R35 to GND, R32 to isoV2/U1.G18) | **ERROR** | R32/R34/R35 are all "ToDo", so Vout is undefined (LDO-1). Required values and isoV2 logic: LDO-1, LDO-10. Pin 4 = ADJ only on the adjustable part (p.2, p.12). |
| 5 | OUT | ISO (C38 4u7, C63 4u7, U3.6 TPS22919 OUT, U6.19 TXB0108 VCCB, J1.2, R34) | WARNING / CHECK | 9.4 µF of MLCC is below the 22 µF required for Vout < 3 V in 1.8 V class C mode, and the ESR is too low (p.13 §4.3): LDO-6, LDO-7. The OUT net is shared with the U3 load switch: reverse/back-drive is not specified (LDO-11). |

### U9 (+1V8)
| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | IN | +5V | OK | As U4.1. |
| 2 | GND | GND | OK | p.2 / p.12. |
| 3 | EN | PG_Core (R84 100k to +5V, R85 0R to U14.PG, R76 10k to ~{RST_FPGA}, C73 4u7 DNP; shared with U12.3) | **ERROR** | The EN level is undefined at power-up and during reset because R76 ties it to ~{RST_FPGA}. R84 is too weak for 2 × IENH worst case. See LDO-2, LDO-3, LDO-4. |
| 4 | ADJ | Net-(U9-ADJ) (R57 to +1V8, R58 to GND) | **ERROR** | R57/R58 are "ToDo", so Vout is undefined (LDO-1). |
| 5 | OUT | +1V8 (C35 4u7, C70 4u7, C34/C68/C69 100n; U1 VDD_WC, U10/U11 PSRAM VCC, J4.2) | WARNING / CHECK | 9.7 µF is below 22 µF for <3 V (p.13), and ESR is too low (LDO-6, LDO-7). The thermal limit is about 117 mA at 40 °C (LDO-9). |

### U12 (+2V5)
| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | IN | +5V | OK | As U4.1. |
| 2 | GND | GND | OK | p.2 / p.12. |
| 3 | EN | PG_Core (shared with U9.3) | **ERROR** | As U9.3 (LDO-2/3/4). This is self-referential: ~{RST_FPGA} loads PG_Core through R76, and the parts on ~{RST_FPGA} (U1 RST_N pull-up to VDD_CLK, U7 RUN) are powered by +2V5, which U12 itself generates. |
| 4 | ADJ | Net-(U12-ADJ) (R67 to +2V5, R68 to GND) | **ERROR** | R67/R68 are "ToDo" (LDO-1). |
| 5 | OUT | +2V5 (7 × 4u7: C24, C26, C30, C31, C62, C67, C77, plus ≈17 × 100n; all FPGA VDDIO incl. VDD_CLK, RP2040 IOVDD, flash, TXO, LEDs, TXB0108 VCCA) | CHECK / WARNING | The thermal limit is about 148 mA (minimum footprint) or about 194 mA (1 in² Cu) against an ASSUMED 300 mA (LDO-8). 32.9 µF nominal meets 22 µF only before DC-bias derating (LDO-6). ESR is too low (LDO-7). |

### U13 (+3V3)
| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | IN | +5V | OK | As U4.1. Headroom is 1.7 V, well above the 400 mV dropout at 150 mA (p.6). |
| 2 | GND | GND | OK | p.2 / p.12. |
| 3 | EN | Net-(U13-EN) (R69 100k to +5V, C79 4u7 DNP) | OK / NOTE | VEN ≥ 5 V − 100 kΩ·25 µA = 2.5 V, which is ≥ VENH 2.0 V (p.7) even at the worst-case IENH, with 0.5 V margin. VEN ≤ VIN (p.5) is met. C79 is DNP, so there is no delay; fitting it would give τ ≈ 0.47 s. |
| 4 | ADJ | Net-(U13-ADJ) (R70 to +3V3, R71 to GND) | **ERROR** | R70/R71 are "ToDo" (LDO-1). |
| 5 | OUT | +3V3 (C80 4u7, C82 4u7, C45 100n; U7 VREG_VIN/ADC_AVDD/USB_VDD, IC1 VREG/VCC) | OK / WARNING | 9.5 µF is ≥ 1 µF, which is enough for Vout ≥ 3 V (p.13). ESR is too low (LDO-7). Thermal is fine at the ASSUMED 100 mA (LDO-9). |

Footprint (all four): `Package_TO_SOT_SMD:SOT-23-5`, pads 1–5, no exposed pad. Symbol pin numbers equal footprint pad numbers, and every pad is present with a matching PCB net (pins/U4/U9/U12/U13.md). The datasheet land pattern (p.20) is drawing-only and was not dimension-checked; layout is out of scope.

## 3. Findings

**LDO-1 — ERROR — U4.4, U9.4, U12.4, U13.4 — all four ADJ dividers are undefined ("ToDo")**
- Evidence (design): R32/R34/R35 (/FB_I, ISO, isoV2), R57/R58 (+1V8), R67/R68 (+2V5), R70/R71 (+3V3) all have value `ToDo` (q.py ref).
- Evidence (spec): Vout = 1.242·(R2/R1 + 1), R1 = OUT→ADJ, R2 = ADJ→GND (Eq 4-14 p.17, Fig 4-7 p.18).
- **Hazard:** using the conventional formula Vout = Vref·(1 + Rtop/Rbot) inverts the ratio. Example: 1.8 V "designed" as R57 = 44.9k, R58 = 100k gives 1.242·(1 + 100/44.9) = **4.01 V**. That destroys the PSRAM (abs-max 2.3 V, LY68S3200 p.2) and the FPGA banks (VDDIO max 2.7 V, DS1001 Table 4.5).
- If R2 is missing (open), ADJ is no longer referenced and Vout rises toward VIN − dropout ≈ 4.5–5 V, with the same consequence.
- Required values (E96, 1 %; all R2 ≤ 470k per p.18). Tolerance = ±2 % reference over temperature (p.5) + 2 %·R2/(R1+R2) for the resistor ratio:

| Rail | R1 (OUT→ADJ) | R2 (ADJ→GND) | Vout nom | Vout min…max | Requirement |
|---|---|---|---|---|---|
| +1V8 (U9) | R57 = 100k | R58 = 45.3k | 1.805 V | 1.757…1.852 V | PSRAM 1.65–1.95 V (LY p.4) ✓ |
| +2V5 (U12) | R67 = 100k | R68 = 102k | 2.509 V | 2.433…2.584 V | VDDIO ≤ 2.7 V (DS1001 T4.5) ✓ |
| +3V3 (U13) | R70 = 100k | R71 = **169k** | 3.341 V | 3.232…3.450 V | RP2040 USB_VDD 3.135–3.63 V, VREG_VIN 1.62–3.63 V (RP2040.pdf p.599 Table 655); TUSB1106 VCCreg(3.3) regulator-bypass 3.0–3.6 V (TUSB1106.pdf p.7) ✓. (165k → 3.184…3.398 V, only 49 mV above the USB_VDD minimum.) |
| ISO class B, isoV2 Hi-Z (U4) | R34 = 100k | R35 = 143k | 3.018 V | 2.922…3.114 V | 3 V class (DESIGN_INTENT; ISO 7816-3 limits UNVERIFIED – standard not in datasheets/) |
| ISO class C, isoV2 = 0 V (U4) | R34 = 100k | R35‖R32 = 143k‖64.9k = 44.64k | 1.797 V | 1.749…1.844 V (+ VOL of G18) | 1.8 V class |

- Fix: populate the values above, or equivalent values from Eq 4-14. Add the formula as a schematic note.

**LDO-2 — ERROR — U9.3 / U12.3 (PG_Core) — start-up is not guaranteed: R76 couples EN to ~{RST_FPGA}, whose loads are powered by the rail U12 generates**
- Evidence (design):
  - PG_Core = R84 100k to +5V; R85 0R to U14.6 (PG, open drain); **R76 10k to ~{RST_FPGA}**; C73 DNP.
  - ~{RST_FPGA} = U1.T15 (RST_N, internal pull-up to VDD_CLK = **+2V5**); U7.26 (**RUN**, RP2040 IOVDD = **+2V5**) via R10 100R; R1 1k + FPGA_RST1 button to GND; C4 100n to +2V5; R45 2k + FPGA_RST2 LED to +2V5; J4.25.
- Evidence (spec / calculation):
  - Before U12 is on, +2V5 = 0 V. The U1 RST_N pull-up (RPU 50 kΩ, DS1001 Table 4.5 p.161) then returns to 0 V. The ESD clamps of T15 and U7.26 to the unpowered +2V5 rail clamp at about 0.5–0.6 V.
  - Resistive only (R84 to 5 V, R76 + 50 k to 0 V): PG_Core = 5·60/160 = 1.875 V. Minus 2 × IENH (typ 5 µA) through Rth = 37.5 k, that is ≈ 1.5 V.
  - With the clamp holding ~{RST_FPGA} at ≈ 0.6 V: PG_Core ≈ (5/100k + 0.6/10k)/(1/100k + 1/10k) ≈ 1.0 V.
  - Both values are **below VENH min 2.0 V and above VENL max 0.4 V** (MIC5219 p.7). The EN state is undefined.
  - If U12 does not enable, +2V5 never rises: a deadlock. Start-up would then depend on unspecified leakage back-powering of +2V5 through the clamps (≈ 40 µA).
- Fix (preferred): replace R76 with a Schottky diode, anode at ~{RST_FPGA} and cathode at PG_Core.
  - While PG is low it pulls RST_N low; it never back-feeds 5 V; and the reset button no longer touches PG_Core.
  - The VIL margin is tight: PG VOL 0.4 V (TPS62A02A p.5) + Schottky VF ≈ 0.3 V ≈ 0.7 V, against Schmitt VIL min 0.31·2.5 = 0.775 V (DS1001 Table 4.5). Choose a low-VF diode.
- Alternative: DNP R76 **and** provide a reset source.
  - POR_EN (U1 ball U1) is **unconnected**. Its internal pull-down disables the POR, so "reset state depends only on the RST_N signal" (DS1001 p.136).
  - Without the POR, RST_N needs logic or an RC that guarantees a rising edge (DS1001 §3.2.2, p.137).
  - C4 returns to +2V5, not GND, so it gives no delayed rising edge.
  - So: tie POR_EN to VDD_WA (U1 review), or move C4 to GND.

**LDO-3 — ERROR — U9.3 / U12.3 — asserting FPGA reset switches +1V8 and +2V5 off, or leaves them undefined**
- Evidence (design): FPGA_RST1 (via R1 1k) pulls ~{RST_FPGA} to GND, and so can J4.25. R76 10k connects that node to PG_Core, which has R84 100k to +5V.
- Evidence (calculation):
  - PG_Core = 5 V·(10k + 1k)/(100k + 10k + 1k) = 0.495 V. That is above VENL max 0.4 V and below VENH 2.0 V (p.7): undefined, and in practice likely shutdown.
  - Pressing reset can therefore drop +2V5, which powers the FPGA VDDIO/VDD_CLK, RP2040 IOVDD, the flash and the oscillator, and +1V8.
  - After release the circuit returns to the LDO-2 condition, so recovery is not guaranteed.
- Fix: same as LDO-2 (remove R76 or replace it with a diode).

**LDO-4 — WARNING — U9.3 / U12.3 — R84 100k cannot guarantee VENH for two EN pins at worst-case IENH**
- Evidence (design): R84 100k from +5V is the only pull-up feeding the two EN pins (U9.3, U12.3); R76 additionally leaks into ~{RST_FPGA}.
- Evidence (spec): IENH max is 20 µA at 25 °C and 25 µA over temperature, per pin, at VEN ≥ 2.0 V (p.7). VEN ≥ 2.0 V requires R84 ≤ (5 − 2)/(2·20 µA) = 75 k, or ≤ 60 k over temperature.
  With R76 present and +2V5 up, the steady state at worst-case IENH (50 µA) is PG_Core ≈ 1.56 V, i.e. off. At typical IENH it is 3.06 V.
- Fix: R84 = 22k–47k. With 47k, PG sinks 106 µA, which is ≤ the IPG 1 mA rating (TPS62A02A p.4). The 5 V pull-up is allowed for both PG (p.9 §7.4.2, abs-max 6.5 V) and EN (VEN ≤ VIN, MIC5219 p.5).

**LDO-5 — WARNING — ~{RST_FPGA} (U1.T15, U7.26) — 5 V is back-fed into 2.5 V-domain pins through R84 + R76**
- Evidence (design): +5V reaches ~{RST_FPGA} through R84 100k + R76 10k.
- Evidence (calculation): solving PG_Core and ~{RST_FPGA} with the 50 k RST_N pull-up to 2.5 V and typical IENH gives ~{RST_FPGA} ≈ 2.97 V. That exceeds VIN max = VDDIO + 0.4 = 2.9 V (DS1001 Table 4.5 p.161). The U7 RUN pin abs-max belongs to the U7 review.
- Fix: same as LDO-2.

**LDO-6 — WARNING — U9.5 (+1V8), U4.5 (ISO in 1.8 V mode) — output capacitance is below the 22 µF required for Vout < 3 V; +2V5 is CHECK**
- Evidence (design):
  - +1V8: C35 + C70 = 2 × 4u7 0402, plus 3 × 100n, total ≈ 9.7 µF nominal.
  - ISO: C38 + C63 = 2 × 4u7 0402, total 9.4 µF. In class B (3.0 V) that is just at the boundary; in class C (1.8 V) it is below.
  - +2V5: 7 × 4u7 0402 = 32.9 µF nominal plus about 1.7 µF of 100n.
- Evidence (spec): "For applications <3V, the output capacitor should be increased to 22 µF minimum to reduce start-up overshoot" (p.13 §4.3).
  The overshoot amplitude is not specified. +1V8 feeds the PSRAM, abs-max 2.3 V (LY68S3200 p.2), only 0.5 V above nominal.
  For +2V5, 0402 4.7 µF MLCCs lose a large fraction of capacitance at 2.5 V DC bias. MPN and voltage rating are not given, so +2V5 is CHECK.
- Fix: add 22 µF (0805, ≥6.3 V) at U9 OUT and at U4 OUT/ISO. Confirm the +2V5 effective capacitance at 2.5 V from the MLCC DC-bias curve.

**LDO-7 — WARNING — U4.5, U9.5, U12.5, U13.5 — all output capacitors are MLCC (ultra-low ESR), which the datasheet warns against**
- Evidence (design): every capacitor on ISO/+1V8/+2V5/+3V3 is a 0402 MLCC (`Capacitor_SMD:C_0402_1005Metric`). No tantalum or aluminium capacitor and no series R.
- Evidence (spec): ESR should be "about 1 Ω or less … Ultra-low ESR capacitors could cause oscillation and/or under-damped transient response. Most tantalum or aluminum electrolytic capacitors are adequate" (p.13 §4.3). Every application figure (p.3, p.17–18) shows tantalum or polarised Cout.
- Fix: add one tantalum or polymer capacitor (e.g. 10–22 µF, ESR 0.3–1 Ω) per rail at the regulator output. That also covers LDO-6. Alternatively, use a 0.5–1 Ω series resistor with the bulk MLCC.
  If the designer keeps all-ceramic, verify stability on the bench with a load-step test. The datasheet gives no ceramic-stability guarantee.

**LDO-8 — CHECK (ERROR if the ASSUMED load holds) — U12 — thermal: +2V5 at 300 mA exceeds the SOT-23-5 dissipation limit**
- Evidence (design): U12 alone supplies all FPGA VDDIO banks + VDD_CLK, RP2040 IOVDD, the ZD25WQ16C flash, the TXO CR1, LEDs and TXB0108 VCCA. DESIGN_INTENT ASSUMES ≤ 300 mA.
- Evidence (spec):
  - PD = (5 − 2.5)·0.3 + 5·IGND. IGND ≈ 12 mA, interpolated between 3 mA at 150 mA and 25 mA at 500 mA (p.6). PD ≈ 0.81 W.
  - TJ = 40 °C + 0.81·220 = **219 °C** (minimum footprint) or 40 + 0.81·170 = 178 °C (1 in² Cu). Both are far above TJ max 125 °C (p.8): **thermal shutdown**.
  - Maximum continuous current at TA = 40 °C is (125 − 40)/θJA = 386 / 500 mW, which gives ≈ **148 mA** (220 °C/W) or ≈ **194 mA** (170 °C/W).
  - Datasheet: "designed for 150 mA to 200 mA output current applications" (p.13).
- Fix: measure or estimate the real +2V5 load. If it is above about 120 mA, replace U12 with a buck (e.g. a second TPS62A02A), use a pre-regulated input, or use a larger-package LDO. Alternatively split the load (RP2040 IOVDD/flash on a separate LDO).

**LDO-9 — CHECK — U9 / U13 / U4 — thermal at the ASSUMED loads (TA = 40 °C, Eq 4-2, θJA 220 / 170 °C/W)**
- U9 +1V8 at 100 mA: PD = 3.2·0.1 + 5·~2 mA = 0.33 W. TJ = 113 °C (min footprint) / 96 °C (1 in² Cu). That is only 12 °C margin at the minimum footprint. Limit ≈ 117 / 153 mA. CHECK the PSRAM + VDD_WC load.
- U13 +3V3 at 100 mA: PD = 0.18 W, TJ = 80 °C. OK.
- U4 ISO class C at 60 mA: PD ≈ 0.20 W, TJ ≈ 83 °C. Class B: 0.125 W, 68 °C. OK.

**LDO-10 — CHECK — U4.4 /FB_I — isoV2 polarity: class B (3 V) requires isoV2 = Hi-Z; driving it high gives 3.52 V**
- Evidence (design): R32 connects /FB_I to U1.G18 (isoV2, bank EA, 2.5 V).
- Evidence (calculation by KCL with the LDO-1 values): ADJ = Vout − 1.242 V, and 1.242/R34 = Vadj/R35 + (Vadj − VisoV2)/R32.
  - isoV2 Hi-Z → 3.018 V.
  - isoV2 = 0 V → 1.797 V.
  - **isoV2 = 2.5 V → Vadj = 2.274 V, Vout = 3.516 V**, above a 3.3 V class-B maximum.
  - An enabled 50 k FPGA pull-up on G18 also shifts Vout upward.
  - Alternatively both states can be driven: R32 = 1.083·R35 and R35 = 0.864·R34. That makes Vout depend on the unspecified FPGA VOH, so it is not recommended.
- Fix: confirm the intended logic. Firmware must use isoV2 as open-drain (0 = 1.8 V, Z = 3.0 V) with no pull-up. Document this in the .ccf and the schematic.

**LDO-11 — CHECK — U4.5 / U3.6 on net ISO — two sources on one rail; reverse behaviour UNVERIFIED (datasheet silent)**
- Evidence (design): ISO = U4.5 (MIC5219 OUT) + U3.6 (TPS22919 OUT, 5 V class A) + C38/C63 + U6.19 (TXB0108 VCCB) + J1.2. Both U3 and U4 have IN = +5V.
- Evidence (spec):
  - DS20006021A specifies no reverse current, no output-forced-above-setpoint behaviour, and no OUT/ADJ abs-max (searched; only "reversed-battery protection" p.1, which concerns VIN < 0) → **UNVERIFIED – datasheet silent**.
  - Inference from the p.4 block diagram (PNP, emitter at IN, collector at OUT): because U3 OUT ≤ its IN = the same +5V net as U4 IN, U4 OUT never exceeds U4 IN in steady state. The PNP collector-base junction is not forward-biased, so no large reverse path is expected.
  - If both U3 and U4 are enabled, U4 sees its output above setpoint, its error amplifier saturates and the pass device turns off. That is benign by inference, but not specified.
  - With U3 on (ISO = 5 V), U4 off and isoV2 Hi-Z, /FB_I = 5·143/243 = **2.94 V**. It appears on G18 through R32, which is above VDDIO + 0.4 = 2.9 V (DS1001 Table 4.5). With isoV2 driven low, /FB_I = 1.54 V, which is fine.
- Fix: firmware interlock so isoV0 and isoV1 are never high together, and isoV2 is driven low whenever U3 is on. Confirm the intent with the designer.
  Optionally replace U4 with a regulator that has specified reverse-current blocking, or add an ideal-diode/switch on U4 OUT, if a hot hand-over between sources is ever wanted.

**LDO-12 — NOTE — U13.3 / U4.3 — enable levels OK**
- U13: worst-case VEN = 5 − 100 k·25 µA = 2.5 V ≥ 2.0 V (p.7). C79 DNP means no soft delay.
- U4: isoV1 at 2.5 V gives 0.5 V margin over VENH 2.0 V. VOH under 275 µA load is UNVERIFIED (not in DS1001 Table 4.5).

**LDO-13 — NOTE — power sequencing**
- +3V3 (U13, RP2040 VREG_VIN → DVDD, USB_VDD) comes up immediately. +2V5 (RP2040 IOVDD) and +1V8 come up only after VDD_CORE PG (U14).
- Consequences: the RP2040 core runs before its IOVDD; the FPGA VDD_CLK/VDDIO come after VDD_CORE. DS1001 §3.2.1 ("no restrictions concerning order of voltage switch-on") applies only when the POR is enabled, and POR_EN is unconnected (= disabled) on this board, so RST_N must be held low until all rails are good (see LDO-2 fix).
- RP2040 IOVDD/DVDD ordering belongs to the U7 review.

**LDO-14 — CHECK — all — MPN field empty; the fixed-voltage variant would be wrong**
- Evidence (design): the MPN field is blank in pins/U4/U9/U12/U13.md.
- Evidence (spec): a fixed `MIC5219-x.xYM5` has BYP on pin 4 (p.2, Table 3-1 p.12). The divider would then load the reference-bypass node and the output voltage would be the fixed one.
- Fix: set MPN = `MIC5219YM5-TR` (adjustable, marking LGAA, p.29) on all four parts.

**LDO-15 — NOTE — dropout / input**
- Worst-case input is J5 VBUS through D2 (SS12) to about 4.4 V. That is above Vout + dropout for every rail: 3.3 V + 0.4 V (150 mA, p.6) = 3.7 V.
- Input capacitance on +5V (4 × 4u7 + 22u + 100n) satisfies §4.2 p.13.
- No CBYP is fitted. It is optional (Fig 4-8 p.18) and would require Cout ≥ 2.2 µF.

## 4. Open questions for the designer
1. What are the intended Vout values? Please confirm +1V8/+2V5/+3V3 and ISO class B = 3.0 V / class C = 1.8 V, and adopt the Eq 4-14 values in LDO-1.
2. What is R76 for (PG_Core → ~{RST_FPGA})? Holding the FPGA in reset until VDD_CORE is good, or something else? It currently makes the +2V5/+1V8 enable depend on the reset button and on +2V5 itself (LDO-2/3).
3. Is the reset button meant to reset the RP2040 too? U7.26 = RUN is on ~{RST_FPGA} through R10.
4. What are the real load currents on +2V5 (all FPGA banks + RP2040 IOVDD + flash + TXO + LEDs) and on +1V8 (2 × PSRAM + VDD_WC)? U12 is limited to about 150 mA at 40 °C.
5. What is the isoV2 drive mode (open-drain vs push-pull) and the class mapping? Is there an interlock between isoV0 (U3) and isoV1 (U4)?
6. What capacitor MPNs, dielectric and voltage ratings are used for the 4u7 0402 parts (DC-bias derating, ESR)? Is a tantalum or polymer bulk cap acceptable per rail?
