# System power review — MillerV2 (Phase 2)

## 1. Header

- **Scope:** the board-level power system. That covers the +5V input (J2, J5, D2), all regulators (U14, U9, U12, U13, U4, U3), the PG/EN/reset chain, sequencing, back-feeding between domains, current budget and thermal.
  Per-pin items are taken from the Phase 1 reviews and cross-referenced by ID, not repeated: `components/MIC5219_LDOs.md` (LDO-n), `U14_U3_power.md` (U14U3-n), `U1_power.md`, `U7_RP2040.md`, `IC1_TUSB1106.md`, `U6_TXB0108.md`, `connectors.md` (USB-n), `clocks_discretes.md` (D2-n), `memories.md` (MEM-n), `leds_buttons.md` (LB-n).
- **Ground truth:** `review/netlist.xml` via `scripts/q.py`. Queries used: `net '^\+5V$'`, `ref D2 R84 R85 R76 R69 C79 C73 R78 C4 R1 R10 R57 R58 R67 R68 R70 R71 R32 R34 R35 R26 R29 R48 R55 R56 U6 U7 J3 J4 Q1 R49 R46 PWR_LED1/2 ...`.
- **Datasheets read (primary):**
  - `MIC5219.pdf` (DS20006021A): p.4 block diagrams (rendered), p.5 abs-max/operating, p.6 dropout/IGND/ILIMIT, p.7 EN, p.8 thermal, p.13 §4.0–4.3 and Table 4-1, p.17 Eq 4-14 (rendered), p.18 Fig 4-7/4-8 (rendered).
  - `TPS62A02A.pdf` (SLUSEG9E): p.4 abs-max/ROC, p.5 UVLO, soft-start, PG, p.9–10 §7.4.2 and Table 7-1.
  - `GateMate_DS1001.pdf` (Nov 2026): p.131 §2.10, p.136–139 §3.2, p.157 Table 4.1, p.158 Table 4.2 and Fig 4.1, p.159 Tables 4.3/4.4, p.160 Fig 4.2/4.3, p.161 Table 4.5, p.162 Table 4.7, p.163 Table 4.8.
  - `RP2040.pdf`: p.151 §2.9.6, p.592 (IIOVDD_MAX, RPU), p.598–600 §5.7 and Table 658.
  - `TUSB1106.pdf`: p.6 Tables 6/7, p.8 supply-pin table (rendered: idle and static currents are **µA**).
  - `LY68S3200SLT.pdf` p.4 (ICC1, ISB1). `ZD25WQ16C.pdf` p.78 (ICC). `ECS-TXO-3225MV.pdf` p.1 (6.0 mA). `TXB0108.pdf` p.5–7 (abs-max VCCB 6.5 V, ICC ≤ µA).
  - `TPS22919.pdf` p.4 (VIN abs-max 6 V, ROC 5.5 V), p.5. `SS12_Vishay.pdf` p.2 (VF 0.50 V at 1 A).
- **Not in `datasheets/`, so marked UNVERIFIED where used:** USB 2.0 and Type-C specs (VBUS range, 10 µF / 500 mA limits); the B5819W-TP actually ordered for D2 (D2-1); the LED datasheets (VF); L3; a TPS62A02A efficiency figure for 1.1 V (η is ASSUMED 85 %).

---

## 2. MIC5219 adjustable-output formula: independent verification

**Result: the Phase 1 claim is correct.** The datasheet equation has the ground-side resistor in the numerator, which is the inverse of the usual `Vref·(1 + Rtop/Rbot)`.

1. **Equation text.** `MIC5219.pdf` p.17 §4.9, EQUATION 4-14, checked on the rendered page:
   > V_OUT = 1.242V × (R2/R1 + 1)
   >
   > "This equation is correct due to the configuration of the bandgap reference. The bandgap voltage is relative to the output, as seen in the block diagram. Traditional regulators normally have the reference voltage relative to ground and have a different V_OUT equation."
2. **Figure.** `MIC5219.pdf` p.18 FIGURE 4-7 "Low-Noise Adjustable Voltage Regulator" (rendered): **R1 sits between OUT/VOUT and ADJ; R2 sits between ADJ and GND.** Fig 4-8 is the same, with 470 pF from ADJ to GND. p.18 also states: "R2 should not exceed 470 kΩ".
3. **Block diagram as a cross-check.** `MIC5219.pdf` p.4 "Ultra-Low Noise Adjustable Regulator" (rendered):
   - The "Bandgap Ref." block connects between the OUT node and the error amplifier's (−) input.
   - The (+) input connects to the R1/R2 junction (ADJ).
   - So the loop forces V(ADJ) = Vout − 1.242 V. The current in R1 (OUT→ADJ) is 1.242 V / R1, which also flows in R2, so V(ADJ) = 1.242·R2/R1.
   - That gives **Vout = 1.242·(1 + R2/R1)**. The figure and the equation agree.
4. **Resistor positions in this design (netlist):**

| Rail / reg | R1 (OUT → ADJ) | R2 (ADJ → GND) | Extra |
|---|---|---|---|
| +1V8 / U9 | **R57** (+1V8 ↔ Net-(U9-ADJ)) | **R58** (Net-(U9-ADJ) ↔ GND) | — |
| +2V5 / U12 | **R67** (+2V5 ↔ Net-(U12-ADJ)) | **R68** (Net-(U12-ADJ) ↔ GND) | — |
| +3V3 / U13 | **R70** (+3V3 ↔ Net-(U13-ADJ)) | **R71** (Net-(U13-ADJ) ↔ GND) | — |
| ISO / U4 | **R34** (ISO ↔ /FB_I) | **R35** (/FB_I ↔ GND) | **R32** (/FB_I ↔ isoV2 = U1.G18): a switched leg. When G18 drives 0 V it sits in parallel with R2 and raises Vout. Hi-Z leaves R2 = R35 alone. G18 driven to 2.5 V gives a third, higher Vout (LDO-10). |

- The LDO-1 value table checks out with this formula:
  - 100k/45.3k → 1.805 V.
  - 100k/102k → 2.509 V.
  - 100k/169k → 3.341 V.
  - 100k/143k → 3.018 V.
  - 100k/(143k‖64.9k) → 1.797 V.
- The LDO-1 hazard example also holds: "R57 = 44.9k, R58 = 100k" gives 4.01 V.
- **The rule to write on the schematic:** the resistor to GND is in the numerator.
- LDO-1 (all four dividers "ToDo") remains the top ERROR and is not repeated here.

---

## 3. Actual power-up / power-down sequence (from netlist + datasheets)

| Step | Event | Evidence |
|---|---|---|
| 0 | VBUS appears on J2 (direct to +5V) or J5 (through D2). +5V charges 40.9 µF of capacitance. | q.py net +5V |
| 1 | **U13 (+3V3) enables at once.** EN comes from R69 100k to +5V and C79 is DNP. Its loads are RP2040 VREG_VIN, USB_VDD and ADC_AVDD, and TUSB1106 VCC(5.0)/Vreg. | R69, C79 DNP |
| 1a | The RP2040 internal VREG makes DVDD. RUN is low: the R76 path goes to PG_Core, which is still low, and the RUN pull-up goes to IOVDD, which is 0 V. The TUSB1106 is in **disable mode** (VCC(I/O) = +2V5 absent): D+, D− and Vpu are Hi-Z (TUSB1106 p.6 Tables 6/7). The RP2040 permits any supply order (RP2040 p.151 §2.9.6). | |
| 2 | U14 starts at VIN > UVLO 2.4 V (EN tied to +5V). Soft-start takes 1 ms to VFB = 0.56 V (TPS62A02A p.5). PG is open-drain low until VFB ≥ 96 %, plus 10 µs (p.5). | U14.4 = +5V |
| 3 | PG releases. PG_Core rises through R84 100k. **U9 (+1V8) and U12 (+2V5) enable together** once VEN ≥ 2.0 V (MIC5219 p.7). That brings up VDD_CLK, every VDDIO bank, RP2040 IOVDD, the flash, the TXO, TUSB VCC(I/O) and TXB0108 VCCA. | R85 0R, U9.3/U12.3 |
| 4 | ~{RST_FPGA} rises through R84 + R76 charging C4 (100n to **GND**). That releases GateMate RST_N (POR_EN open, so POR is disabled) and RP2040 RUN. | C4.1 = GND (q.py) |
| Down | When +5V falls, U14 hits UVLO (2.3 V falling, p.5) and PG goes low (Table 7-1). U9 and U12 are disabled. U13 tracks +5V down in dropout. | |

The order is **3V3 → VDD_CORE → (1V8, 2V5 together) → reset release**. Steps 3 and 4 are not guaranteed: see SYS-PWR-1, -2 and -3.

**GateMate requirement.** DS1001 p.136 lists "No restrictions concerning order of voltage switch-on" as a **feature of the POR module** (§3.2.1). On this board POR_EN is open, so the POR is disabled and "Reset state depends only on the RST_N signal" (p.136). The only requirement stated for that case is §3.2.3, p.138: "RST_N must be connected to a logic or RC circuit to ensure a rising edge after stable power supply". DS1001 gives **no supply-order rule for POR-disabled operation**, so that point is UNVERIFIED (SYS-PWR-9). The actual order (core first, then VDD_CLK/VDDIO, then RST_N) is the conservative one.

---

## 4. Current budget

Conventions: **DS** = datasheet value, cited. **ASSUMED** = from DESIGN_INTENT, or an engineering estimate. **UNKNOWN** = no source. Temperature is TA = 40 °C (DESIGN_INTENT).
Input voltage cases:
- VIN,max = 5.25 V (J2 direct; USB VBUS max is UNVERIFIED, since the spec is not in the folder).
- VIN,min = 3.9 V (J5: VBUS 4.40 V minus VF 0.50 V, SS12 p.2; B5819W UNVERIFIED).
- LDO input current = Iout + IGND (MIC5219 p.6 Note 4).

### 4.1 Per-rail loads

| Rail (source) | Load | Typ | Max / bound | Source |
|---|---|---|---|---|
| **+3V3** (U13) | RP2040 VREG_VIN (= DVDD current, linear VREG) | 20 | 30 | Table 658 p.600 gives 9.4/14.7 mA in BOOTSEL and 10.9/16.6 mA in "Popcorn" at 48 MHz. dirtyJtag at 125 MHz is ASSUMED 20/30. |
| | RP2040 USB_VDD | 1.4 | 2.0 | DS Table 658 p.600 (BOOTSEL active) |
| | RP2040 ADC_AVDD | <1 | 1 | ASSUMED (not tabulated) |
| | TUSB1106 ICC (VCC(5.0) = Vreg in bypass) + Vpu pull-up | 6.2 | 8.2 | DS p.8: ICC 6/8 mA FS active; Vpu source 200 µA typ (note 4) |
| | **Subtotal** | **≈28** | **≈41** | |
| **+2V5** (U12) | RP2040 IOVDD | 1.2–5 | **50** | DS p.600 (1.2 mA BOOTSEL; 24.8/35.5 mA Popcorn); IIOVDD_MAX 50 mA p.592 |
| | U2 ZD25WQ16C (XIP read) | 3.2 | 7.0 | DS p.78 ICC2 at 86 MHz |
| | CR1 ECS-TXO-3225MV | — | 6.0 | DS p.1 |
| | TUSB1106 VCC(I/O) | 2.3 | 2.5 | DS p.8 |
| | TXB0108 VCCA | ~0 | <0.01 | DS p.6–7 (µA) |
| | Q1 base drive through R49 1.5k | 1.2 | 1.2 | calc (2.5 − 0.7)/1.5k (Q1-1) |
| | LEDs FPGA_LED1, CFG_FAIL1, CFG_DONE1, JTAG_LED1 (2k each); FPGA_RST2 only while reset is held | ~1 | 1.4 | calc ≤ (2.5 − 1.8)/2k each; LED VF UNKNOWN |
| | Pull-ups to +2V5 (R25, R30, R11, …) when their line is low | ~0.5 | 2 | calc 0.25 mA per 10k |
| | **FPGA VDDIO (all banks except WC) + VDD_CLK** | UNKNOWN | UNKNOWN | DS1001 gives no bank current. Static: IDD,max 158 µA per input at the transition point (Table 4.5 p.161). |
| | **J4.1 export to user board** | UNKNOWN | UNKNOWN | — |
| | **Subtotal (cited parts only)** | **≈14–19** | **≈70** | Headroom for the FPGA I/O and J4.1: see 4.3 |
| **+1V8** (U9) | U10 + U11 LY68S3200 (**shared CE#**, so both are active together, MEM-6) | 2×20 = 40 | 2×30 = 60 | DS p.4 ICC1 QPI at 100 MHz 20/30 mA (SPI at 33 MHz: 6/15 mA) |
| | R48 10k CS# pull-up | 0.18 | 0.18 | calc |
| | FPGA VDD_WC bank I/O | UNKNOWN | UNKNOWN | — |
| | J4.2 export | UNKNOWN | UNKNOWN | — |
| | **Subtotal (cited)** | **≈40** | **≈60** | |
| **VDD_CORE** (U14) | CCGM1A1 core leakage, speed mode | 19 (20 °C) | 170 (85 °C) | DS Table 4.2 p.158 |
| | PLLs (4 × 3 mW) | — | 11 | DS Table 4.7 p.162 |
| | SerDes (only if used) | — | 48 | DS Table 4.4 p.159 (1.10 V, 5 Gb/s) |
| | Dynamic (user design) | ASSUMED | 500 (DESIGN_INTENT); up to ≈1.8 A at 150 MHz/100 % | DS Fig 4.2 p.160 (≈2 W at 1.1 V) |
| **ISO** (U3 or U4) | Card VCC | 0 (no card) | 60 | ASSUMED (DESIGN_INTENT, ISO 7816 class A) |
| **+5V direct** | PWR_LED1 (R65 2k), PWR_LED2 (R83 2k via Q1) | ~3 | 3.2 | calc (5 − VF)/2k; VF UNKNOWN |
| | R84, R69 pull-ups and MIC5219 IGND at light load | <1 | ~1 | DS p.6 (IGND 0.35–0.9 mA at 50 mA) |

### 4.2 +5V / USB total (mA drawn from VBUS)

| Case | +3V3 | +2V5 | +1V8 | ISO | LEDs etc. | Core @ 1.1 V (η 85 % ASSUMED) | **Total** | vs 500 mA |
|---|---|---|---|---|---|---|---|---|
| A. Cited typical parts, light SoC (core 200 mA ASSUMED), no card, FPGA I/O 20 mA ASSUMED | 28 | 39 | 41 | 0 | 4 | 52 at 5.0 V / 66 at 3.9 V | **≈164 / 178** | OK |
| B. Cited max parts, core 500 mA (DESIGN_INTENT), card 60 mA, FPGA I/O 50 mA ASSUMED | 42 | 122 | 61 | 62 | 4 | 129 / 166 | **≈420 / 457** | OK, but little margin |
| C. DESIGN_INTENT rail assumptions (300 / 100 / 100 / 60 mA) + core 500 mA | 101 | 312 | 101 | 62 | 4 | 129 / 166 | **≈709 / 746** | **exceeds 500 mA** |

- **Inverse calculation:** VDD_CORE current available within 500 mA.
  - Case B rail loads leave 500 − 291 = 209 mA (at 5.0 V) for U14.
  - That is 209 mA × 5.0 V × 0.85 / 1.1 V = **0.81 A core** at 5.0 V.
  - On J5 at 3.9 V it is 0.63 A.
  - With case A rails (≈112 mA) the limit is ≈1.5 A at 5.0 V and ≈1.17 A at 3.9 V.
- Case C is not realisable anyway: U12 cannot supply 300 mA thermally (4.3, LDO-8).

### 4.3 LDO thermal and dropout, redone at the input extremes

- Formulas: PD = (VIN − VOUT)·IOUT + VIN·IGND (MIC5219 Eq 4-2 p.14), and IMAX(thermal) = (125 − 40) °C / θJA / (VIN − VOUT) (IGND ignored, ≈1–2 %).
- θJA = 220 °C/W on the minimum footprint, or 170 °C/W with 1 in² of 2 oz copper (p.13 Table 4-1).
- Dropout over temperature: 250 mV at 50 mA, 400 mV at 150 mA (p.6).

| Reg | VOUT | IMAX at 5.25 V (220 / 170 °C/W) | Cited load max | Headroom for UNKNOWN loads (min footprint) | TJ at case-B load, 5.25 V | Dropout check at 3.9 V |
|---|---|---|---|---|---|---|
| U12 | 2.5 | **140 / 182 mA** | ≈70 (excluding FPGA I/O and J4.1) | **≈70 mA** for FPGA VDDIO + J4.1 | 122 mA: PD ≈ 0.35 W → 40 + 0.35·220 = **117 °C** (≈8 °C margin) | 3.9 − 2.5 = 1.4 V ≫ 0.4 V, OK |
| U9 | 1.8 | **112 / 145 mA** | 60 | ≈50 mA for VDD_WC + J4.2 | 61 mA: 40 + 0.21·220 = 87 °C | 2.1 V, OK |
| U13 | 3.3 | 198 / 256 mA | 41 | ≈150 mA | 42 mA: 40 + 0.08·220 = 58 °C | 3.9 − 3.45 (max setpoint, LDO-1 table) = 0.45 V vs 0.25 V at 50 mA, **OK with 0.2 V margin** |
| U4 (ISO, B/C) | 3.0 / 1.8 | 172 / 112 mA (220 °C/W) | 60 | — | class C at 60 mA: 40 + 0.21·220 = 87 °C | class B 3.9 − 3.11 = 0.79 V, OK |
| U3 (ISO, A) | ≈VIN | — | 60 | — | RON 89 mΩ, negligible | **ISO = +5V ≈ 3.9 V on J5-only power (U14U3-12)** |

---

## 5. Back-feeding / cross-domain matrix

| Path | Condition | Result | Ref |
|---|---|---|---|
| +5V (R84 → R76) → ~{RST_FPGA} → U1.T15 / U7.26 → +2V5 | +2V5 off, PG high | Back-feeds tens of µA into the unpowered +2V5 rail. **That rail is clamped near VBE by Q1 B-E through R49 1.5k**, so it cannot rise; whether +2V5 can start depends on the undocumented RST_N clamp | **SYS-PWR-1** |
| +5V → ~{RST_FPGA} | +2V5 on | ≈3.0 V > VDDIO + 0.4 (DS1001 p.161) and ≈ RP2040 VPIN max | LDO-5, U1_power-5, U7_RP2040-3 → fixed by SYS-PWR-1 |
| J5 VBUS → D2 → +5V → J2 VBUS | J5 powered, J2 cable present | The board drives J2 host VBUS | **SYS-PWR-4** |
| J2 VBUS ↔ J5 VBUS | both connected | J5 host back-feeds J2 host if VBUS_J5 − VF > VBUS_J2 | **SYS-PWR-4** |
| +5V → D2 (reverse) → J5 VBUS | J2-only power | Only the D2 reverse leakage (B5819W IR UNVERIFIED) | NOTE |
| +3V3 (TUSB1106 Vreg) vs +2V5 (VCC(I/O)) | +3V3 up before +2V5 (step 1–3) | Disable mode: D±, Vpu Hi-Z; VP/VM/RCV "Hi-Z or driven LOW" (p.6 Table 6), which cannot back-power the WB bank. Power-up is OK. Power-down: both are in dropout from the same +5V, so VCC(I/O) ≤ Vreg holds | IC1-9 (agree) |
| RP2040 USB_VDD/VREG_VIN (+3V3) vs IOVDD (+2V5) | +3V3 first | Any order is allowed (RP2040 p.151 §2.9.6). RUN is held low (step 1a) | OK |
| RP2040 GPIO ↔ FPGA, flash, TXO, TUSB I/O | — | Same +2V5 rail on both sides, so no cross-domain path | OK |
| FPGA WC bank ↔ PSRAM | — | Same +1V8 rail | OK |
| TXB0108 VCCA = +2V5, VCCB = ISO | ISO = 1.8 V (class C) | VCCA > VCCB, out of spec | U6-1 (ERROR, Phase 1) |
| TXB0108 | ISO off, +2V5 on; or ISO held up by C38/C63 after +2V5 is gone | Per U6-7, safe; outputs Hi-Z | U6-7 |
| U3 OUT (5 V) ↔ U4 OUT on ISO | both enabled, or U4 enabled while C38/C63 still hold 5 V | 5 V on a 3 V/1.8 V card. /FB_I = 2.94 V on G18 (> VDDIO + 0.4) when U3 is on and isoV2 is Hi-Z | **SYS-PWR-10** |
| ISO (J1.2) → U3 body diode → +5V | Externally powered J1 equipment, board off | Back-powers the whole board | U14U3-10 / SYS-PWR-12 |
| J4.1 (+2V5), J4.2 (+1V8), J4 bank-EB I/O, J4.25 reset | Self-powered add-on board, MillerV2 off | Back-powers +2V5/+1V8 through LDO OUT (MIC5219 reverse behaviour unspecified) or through I/O clamps | **SYS-PWR-12** |
| J3.1 (+2V5 VTref), J3 IBEX_* lines | External JTAG probe powered, board off | Back-power through FPGA/RP2040 I/O clamps | SYS-PWR-12 |
| PG_Core (≤5 V) ↔ U14 PG | — | PG abs-max 6.5 V and pull-up ≤ VIN allowed (TPS62A02A p.4, p.9) | OK |

---

## 6. Findings

**SYS-PWR-1 — ERROR — U14.6 PG → R85 → PG_Core → U9.3 / U12.3 EN; R76 → ~{RST_FPGA} (U1.T15, U7.26)**
- **Problem (root cause of LDO-2/3/5, U14U3-1, U1_power-5, U7_RP2040-3/8):** the +1V8/+2V5 enable node is resistively tied (R76 10k) to the reset net. All of that net's pull-ups return to +2V5, which is the rail this enable is supposed to turn on.
  - Start-up is therefore not guaranteed.
  - Pressing FPGA_RST1, or driving J4.25 low, puts EN at 0.50 V, which is undefined (VENL 0.4 V / VENH 2.0 V, MIC5219 p.7).
  - The idle reset level is ≈3.0 V, above the 2.5 V domain limits.
- **New system observation:** while U12 is still off, anything back-fed into +2V5 (through the RST_N/VDD_CLK clamp) is shunted by R49 1.5k into the Q1 base-emitter junction (Q1.2 = GND). That holds +2V5 near 0.5–0.6 V.
  - If GateMate T15 clamps to VDD_CLK: ~{RST_FPGA} ≈ 0.6 + 0.6 ≈ 1.1–1.2 V, and PG_Core ≈ 1.2 + (5 − 1.2)·10k/110k ≈ **1.5 V**. That is below VENH min 2.0 V.
  - If it does not clamp (50k pull-up to ≈0.5 V): PG_Core ≈ 2.1 V before EN current, which is marginal.
  - Either way U12 enabling relies on the *typical* EN threshold, which DS20006021A does not specify.
- **Evidence (design):**
  - R84 100k: +5V → PG_Core. R85 0R: U14.6 → PG_Core. C73 DNP.
  - R76 10k: PG_Core → ~{RST_FPGA}.
  - ~{RST_FPGA} also carries: C4 100n → GND, R1 1k → FPGA_RST1 → GND, R45 2k + FPGA_RST2 LED → +2V5, R78 10k → +2V5 **DNP**, R10 100R → U7.26 RUN, J4.25, U1.T15.
  - R49 1.5k: +2V5 → Q1.1; Q1.2 = GND.
- **Evidence (spec):**
  - MIC5219 p.7: VENL ≤ 0.4 V (0.18 V over temperature), VENH ≥ 2.0 V, IENH up to 20/25 µA.
  - DS1001 p.136: RST_N has an internal pull-up and is in the VDD_CLK domain (p.131); p.161 Table 4.5: VIN ≤ VDDIO + 0.4 V, RPU 50 kΩ.
  - DS1001 §3.2.3 p.138: with POR disabled, RST_N needs "a rising edge after stable power supply".
  - TPS62A02A p.9–10: PG is open-drain and low when EN is low, in UVLO or in thermal shutdown.
- **Is R76 needed at all?** +2V5 exists only after PG goes high (step 3), so "PG low while +2V5 is up" happens only on a core fault or brownout (hiccup, thermal shutdown, UVLO). In normal start-up a plain RC on +2V5 already gives the required edge.
- **Fix (chosen):**
  1. Replace R76 with a small Schottky diode, **anode on ~{RST_FPGA}, cathode on PG_Core**. This is the Olimex Rev C arrangement (D1 1N5819 "Power-Good Reset", per U14U3-1).
     - PG low (start-up, core fault) pulls RST low to VOL + VF ≈ 0.1 + 0.3 V. That is below VIL min 0.31·2.5 = 0.775 V (Table 4.5).
     - The button and J4.25 can no longer pull PG_Core down.
     - 5 V can no longer reach the 2.5 V domain.
  2. Fit **R78 = 22k** (~{RST_FPGA} → +2V5) instead of the 10k in the BOM. Keep **C4 100n to GND**.
     - The effective pull-up is 22k ‖ 50k (T15) ‖ 50–80k (RUN, if kept) ≈ 11.7–15.3 kΩ, so τ ≈ 1.2–1.5 ms.
     - RST crosses the Schmitt VIH of 0.67·VDD_CLK about τ·ln(1/0.33) ≈ 1.3–1.7 ms after +2V5 is up, which is after VDD_CORE is stable (PG already high).
     - 22k rather than 10k keeps the PG sink current within the SYS-PWR-3 budget in the core-brownout case, where these pull-ups sink into PG through the diode.
     - With PG low, RST ≈ VOL + VF(≈0.18 mA) ≈ 0.35 V, below VIL 0.775 V.
     - This meets §3.2.3. It also gives the RP2040 its IOVDD and flash before RUN rises (U7_RP2040-9).
  3. R84: see SYS-PWR-3.
  4. Move RP2040 RUN off this net (U7_RP2040-2). That is independent of the power fix but removes the programmer brown-out on FPGA reset.
  - *Minimal-BOM alternative:* DNP R76 and fit R78 with the same RC. Everything works except the fast reset on a core brownout. **Do not** use the LDO-2 alternative "move C4 to GND": C4 is already on GND (q.py), so LDO-2's reasoning there is based on a wrong net.

**SYS-PWR-2 — WARNING — U13.3 EN (Net-(U13-EN)), R69 100k → +5V — +3V3 enable is not guaranteed when +5V comes through D2**
- **Problem:** LDO-12 rated this OK only at +5V = 5.0 V. At J5-only input voltage, worst-case IENH pulls VEN below VENH min.
  - With the SYS-PWR-4 fix (a diode on J2 as well), this applies to *every* power path.
- **Evidence (design):** R69 100k from +5V to U13.3. C79 4u7 is DNP, and nothing else is on the net.
- **Evidence (spec / calc):**
  - VENH ≥ 2.0 V; IENH 20 µA max at 25 °C, **25 µA over temperature** (MIC5219 p.7).
  - VEN = V(+5V) − 100k·IENH.
  - J5 at VBUS 4.75 V − VF ≈ 0.45 V = 4.30 V → VEN = **1.80 V** (25 µA) / 2.30 V (20 µA).
  - At VBUS 4.40 V (UNVERIFIED low-power port minimum) → 3.90 V → **1.40 V**.
  - Typical IENH (5 µA) gives 3.8 V, which works. This is a worst-case margin failure, not a typical one.
  - Bound: R69 ≤ (3.9 − 2.0)/25 µA = 76 kΩ.
- **Fix:** Replace R69 with 0 Ω (EN tied to IN is the datasheet's own recommendation: "connect EN to IN", p.13 §4.1, Fig 4-5), or with ≤ 47k if the C79 delay option should be kept. +3V3 has no sequencing requirement against the other rails (RP2040 p.151; TUSB disable mode, p.6).

**SYS-PWR-3 — WARNING — R84 (PG_Core pull-up) — Phase 1 recommendations disagree (LDO-4: 22–47k; U14U3-2: 10–22k); the value is settled here**
- **Evidence (design):** R84 100k is the only pull-up on PG_Core, which feeds 2 × MIC5219 EN (plus R76, removed by SYS-PWR-1).
- **Evidence (spec / calc):**
  - *Upper bound* (VEN ≥ 2.0 V at worst-case IENH, at minimum input): R84 ≤ (3.9 V − 2.0 V) / (2 × 25 µA) = **38 kΩ**. The present 100k fails at both 3.9 V and 5.0 V (5.0 − 100k·50 µA = 0 V).
  - *Lower bound:* when PG is low it must stay below VENL. That is 0.4 V at 25 °C but **0.18 V over temperature** (MIC5219 p.7, bold row). TPS62A02A specifies PG VOL ≤ 0.4 V only at IPG = 1 mA (p.5).
    - Assuming a resistive open-drain FET (≤ 400 Ω, an inference, not a datasheet value), VOL ≤ 0.18 V needs IPG ≤ 0.45 mA, so R84 ≥ 5.5 V / 0.45 mA ≈ **12.2 kΩ**.
    - U14U3-2's 10k gives 0.55 mA → ≈0.22 V (inferred) > 0.18 V. That is marginal, so it is not recommended.
- **Fix:** R84 = **22 kΩ**.
  - Worst-case VEN at 3.9 V is 3.9 − 22k·50 µA = 2.8 V.
  - IPG at 5.25 V is 0.24 mA through R84.
  - **Diode branch (SYS-PWR-1):** on a core brownout, PG goes low while +2V5 is still up. The reset-node pull-ups then also sink into PG through the Schottky: (2.5 − 0.3 − 0.1) V / (11.7–15.3 kΩ) ≈ 0.14–0.18 mA.
  - Total ≈ **0.38–0.42 mA ≤ 0.45 mA**, so the bound holds with R78 = 22k.
  - With R78 = 10k the total would be ≈0.52 mA, which breaks the bound. That is why SYS-PWR-1 specifies 22k.
  - If C73 is ever fitted, the delay is τ = 22k·4.7 µF ≈ 0.1 s.

**SYS-PWR-4 — WARNING — J2.A4/A9/B4/B9 (VBUS) hard-wired to +5V; J5 via D2 — back-feeding between ports and into hosts** (consolidates D2-2, IC1-3, USB-3)
- **Evidence (design):** net +5V contains J2 VBUS ×4 and D2.1 (K). D2.2 (A) = J5 VBUS ×4. There is no element in the J2 path.
- **Evidence (spec):**
  - D2 blocks only the J5 direction.
  - With J5-only power, ≈4.3 V appears on J2 VBUS. The Type-C/USB rule that a sink must not drive VBUS is UNVERIFIED (spec not in folder).
  - With both ports connected, the J5 host sources current into the J2 host's VBUS whenever VBUS_J5 − VF > VBUS_J2.
- **System coupling to other fixes:**
  - Putting a diode in the J2 path lowers +5V on *every* power path to VBUS − VF ≈ 3.9–4.8 V.
  - From then on, the J5-only margins become the design case: SYS-PWR-2 (U13 EN), SYS-PWR-3 (R84), U14U3-12 (class A ISO = +5V < 4.5 V), and the U13 dropout (0.2 V margin, 4.3).
  - An ideal-diode/OR controller avoids the drop.
- **Fix (chosen):** add an ideal-diode OR (or a second Schottky equal to D2) on J2 VBUS. If class A cards must work, use ideal diodes on both ports. Alternatively, if J2 is not meant to power the board, isolate J2 VBUS (0.1 µF, TUSB1106 Fig. 8) and use it only as VBUS-sense (IC1-5).

**SYS-PWR-5 — WARNING — +5V bulk and start-up charge vs USB attach limits; load step at PG release** (extends USB-2)
- **Evidence (design):**
  - On +5V: C33/C64/C75/C78 4u7, C65 22u, C36 100n = 40.9 µF, directly on J2 VBUS (q.py net +5V).
  - Downstream, charged during start-up:
    - +3V3: C80/C82 4u7 + 100n ≈ 9.5 µF. U13 has no delay (C79 DNP).
    - VDD_CORE: ≈102 µF (U14U3-5), through the 1 ms soft-start.
    - +2V5: 7 × 4u7 + ≈17 × 100n ≈ 34.6 µF. +1V8: ≈9.7 µF. These two are enabled together at PG.
- **Evidence (spec / calc):**
  - The USB 2.0 attach limit of 10 µF / 50 µC is UNVERIFIED (spec not in folder).
  - Charge taken on attach: 40.9 µF·5 V + 9.5 µF·3.3 V + 102 µF·1.1 V (into the buck input at ≈1/4 of that) + 34.6 µF·2.5 V + 9.7 µF·1.8 V ≈ 205 + 31 + 28 + 104 ≈ **370 µC**, which is more than 7× the 50 µC figure.
  - The MIC5219 adjustable part has no soft-start: start-up speed is set only by CBYP, which is absent (p.13 §4.5). The output current limit is **700 mA typ / 1000 mA max** at VOUT = 0 (p.6).
  - At PG release, U12 + U9 can therefore draw up to ≈1.4–2 A from +5V for ≈0.1 ms (34.6 µF·2.5 V / 0.7 A ≈ 0.12 ms).
  - Without host replenishment, 104 µC taken from 40.9 µF would sag +5V by up to 2.5 V. The real sag depends on the cable and host impedance (UNKNOWN), so it is CHECK.
  - A sag below ≈3.39 V (3.135 V + 250 mV dropout at ≤ 50 mA, p.6) briefly drops +3V3 below RP2040 USB_VDD min 3.135 V (RP2040 p.599 Table 655 per U7 review), while the RP2040 is already running.
- **Fix (chosen):** put a slew-controlled load switch (or hot-swap/inrush limiter) between the port OR-node and the +5V bulk. With SYS-PWR-4 this can be one ideal-diode + soft-start device. Keep ≤ 10 µF on the port side.
  - Optionally fit C73 (with R84 = 22k, τ ≈ 0.1 s) so +2V5/+1V8 start well after the attach transient.
  - Bench: scope +5V and +3V3 at hot-plug on a long cable.

**SYS-PWR-6 — CHECK (WARNING if DESIGN_INTENT loads are real) — total +5V vs 500 mA USB default**
- **Evidence (design):** J2 and J5 are Type-C sinks with Rd only. Nothing reads the CC advertisement (connectors.md), so only Default USB Power can be assumed. That is 500 mA for USB 2.0 (UNVERIFIED, spec not in folder).
- **Evidence (calc, §4.2):**
  - Datasheet-cited loads plus a 500 mA core give ≈420–460 mA (case B): it fits, but with only ≈16 % margin at 5.0 V and ≈9 % on J5 at 3.9 V.
  - The DESIGN_INTENT rail assumptions give ≈710–750 mA (case C): **it exceeds 500 mA**, and +2V5 = 300 mA is thermally impossible anyway (LDO-8).
  - Inverse: with case-B rails the core may draw at most ≈0.8 A at 5.0 V, or ≈0.63 A on J5 at 3.9 V.
- **Fix:** replace the DESIGN_INTENT placeholders with the real +2V5 I/O load and the real core load (synthesis power estimate). State the board limit as "core ≤ 0.6 A on USB 2.0 power". If more is needed, implement Type-C current detection (CC voltage sense) or require a 900 mA / 1.5 A source.

**SYS-PWR-7 — CHECK — U12 / U9 thermal headroom for loads no datasheet covers (FPGA VDDIO, VDD_WC, J4.1/J4.2 exports)** (reframes LDO-8/LDO-9)
- **Evidence (design):** U12 is a single SOT-23-5 feeding all 8 +2V5 banks, VDD_CLK, the RP2040 IOVDD, the flash, the TXO, TUSB VCC(I/O), TXB VCCA, LEDs, Q1, J3.1 and **J4.1** (user header). U9 feeds VDD_WC, 2 × PSRAM and **J4.2**.
- **Evidence (spec / calc, §4.3):**
  - At VIN 5.25 V and TA 40 °C, IMAX = 140 mA for U12 and 112 mA for U9 (220 °C/W).
  - Datasheet-cited loads already take ≈70 mA and ≈60 mA, which leaves **≈70 mA** for all FPGA +2V5 I/O switching plus anything on J4.1, and **≈50 mA** for WC bank I/O plus J4.2.
  - At the case-B load U12 runs at TJ ≈ 117 °C, an 8 °C margin.
  - Thermal shutdown would collapse +2V5, which is the FPGA I/O, VDD_CLK and the RP2040 IOVDD all at once.
- **Fix:** add ≥ 1 in² of copper on the U12/U9 OUT/GND pads (170 °C/W gives 182/145 mA). Specify the current limit for J4.1/J4.2 on the silkscreen or in the README. If the FPGA I/O load is not small, move +2V5 to a buck (a second TPS62A02A) or move the RP2040 IOVDD and flash to their own LDO.

**SYS-PWR-8 — CHECK — VDD_CORE ramp rate vs DS1001 Table 4.8 SRcore ≥ 1.8 V/ms (relevant only if the POR is enabled)**
- **Evidence (design):** U14 soft-start is fixed at **1 ms to VFB = 0.56 V** (TPS62A02A p.5), which is ≈1.03 V at the core. That is ≈1.0 V/ms, assuming a linear ramp. POR_EN is open (POR disabled).
- **Evidence (spec):** DS1001 p.163 Table 4.8 "Reset characteristics": SRcore 1.8–180 V/ms and SRIO 1.8–180 V/ms. Because the table belongs to the POR, it binds if POR_EN is tied high, as LDO-2's alternative fix proposes.
- **Fix:** keep POR disabled and use the SYS-PWR-1 RC/diode reset. Do **not** adopt the "tie POR_EN to VDD_WA" alternative unless Cologne Chip confirms the 1 V/ms ramp is acceptable. The +2V5 ramp (MIC5219 with no CBYP, current-limited into 34.6 µF at ≈0.1 ms) is ≈20 V/ms, inside SRIO.

**SYS-PWR-9 — CHECK — GateMate supply-order requirement with POR disabled is not documented**
- **Evidence (design):** the actual order is VDD_CORE (with VDD_PLL, VDD_SER, VDD_SER_PLL behind 1 Ω filters) first, then VDD_CLK + all VDDIO together (+2V5 and +1V8 share PG_Core), then RST_N.
- **Evidence (spec):**
  - "No restrictions concerning order of voltage switch-on" is listed as a POR-module feature (DS1001 p.136 §3.2.1).
  - For POR-disabled operation DS1001 states only the RST_N rising-edge requirement (§3.2.3 p.138).
  - Phase 1 (LDO-13, U14U3 "Optional") quoted the POR line as general; that is an over-reading.
- **Fix:** none needed for the current order, which is the conservative one. Ask Cologne Chip to confirm that there is no order or ramp requirement with POR_EN = 0.
  - Do **not** take U14U3's "tie U9/U12 EN to +5V" simplification. It would bring VDDIO up before the core, which is the undocumented case.

**SYS-PWR-10 — WARNING — ISO rail: two un-interlocked sources, no discharge, and translator supply ordering** (consolidates U14U3-7/8/11, LDO-10/11, U6-1)
- **Evidence (design):**
  - ISO = U3.6 (TPS22919, ON = isoV0/G16, R29 10k pull-down) + U4.5 (MIC5219, EN = isoV1/G17, R26 10k) + C38/C63 9.4 µF + U6.19 VCCB + J1.2 + R34.
  - U3.5 QOD is open.
- **Evidence (spec):**
  - TPS22919 OUT→IN body diode, with no reverse blocking (SLVSEN5B p.12).
  - MIC5219 gives no reverse or output-above-setpoint specification (searched DS20006021A).
  - TXB0108 requires VCCA ≤ VCCB (U6-1).
  - With U3 on and isoV2 Hi-Z, /FB_I = 5·R35/(R34 + R35) = 2.94 V (LDO-1 values) on G18, above VDDIO + 0.4 = 2.9 V (DS1001 p.161).
- **System view:** a single firmware state machine decides five things: card voltage, translator legality, FB-pin overvoltage, the discharge wait, and 5 V on a 1.8 V card.
  - During configuration the isoV0 state is undefined if the internal pull-up is active (U14U3-8: 0.42 V vs VIL 0.35 V).
- **Fix (chosen):**
  1. Hardware interlock: drive U4 EN from isoV1 AND NOT isoV0 (one gate).
  2. Change R29 to 4.7k.
  3. Add an FPGA-controlled discharge FET on ISO (QOD must stay open because it loads U4, U14U3-11).
  4. Drop class C, or put the translator on a VCCA ≤ VCCB-compatible part (U6-1/U6-2).
  5. Document isoV2 as open-drain only.

**SYS-PWR-11 — CHECK — no fuse, TVS/ESD or overvoltage protection on +5V; class A card gets raw VBUS**
- **Evidence (design):** there is no PTC, fuse, TVS or OVP part anywhere on +5V, J2 or J5 (parts.md). U3 passes +5V straight to J1.2 in class A.
- **Evidence (spec):** the lowest abs-max on +5V is **TPS22919 VIN/VOUT 6 V** (SLVSEN5B p.4), with ROC 5.5 V.
  - Next are TPS62A02A VIN/EN/PG at 6.5 V (p.4) and TXB0108 VCCB at 6.5 V (TXB0108 p.5, ISO in class A).
  - MIC5219 is rated to 20 V (p.5).
- **Risk:** a Type-C sink with Rd only never negotiates PD, so a compliant source stays at vSafe5V. Hot-plug ringing of the cable inductance into 40.9 µF of MLCC is not covered by any datasheet here (UNVERIFIED), and DESIGN_INTENT expects bench ESD on the USB connectors (USB-7).
  - Short circuits: a short on J1.2 in class A, or on any +5V net, is limited only by the host port. A J4.1/J4.2 short is limited by the MIC5219 current limit (≤ 1 A, p.6) and thermal shutdown, which is acceptable.
  - Reverse polarity is not possible with compliant USB-C cables. MIC5219 tolerates −20 V, but TPS62A02A tolerates only −0.3 V.
- **Fix:** add a USB ESD array (D±, VBUS) at each connector. A TVS alone cannot clamp below the 6 V TPS22919 abs-max with a ≥ 5.25 V standoff, so use an OVP-capable load switch if hard overvoltage protection is wanted. Optionally add a PTC or eFuse. The SYS-PWR-4/-5 ideal-diode or load-switch can provide OVP + soft-start + reverse blocking in one part.

**SYS-PWR-12 — CHECK — back-powering through external connectors while the board is off**
- **Evidence (design):**
  - J4.1 = +2V5 and J4.2 = +1V8 (regulator outputs exported); J4 carries bank-EB I/O and J4.25 ~{RST_FPGA}.
  - J3.1 = +2V5, plus IBEX_* lines to U1 and U7 GPIO.
  - J1.2 = ISO (to the U3 body diode → +5V, U14U3-10).
- **Evidence (spec):**
  - MIC5219 has no reverse-current specification. The PNP collector at OUT (p.4 block diagram) is inferred benign only if IN ≥ OUT.
  - GateMate VIN ≤ VDDIO + 0.4 V (p.161). RP2040 GPIO are "Fault Tolerant" (RP2040 pin table).
- **Fix:** document that J4.1/J4.2 are outputs only and that J3.1 is VTref sense only (the probe must not supply it). If self-powered add-ons are expected, add series resistance or a buffer, or a load switch on the J4 supply pins.

**SYS-PWR-13 — NOTE — PG chain closure**
- PG is undefined for VIN < 1.8 V (TPS62A02A Table 7-1 p.10). This is harmless: PG_Core ≤ +5V < 1.8 V < VENH, and MIC5219 VIN < 2.5 V (p.5).
- PG falls at 93.5 % (p.5), i.e. at 1.028 V for a 1.099 V core. That is below the speed-mode minimum of 1.05 V (DS1001 p.158), so there is a ≈20 mV band where the core is out of spec with no reset. This is acceptable for a lab board.
- PG pull-up to +5V is within the "any voltage up to recommended VIN" rule (p.9) and the 6.5 V abs-max.

**SYS-PWR-14 — NOTE — RP2040 USB on J5 when the board is powered from J2 only**
- The RP2040 USB_VDD is up whenever +5V exists. There is no VBUS_DET wiring to sense J5, so the firmware attaches its D+ pull-up whether or not the J5 host is powered (inferred from the netlist: no J5 VBUS net other than D2.A).
- With an unpowered J5 host this back-drives the host's D+ at ≈3.3 V through ≈1.5 kΩ. That is minor (same class as IC1-5).
- **Fix:** optional divider from J5 VBUS (D2 anode) to an RP2040 GPIO, if the firmware supports it.

---

## 7. Corrections to Phase 1 / Phase 0 inputs

1. `rails.md` VDD_CORE = 1.199 V is wrong because it counts R64, which is **DNP**. The correct value is **1.099 V** (speed mode), consistent with U14U3-3 and U1_power.
2. LDO-2 says "C4 returns to +2V5, not GND". The netlist has **C4.1 = GND** and C4.2 = ~{RST_FPGA}. The fix suggestion "move C4 to GND" is void.
3. LDO-12: "U13 enable OK" holds only for +5V ≥ 4.5 V. It fails worst-case on J5 power (SYS-PWR-2).
4. LDO-4 / U14U3-2 disagree on R84. **22k** satisfies both bounds (SYS-PWR-3). U14U3-2's 10k option risks VENL over temperature.
5. LDO-13 and U14U3 ("Optional, not a finding") treat DS1001's "no restrictions concerning order" as general. It is a POR feature, and the POR is disabled here (SYS-PWR-9).
6. LDO-8/9 thermal limits were computed at 5.0 V. At 5.25 V they are about 5 % lower (U12: 140 mA, U9: 112 mA).
7. LDO-1 formula claim: **confirmed** (section 2).

## 8. Open questions for the designer
1. Is J2 meant to power the board (SYS-PWR-4)? Must class A smart cards work on J5-only power (U14U3-12)?
2. What are the real VDD_CORE load (synthesis power report) and the +2V5 FPGA I/O load? They decide SYS-PWR-6/-7.
3. What may be connected to J4.1/J4.2/J3.1: unpowered peripherals only?
4. Is the R76 position meant as the Olimex PG-reset diode (SYS-PWR-1)?
5. Cologne Chip: is any supply order or ramp requirement in force with POR_EN = 0 (SYS-PWR-8/-9)?

## 9. Summary

| Severity | Count | IDs |
|---|---|---|
| ERROR | 1 | SYS-PWR-1 (plus LDO-1, still open, not re-counted) |
| WARNING | 5 | SYS-PWR-2, -3, -4, -5, -10 |
| CHECK | 6 | SYS-PWR-6, -7, -8, -9, -11, -12 |
| NOTE | 2 | SYS-PWR-13, -14 |
