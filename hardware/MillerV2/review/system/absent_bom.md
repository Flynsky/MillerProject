# Phase 2: system review of absent things and BOM consistency

**Scope.** This is a cross-cutting review that runs after the per-component Phase 1 files (`components/*.md`). It covers:
- (1) Things the per-pin review cannot see: missing pull-ups and pull-downs, decoupling, protection, debug and test access, reset, and PWR_FLAGs.
- (2) BOM consistency: values, MPNs, footprints, ratings, tolerances, DNP variants and library completeness.

**Revision.** Branch MergingOlimex @ 78e9b9b, plus the uncommitted working-tree edits (same netlist as Phase 1: `review/netlist.xml`, KiCad 10.0.8).

**Inputs**
- `bom.csv` (187 rows)
- `parts.md`
- `netlist.xml` via `scripts/q.py`
- `erc.md`
- `pcb_parity.md`
- All 12 `components/*.md`
- `datasheets/` (pages cited inline)
- Olimex GateMateA1-EVB Rev C schematic, extracted with `pdftotext`. It is a reference only, not a spec, and Olimex reference designators are **not** MillerV2 reference designators.

**Additional evidence**
- `MillerV2.kicad_pcb`, parsed for embedded footprints, pads and 3D model paths.
- `fp-lib-table` and `sym-lib-table` (HEAD and working tree), plus `git ls-files`.
- `~/.config/kicad/10.0/fp-lib-table`.
- `DirtyJtag.kicad_sch`, grepped only for the #PWR010 symbol and for PWR_FLAG instances. No connectivity was inferred from it.

**No double counting.** Issues that a Phase 1 file already owns are listed here once, as a **consolidated** SYS finding that cites the Phase 1 IDs. Their severity is taken from Phase 1 and they are not counted again as new. Findings marked **NEW** are not raised (or not raised at system level) in Phase 1.

---

## 1. Summary

| ID | Sev | New / consolidated | One line |
|---|---|---|---|
| SYS-BOM-1 | ERROR | consolidated (U1_power-1) | R41–R44 DNP leaves CCGM1A1 GND balls U14/U16/V14/V16 floating, so the BOM is not a valid A1 build |
| SYS-BOM-2 | ERROR | consolidated (IC1-1) | R33 DNP / R36 fitted puts the 1.5 k pull-up on J2 D−, which makes it a low-speed attach on a full-speed design |
| SYS-BOM-3 | ERROR | consolidated (LDO-2, LDO-5, U14U3-1, U1_config-1) | R78 DNP leaves `~{RST_FPGA}` pulled up only through R76 → PG_Core → R84 → +5V |
| SYS-BOM-4 | ERROR | consolidated (LDO-1, MEM-1, U1_power-2) | 9 resistors are valued "ToDo", so ISO, +1V8, +2V5 and +3V3 are undefined |
| SYS-BOM-5 | WARNING | **NEW** | The exported BOM MPN column is empty for 187/187 rows. Only 3 parts carry any part number, in non-exported fields |
| SYS-BOM-6 | WARNING | **NEW** (system view of U14U3-9) | No capacitor carries a voltage or dielectric. The +5V and ISO caps need ≥ 10 V parts specified |
| SYS-BOM-7 | WARNING | **NEW** | No resistor tolerance anywhere. With 5 % parts, VDD_CORE leaves the Speed-mode window, and R20 RTERM needs ±1 % |
| SYS-BOM-8 | WARNING | consolidated (D2-1) | D2 is "SS12 / SMA" on a SOD-123 footprint, LCSC = B5819W. Olimex used 1N5819 in SOD-123 |
| SYS-BOM-9 | WARNING | consolidated (MEM-2, MEM-3) | U2/U5: the value has no package suffix and the symbol is W25Q16 (2.7–3.6 V), which is not 2.5 V-safe if ordered by symbol |
| SYS-BOM-10 | WARNING | **NEW** | The repo cannot rebuild the footprints: the HEAD fp-lib-table path is wrong, the BGA-324 footprint is in no library, and 17 footprints come from a user-global library outside the repo |
| SYS-BOM-11 | NOTE | consolidated (CR1-1, CR1-7, Q1-2, U7_RP2040-11, LB-10) | Identity mismatches: symbol name vs value, datasheet field vs LCSC part, crystal on an oscillator footprint, value "NA" |
| SYS-BOM-12 | NOTE | **NEW** | 14 VDD_CORE 4u7 caps use a reduced-pad `_tiny` 0402 footprint, so the same part has two land patterns. Two 3D model paths do not resolve |
| SYS-ABS-1 | NOTE | **NEW** | There is no PWR_FLAG in any sheet (Olimex had 13). 8 of the 12 `power_pin_not_driven` ERC errors are this noise; 4 are real (SYS-BOM-1) |
| SYS-ABS-2 | CHECK | **NEW** | No ESD protection on J5 (RP2040 USB, 2 kV HBM only, no IEC rating) or on either VBUS. J2 D± is covered by the TUSB1106 IEC rating |
| SYS-ABS-3 | (see Phase 1) | consolidated | Missing or ineffective pull-ups and pull-downs: one table, no new severity |
| SYS-ABS-4 | NOTE | **NEW** at system level (cf. U7_RP2040-12) | RP2040 SWD is unconnected (Olimex routed it to SWD1). Recovery is only via BOOTSEL |
| SYS-ABS-5 | CHECK | consolidated (LB-3, U1_config-12, U7_RP2040-2) | There is no independent RP2040 reset. RUN follows the FPGA reset button |
| SYS-ABS-6 | NOTE | **NEW** | No measurement access to +3V3, VDD_CORE, ISO, +1V1 or +5V, and no way to isolate a rail, while 4 LDO outputs are still "ToDo" |
| SYS-ABS-7 | NOTE | consolidated (U1_power-13) | PLL/SerDes supplies use 1 Ω + 4u7 where Olimex used 600 Ω ferrites. DS1001 asks for "noise filters" |
| SYS-ABS-8 | (see Phase 1) | consolidated | Decoupling per IC and rail: every rail has decoupling, and the deficits are owned by Phase 1 |
| SYS-ABS-9 | WARNING | consolidated (D2-2, IC1-3, USB-2/3, U14U3-10, LDO-11) | Reverse-current paths: J2 VBUS is hard-wired to +5V, U3 body diode, ISO dual source, J4 exposes rails |

**New findings in this file:** ERROR 0, WARNING 4 (BOM-5, -6, -7, -10), CHECK 1 (ABS-2), NOTE 4 (BOM-12, ABS-1, ABS-4, ABS-6).
**Consolidated (already counted in Phase 1):** 4 ERROR, 3 WARNING, 1 CHECK, 2 NOTE, plus 2 summary tables.

---

## 2. DNP variant table (all 20 DNP parts, verdict for the fitted CCGM1A1 die)

Source: `bom.csv` DNP column, cross-checked with `q.py ref`. All parts not listed are fitted.

| Ref | Value | Connects (q.py) | Effect of DNP in an A1 build | Verdict |
|---|---|---|---|---|
| R41, R42, R43, R44 | 0 | GND ↔ U1.U14 / U16 / V14 / V16 | A1: these balls are GND and "all ground pins must be connected" (DS1001 p170 Tab 5.2). DS1001 p168 Case 1a: "very important to connect pin U16 to ground". They are left floating. | **Breaks A1 → SYS-BOM-1** |
| R33 | 1.5k | /VPU(3.3) ↔ J2 D+ (A6/B6) | With R33 DNP and R36 fitted, the pull-up sits on D−: low-speed signalling (TUSB1106 p4) | **Breaks FS USB → SYS-BOM-2** |
| R78 | 10k | ~{RST_FPGA} ↔ +2V5 | The only remaining DC pull-up of the reset net is R76 to PG_Core (R84 100k from +5V). This is the source of the LDO-2/LDO-5 problems. Fitting R78 and removing R76 is the natural fix. | **Breaks reset/PG → SYS-BOM-3** |
| R64 | 6.04k | U14 FB ↔ GND | With R64 DNP, VDD_CORE = 0.6 × (1 + 1k / (2k ∥ 3.01k)) = 1.099 V (Speed, DS1001 p158 Tab 4.2). Fitting it gives 1.199 V, which is at the abs max (U14U3-4). Note: `rails.md` reports 1.199 V because it wrongly includes the DNP R64. | OK (correct choice) |
| R17, R19 | 200 | GND ↔ U1.N18 / T18 (VDD_SB) | A4-only option (Olimex annotation). For A1, R16/R18 0 Ω are fitted to +2V5. Never fit both of a pair (U1_power-9). | OK |
| R40 | 0 | VDD_SER ↔ U1.N16 | N16 is "N.C., must be left open" (CCGM1A1 pinlist CSV). It stays open. | OK |
| R77 | 200 | GND ↔ U1.V15 POR_ADJ | POR_ADJ is open. This is acceptable for VDD_CLK 1.8–2.7 V (DS1001 p137, p168 Case 1c). It is the A2 SER1_RTERM option. | OK |
| R12 | NA | SER_CLK_P ↔ SER_CLK_N | 100 Ω differential termination option. The internal PLL_REF_RTERM is available (DS1001 p58). The value "NA" should be the intended 100 Ω. | OK (value: SYS-BOM-11) |
| R56 | 0 | +1V8 ↔ IC1 VCC(I/O) | R55 (to +2V5) is fitted instead. Never fit both (IC1-8). | OK |
| U5 | NA | FPGA config SPI flash | Configuration is via JTAG from the RP2040 (DESIGN_INTENT). The default CFG_MD selects SPI active from the absent flash (MEM-7, CHECK). The SPI balls float (MEM-10). | OK if JTAG-only is the intent (CHECK) |
| R24, R27, R28 | 10k | +2V5 ↔ FPGA_SPI_CLK / D3 / D2 | U5 population pull-ups. Not needed with U5 DNP. | OK |
| C37 | 100n | +2V5 decoupling for U5 | Not needed with U5 DNP | OK |
| C73 | 4u7 | PG_Core ↔ GND | Optional EN delay. Not needed, but see SYS-BOM-3 for the net itself. | OK |
| C79 | 4u7 | U13 EN ↔ GND | Optional EN delay for +3V3 | OK |

**Count:** 20 DNP parts. 6 of them make the A1 build non-functional or out of spec (R41–R44, R33, R78). 14 are consistent with an A1 build.

---

## 3. Findings: BOM consistency

### SYS-BOM-1 — ERROR (consolidated: U1_power-1) — R41–R44 DNP, U1.U14/U16/V14/V16
- **Problem:** The only BOM in the repo leaves four GND balls of the fitted CCGM1A1 floating. No A1 variant exists.
- **Evidence (design):** `q.py ref R41..R44`: pin 1 = GND, pin 2 = `Net-(R4x-Pad2)` → only U1.U14, U16, V14, V16. All four are DNP (`bom.csv`). ERC `ground_pin_not_ground` ×4 (erc.md l.331–334).
- **Evidence (spec):** DS1001 p168 Fig 5.4 and Case 1a ("connect pin U16 to ground"). DS1001 p170 Tab 5.2 (74 GND pins, all must be connected). The pin list CSV marks U14/U16/V14/V16 as `Ground`.
- **Fix:** Fit R41–R44 = 0 Ω for A1. Define KiCad variants or DNP sets per die (A1: fitted; A2: DNP) and add a schematic note.

### SYS-BOM-2 — ERROR (consolidated: IC1-1) — R33 (DNP) / R36 (fitted), J2 D±
- **Evidence (design):** R36 connects `/VPU(3.3)` to `Net-(J2-D--PadA7)` (J2.A7/B7 = D−). R33 connects `/VPU(3.3)` to `Net-(J2-D+-PadA6)` and is DNP.
- **Evidence (spec):** TUSB1106 p4 Table 1 (Vpu(3.3) for the pull-up), see IC1-1. A pull-up on D− signals low-speed.
- **Fix:** Swap the DNP flags: fit R33 and DNP R36.

### SYS-BOM-3 — ERROR (consolidated: LDO-2, LDO-5, U14U3-1, U1_config-1) — R78 DNP, net `~{RST_FPGA}`
- **Evidence (design):** `~{RST_FPGA}` connects to R1 (to the button), R45 (to the LED), R76 10k → `PG_Core`, R78 10k → +2V5 (**DNP**), R10 100 Ω → RP2040 RUN, U1.T15, C4 and J4.25. `PG_Core` connects to R84 100k → +5V, U14.PG via R85, and the U9/U12 EN pins.
- **Evidence (spec):** See the Phase 1 files (MIC5219 EN thresholds, RP2040 RUN abs max, GateMate VDD_WA levels).
- **Fix:** Fit R78 (pull-up to +2V5) and remove R76, so that the reset net and PG_Core are decoupled.

### SYS-BOM-4 — ERROR (consolidated: LDO-1, MEM-1, U1_power-2, IC1-4) — 9 "ToDo" values
- **Evidence (design):** `bom.csv` value `ToDo`:
  - R32, R34, R35 (U4 → ISO)
  - R57, R58 (U9 → +1V8)
  - R67, R68 (U12 → +2V5)
  - R70, R71 (U13 → +3V3)
- **Spec / fix:** See LDO-1. When values are chosen, also give a 1 % tolerance (SYS-BOM-7).

### SYS-BOM-5 — WARNING — NEW — the BOM has no MPNs; part identity is mostly undefined
- **Evidence (design):**
  - The `bom.csv` MPN and Manufacturer columns are empty for **187/187** rows.
  - Only 3 symbols carry any orderable number, in fields the BOM export does not map (netlist fields):
    - IC1 `Manufacturer_Part_Number=TUSB1106PWR` (plus Mouser 595-TUSB1106PWR)
    - Q1 `LCSC=C916372`
    - D2 `LCSC=C84354`
  - Two more carry Olimex free text in `Value 2M`: U5 `ZD25WQ16CSIGT(SOIC-8_208mils)` and C37 `100nF/10V/20%/X5R/C0402`.
  - 44 symbols carry placeholder fields `Fieldname 1/2/3 = Value 1/2/3` (netlist count).
  - **Count:** 184 of 187 BOM rows have no part-number field at all. That is 182 if the two Olimex `Value 2M` strings are counted. 0 rows have an exported MPN.
- **What is undefined as a result:**
  - All 80 resistors: tolerance, power.
  - All 72 capacitors: voltage, dielectric, tolerance.
  - The 7 LEDs: value only "GREEN/RED/YELLOW", no Vf or MPN (LB-10).
  - J1, J4: generic symbols, no series or MPN.
  - J3: value "JTAG FTSH", while the datasheet in the repo is FTSH-105-01-L-DV-K.
  - U2: no package or temperature suffix (SYS-BOM-9).
  - U4/U9/U12/U13: "MIC5219YM5", adjustable vs fixed not pinned to an orderable code (LDO-14).
  - U1 and U7 have no MPN field, but their values (CCGM1A1, RP2040) are orderable.
- **Evidence (spec):** For an assembler (JLC/Aisler/Eurocircuits), a BOM line needs an MPN or a full parametric description. The parts in SYS-BOM-6, SYS-BOM-7, SYS-BOM-8 and SYS-BOM-9 show that the generic values are not neutral: each has a wrong or unsafe default.
- **Fix:**
  - Add `MPN` and `Manufacturer` (or `LCSC`) fields to every symbol and map them in the BOM export.
  - For passives, at least put "4u7/10V/X5R/0402/20 %" or "3.01k/1 %/0402" in a description field.
  - Delete the `Fieldname n` placeholders.

### SYS-BOM-6 — WARNING — NEW (system view of U14U3-9, LDO-6/7) — capacitor voltage rating and dielectric absent
- **Problem:** No capacitor value string contains a voltage or dielectric (all 72 are `100n`, `4u7`, `22u` or `18p`). The only exception is C37's Olimex field, and C37 is DNP. Caps that sit on the 5 V class rails are therefore free for the assembler to pick at 4 V or 6.3 V.
- **Evidence (design), caps on rails above 3.3 V (q.py nets):**
  - `+5V`: C33 4u7/0402, C36 100n/0402, C64 4u7/0402, **C65 22u/0805**, C75 4u7/0402, C78 4u7/0402.
  - `ISO` (5 V in class A via U3): C38 4u7/0402, C63 4u7/0402.
  - `PG_Core` (up to 5 V via R84): C73 4u7 (DNP).
  - `Net-(U13-EN)` (5 V via R69): C79 4u7 (DNP).
- **Evidence (spec):** The rail is USB VBUS, 5 V nominal. A capacitor rating must exceed the working voltage. Olimex, for the same TPS62A02 input from USB 5 V, specified "Cin=4.7uF/6.3V/X5R" and bulk "47uF/6.3V/20%/X5R/C0805" (Olimex sch text). 6.3 V is therefore the floor. ≥ 10 V is recommended for 0402/0805 parts on a hot-plugged 5 V rail.
  - The DC-bias loss of 4u7/0402 and 22u/0805 at 5 V, and of the LDO output caps, is **UNVERIFIED – capacitor datasheet needed**. No MLCC datasheet is in `datasheets/`, so no percentage is stated here.
  - That loss matters for:
    - the MIC5219 minimum output capacitance (LDO-6)
    - the TPS62A02 output capacitance window (U14U3-5)
    - the VDD_CORE effective capacitance (17 × 4u7/0402 + 22u/0805)
- **Fix:**
  - Specify voltage and dielectric for every cap: X5R/X7R, ≥ 10 V on `+5V`, `ISO`, `PG_Core` and `U13-EN`, ≥ 6.3 V elsewhere, C0G for C6/C7.
  - Then re-check the effective capacitance from the chosen MPN's DC-bias curve for C65, C71, the VDD_CORE caps and the LDO output caps.

### SYS-BOM-7 — WARNING — NEW — resistor tolerance unspecified where it matters
- **Evidence (design):** No resistor has a tolerance field (SYS-BOM-5). The values that need one:
  - U14 divider R53 1k / R54 2k / R61 3.01k (an E96 value, which suggests 1 % was intended but it is not specified)
  - R20 200 Ω on U1.V12 SER_RTERM
  - The future MIC5219 dividers
  - USB series resistors R6/R7 (RP2040) and R37/R38 (TUSB1106), all 33 Ω
- **Evidence (spec / calculation):**
  - **VDD_CORE with 5 % resistors.** VFB = 591–609 mV (TPS62A02A.pdf p5, Electrical Characteristics, "FB voltage, PWM mode"). Rp = R54 ∥ R61 = 1201.6 Ω nominal (1141.5 Ω at −5 %, 1261.7 Ω at +5 %).
    - Vmin = 0.591 × (1 + 950 / 1261.7) = **1.036 V**
    - Vmax = 0.609 × (1 + 1050 / 1141.5) = **1.169 V**
    - Both are outside VDD Speed mode 1.05–1.15 V (DS1001 p158 Table 4.2).
    - With 1 % resistors the range is 1.073–1.126 V, which is inside (U14U3-3).
  - **R20.** DS1001 p159 Table 4.3: "RTERM,REF 198 / 200 / 202 Ω, internal calibration reference resistor". That window is ±1 %, so a default 5 % 200 Ω part is out of spec (U1_power-12).
  - **MIC5219 dividers.** Their output tolerance adds the divider error to Vref (LDO-1).
  - **USB series resistors.** RP2040 value and tolerance: see U7_RP2040-4. TUSB1106: see IC1-7.
- **Fix:** Mark R53, R54, R61, R64, R20, R32–R35, R57, R58, R67, R68, R70, R71, R17 and R19 as 1 % in the BOM (Olimex used 1 % on all equivalent positions, e.g. "3.01k/1%/R0402", "6.04k/1%/R0402", "200R/1%/R0402").

### SYS-BOM-8 — WARNING (consolidated: D2-1) — D2 value/datasheet vs footprint vs LCSC
- **Evidence (design):**
  - D2 value `SS12`.
  - Datasheet field Vishay SS12; Description "20V 1A Schottky Diode, SMA".
  - Footprint `Diode_SMD:D_SOD-123`; `LCSC=C84354` (B5819W-TP, SOD-123, per D2-1).
- **Evidence (spec):** SS12 is SMA only (SS12_Vishay.pdf p1 and p4, see D2-1). Olimex used "1N5819S4/SOD123" (Olimex sch text), so a SOD-123 1N5819-class part is the inherited intent.
- **Fix:** Value, datasheet and description → the SOD-123 part actually ordered. Add its datasheet to `datasheets/`.

### SYS-BOM-9 — WARNING (consolidated: MEM-2, MEM-3) — U2 / U5 flash identity
- **Evidence (design):**
  - U2 value `ZD25WQ16C` (no suffix), symbol `Memory_Flash:W25Q16JVSS`, footprint `SOIC-8_5.3x5.3mm` (208 mil), Datasheet field LCSC C5353597.
  - U5 (DNP) value `NA`, symbol `OLIMEX_IC:W25Q16BV`, `Value 2M = ZD25WQ16CSIGT(SOIC-8_208mils)`.
  - Both connect VCC to `+2V5`.
- **Evidence (spec):**
  - ZD25WQ16C.pdf p82 §6 Ordering: package code "S: 208mil SOP8", "T: 150mil SOP8". So `ZD25WQ16CSIGx` matches the footprint, but the 208-mil outline itself is not drawn in the datasheet (§7 p83–86) → UNVERIFIED (MEM-2).
  - Supply: ZD25WQ16C is 1.65–3.6 V (p1 features). W25Q16JV is 2.7–3.6 V (W25Q16JV.pdf p5), so it is out of spec on +2V5 (MEM-3).
- **Fix:** Set the U2 value and MPN to `ZD25WQ16CSIGR`/`…SIGT`. Set U5's value to the same (keeping it DNP). Ideally relink the symbols to a ZD25WQ16C symbol, so that nobody orders "W25Q16JVSS" from the symbol name.

### SYS-BOM-10 — WARNING — NEW — the footprint libraries are not reproducible from the repo (fab outputs are still correct)
- **Evidence (design):**
  - **HEAD** `hardware/MillerV2/fp-lib-table`: `New_Libary` → `${KIPRJMOD}/libary/.pretty`, a directory that does not exist. HEAD `sym-lib-table`: `${KIPRJMOD}/libary/New_Library.kicad_sym`. The working tree changes both to `${KIPRJMOD}/Library/...` (`git diff`), but **uncommitted**.
  - Even with the fix, `git ls-files hardware/MillerV2/Library` contains only `Library.pretty/SOP65P640X120-16N.kicad_mod` (IC1). **`New_Libary:BGA-324_15x15mm_Layout18x18_P0.8mm_improvedUrsprung` (U1) is in no library anywhere in the repo.**
  - **LovelyLittleLibary** supplies 17 PCB footprints: C40, C44, C46, C50, C52–C61 (`C_0402_1005Metric_tiny`), J2/J5 (`USB421603A`) and J3 (`FTSH10501LDVK`). It resolves only through the user-global `~/.config/kicad/10.0/fp-lib-table` → `/home/fynn/projects/LovelyLittleLibary/…`, outside the repo.
  - **OLIMEX_IC-FP** (U6 TSSOP20) is in no table. ERC: `footprint_link_issues` ×10 (erc.md l.292–295).
  - The OLIMEX_* symbol libraries (Power, RCL, IC, Devices, Buttons) are in no table. ERC: `lib_symbol_issues` ×267. The schematic works only from the embedded symbol cache. IC1's lib_id is `:TUSB1106PWR_1` (empty library nickname, `parts.md`).
- **Are the fab outputs still correct? Yes.** `MillerV2.kicad_pcb` embeds the complete footprint for every part:
  - U1 has **324 pads** (all 0.36 × 0.36 mm)
  - IC1 has 16 pads
  - U6 has 20 pads
  - J2 has 18 pads
  - J3 has 10 pads
  - C40 pads are 0.5 × 0.5 mm, matching the LovelyLittleLibary file
  - `pcb_parity.md` reports no schematic↔PCB footprint mismatch.

  So Gerber, drill and position outputs generated from this `.kicad_pcb` are complete. The risk is on any other machine or clone:
  - "Update PCB from Schematic" or a footprint refresh cannot find about 20 footprints (HEAD tables: 20 = 17 LovelyLittleLibary + 2 New_Libary + 1 OLIMEX_IC-FP; working-tree tables: 19, because SOP65 resolves).
  - Footprint edits cannot be traced to a library.
  - Variant work (SYS-BOM-1) cannot be done cleanly.
- **Fix:**
  - Commit the corrected lib tables.
  - Export the PCB's footprints (Footprint Editor → "Export footprints to new library" / `Archive footprints`) into `Library/Library.pretty`, and point `New_Libary`, `LovelyLittleLibary` and `OLIMEX_IC-FP` there via the project `fp-lib-table`.
  - Do the same for symbols (`Export symbols to new library`).
  - Fix the "Libary" spelling at the same time.

### SYS-BOM-11 — NOTE (consolidated: CR1-1, CR1-7, Q1-2, U7_RP2040-11, LB-10, MEM-2) — identity mismatches
- **CR1:**
  - Value `ECS-TXO-3225MV-100-TR`, which is **10.000 MHz** (ECS-TXO-3225MV.pdf p2, "Developed Frequencies": 100 → 10.000 MHz).
  - Symbol `OLIMEX_Devices:Oscillator-100MHZ_TXC-7W` (the name says 100 MHz).
  - Footprint is the Abracon ASE hand-solder pattern, not the ECS land pattern (CR1-7).
  - Olimex used the 10 MHz SX5M10.000M.
- **Q1:** The Datasheet field is a Nexperia URL, `LCSC=C916372` is JSMSEMI MMBT2222A (per Q1-2), and the repo datasheet is Diodes DS30041.
- **Y1:** `ABRACON ABM8-272-T3` (a crystal, symbol `Crystal_GND24`) on `Oscillator:Oscillator_SMD_Abracon_ASE-4Pin_3.2x2.5mm_HandSoldering` (U7_RP2040-11). The value string includes the manufacturer name.
- **R12, U5:** value `NA`, so it is unclear what to fit if the option is used (R12: 100 Ω differential; U5: see SYS-BOM-9).
- **U14:** the symbol Description says "2A, forced PWM". The orderable code needs the reel suffix (Olimex: `TPS62A02ADRLR`) (U14U3-13).
- **Fix:** Align value, symbol name, Datasheet field and MPN for each.

### SYS-BOM-12 — NOTE — NEW — duplicate land pattern for the same part; unresolved 3D models
- **Evidence (design):**
  - 4u7 / 0402 appears as 25 × `Capacitor_SMD:C_0402_1005Metric` (pads 0.56 × 0.62) and 14 × `LovelyLittleLibary:C_0402_1005Metric_tiny` (pads 0.5 × 0.5, same 0.96 mm pitch), all on VDD_CORE (C40, C44, C46, C50, C52–C61).
  - 3D models: J2/J5 use the absolute path `/home/fynn/projects/LovelyLittleLibary/3D/USB4216-03-A.stp`. J3 uses the bare `FTSH-105-01-L-DV-K.stp`, while the file lives at `Library/3D/`. Neither resolves on another machine.
  - The other models are `kicad-embed://`.
- **Evidence (spec):** The 14 `_tiny` parts are on B.Cu under U1 (`.kicad_pcb` positions), so the reduced pad is evidently a layout choice. Layout is out of scope here. For the BOM, the same MPN is fine on both land patterns. The assembler only needs to know that both lines are the same part. The 3D paths affect only STEP/render export.
- **Fix:** Use one value/MPN for both footprints (the BOM groups by value+footprint, so it will produce two lines). Embed or relativise the two 3D models (`${KIPRJMOD}/Library/3D/...`).

---

## 4. Findings: absent things

### SYS-ABS-1 — NOTE — NEW — no PWR_FLAG anywhere; ERC noise masks real errors
- **Evidence (design):**
  - `grep -c PWR_FLAG` gives 0 in all 5 `.kicad_sch` files. Olimex Rev C has 13 PWR_FLAG instances (Olimex sch text).
  - ERC `power_pin_not_driven` ×12 (erc.md l.316–328). Of these, **8 are flag noise**:
    - `+5V` (#PWR010; lib `OLIMEX_Power:+5V_USB` but value `+5V`, so it resolves to net `+5V` in the netlist, at D2.K)
    - GND (#PWR03)
    - VDD_CORE (#PWR85; source U14.SW through L3)
    - U1.P16 VDD_PLL, T16 VDD_SER_PLL, U12 VDD_SER (behind R39/R81/R82 1 Ω)
    - U1.N18/T18 VDD_SB (behind R16/R18 0 Ω)
  - **The other 4 (U1.U14/U16/V14/V16) are real.** They are SYS-BOM-1 and must not be silenced with a flag.
- **Fix:**
  - Place PWR_FLAG on `+5V`, `GND`, `VDD_CORE`, `/Power/VDD_PLL`, `/Power/VDD_SER`, `/Power/VDD_SER_PLL`, `Net-(R16-Pad1)` and `Net-(R18-Pad1)`.
  - Fix the R41–R44 fit.
  - Replace the #PWR010 `+5V_USB`-library symbol with a standard `power:+5V`.

### SYS-ABS-2 — CHECK — NEW — USB / VBUS ESD protection absent on J5
- **Evidence (design):**
  - J5 D± (A6/B6, A7/B7) → R6/R7 33 Ω → U7.46/U7.47 (RP2040 USB_DM/DP), with no TVS or ESD array on the nets (`q.py net`; no diode other than D2 exists in the BOM).
  - J2 D± → R37/R38 33 Ω → IC1.
  - Neither VBUS (`+5V`, `Net-(D2-A)`) has a TVS.
  - The connector shells have no PCB net (USB-1), so a shell discharge has no defined path to GND.
- **Evidence (spec):**
  - RP2040.pdf p592 Table 644: HBM 2 kV (FT pins 4 kV), CDM 500 V, and **no IEC 61000-4-2 rating**.
  - TUSB1106.pdf p1 ("IEC-61000-4-2 ±9 kV contact, D+, D−, VCC(5.0)") and p7 ESD table (±8 kV IEC contact, ±15 kV HBM). So **J2 is covered by the PHY; J5 is not**.
  - Olimex had TVS1–TVS5 footprints, all `NA(GG0402052R542P)` (not fitted), so this is **not** a removal relative to Olimex.
- **Why CHECK:** The ESD environment ("bench ESD exposure on USB connectors and headers") is ASSUMED in DESIGN_INTENT.
- **Fix (if confirmed):**
  - Add a low-capacitance USB ESD array (D+/D−/VBUS) at J5, optionally also at J2 VBUS.
  - Give the shell pads a net (GND, or GND via RC) per USB-1.

### SYS-ABS-3 — consolidated table — missing or ineffective pull-ups / pull-downs / straps

| Node | Design (netlist) | Status | Owner |
|---|---|---|---|
| `~{RST_FPGA}` (U1.T15 RST_N, RP2040 RUN) | R78 to +2V5 is DNP; only R76 → PG_Core (5 V via R84) | ERROR | SYS-BOM-3 / LDO-2 / U1_config-1 |
| U1.U1 POR_EN | open (internal pull-down) → POR disabled | WARNING | U1_config-2 |
| PG_Core (U14 PG open-drain) | R84 100k to +5V, drives two MIC5219 EN | WARNING | LDO-4 / U14U3-2 |
| TUSB1106 ~OE, SOFTCON, SUSPND, MODE, VO/VPO | FPGA balls only, float until configured | WARNING | IC1-2 / U1_io-1 |
| TXB0108 OE | hard-tied to +2V5, no tri-state control | WARNING | U6-3 |
| U2 WP#/IO2, HOLD#/IO3 | no pull-ups | CHECK | MEM-8 |
| isoV0 / isoV1 (U3 EN, U4 EN) | R29 / R26 10k pull-downs present | CHECK (levels) | U14U3-8 / U1_io-5 |
| isoV2 (U4 FB trim) | only R32 (ToDo), floats until configured | CHECK | LDO-10 / U1_io-7 |
| FPGA SPI D1–D3/CLK (U5 DNP) | R24/R27/R28 DNP, inputs float | NOTE | MEM-10 / U1_config-5 |
| SER_CLK_P/N | to J4 only, R12 DNP, float | CHECK | U1_power-11 |
| CFG_DONE / CFG_FAILED_N | LED + 2k only, relies on internal pull-up | NOTE | U1_config-6 |
| PSRAM_CS# | R48 10k to +1V8 | OK | MEM-5 |
| RP2040 QSPI_SS (BOOTSEL) | R14 10k to +2V5, R15 1k to RP-BOOT1 | OK | U7_RP2040-9 |
| CFG_MD[3:0] | R72–R75 10k to GND + DIP | OK / CHECK (default) | LB-5 / MEM-7 |
| FPGA JTAG TMS/TDI | R21/R22 10k to +2V5; TCK R23 10k to GND | OK | U1_config |
| IBEX TMS/RESET | R30/R25 10k to +2V5 | OK | J3-2 |

No new severity: everything here is owned by Phase 1. Nothing else was found unpulled. The remaining enable inputs U13 EN (R69 100k to +5V) and U14 EN (tied to +5V) are defined.

### SYS-ABS-4 — NOTE — NEW at system level (cf. U7_RP2040-12) — RP2040 SWD not brought out
- **Evidence (design):** `U7.24 = unconnected-(U7-SWCLK-Pad24)`, `U7.25 = unconnected-(U7-SWDIO-Pad25)` (q.py). Olimex Rev C routed `RP2040_SWCLK` / `RP2040_SWDIO` through `NA(22R/R0402)` to a `SWD1` connector (Olimex sch text), so MillerV2 removed it.
- **Evidence (spec):** RP2040 recovery without SWD is possible through the USB BOOTSEL ROM: QSPI_SS is held low via RP-BOOT1 + R15 1k (RP2040_hw_design.pdf p10: the BOOTSEL mode is entered when the flash CS is held low at reset; U7_RP2040-9). The firmware is DirtyJTAG, so on-target debugging of the programmer firmware needs SWD.
- **Fix (optional):** Add two test pads or a 3-pin 1.27 mm footprint (SWCLK, SWDIO, GND), DNP-able.

### SYS-ABS-5 — CHECK (consolidated: LB-3, U1_config-12, U7_RP2040-2/8) — no independent RP2040 reset
- **Evidence (design):** U7.26 RUN → R10 100 Ω → `~{RST_FPGA}`. FPGA_RST1 (via R1 1k) is the only reset button and resets both U1 and U7. U7.31 GPIO20 `JTAG_RST` is a single-pin label (erc.md l.305).
- **Consequence:**
  - BOOTSEL entry (hold RP-BOOT1, press FPGA_RST1) works, but it also resets the FPGA.
  - The RP2040 can never hold the FPGA in reset without resetting itself.
- **Fix:** See LB-3: separate RUN with its own pull-up (RP2040_hw_design.pdf p26: RUN is the active-low reset_n and is pulled high on the Pico reference), and drive the FPGA reset from GPIO20.

### SYS-ABS-6 — NOTE — NEW — no rail measurement or isolation access for bring-up
- **Evidence (design):**
  - No `TP*` reference exists in the BOM.
  - Rails reachable on a connector: only +2V5 (J4.1) and +1V8 (J4.2).
  - Not reachable: `+3V3`, `VDD_CORE`, `ISO`, `/DirtyJtag/+1V1`, `+5V`. They can only be probed on 0402 pads; VDD_CORE caps sit under the BGA (verified in `.kicad_pcb`: C40–C61 `_tiny` are on B.Cu inside U1's 15 × 15 mm body).
  - There is no 0 Ω or jumper between any regulator output and its load. All four LDO outputs are currently "ToDo" (SYS-BOM-4) and VDD_CORE has an abs-max-adjacent option (R64).
- **Evidence (spec):** The first power-up has to verify each LDO output against DS1001 p158 Table 4.2 / p161 VDDIO 1.1–2.7 V and LY68S3200 VCC 1.65–1.95 V (MEM-1) before the BGA sees it. The design gives no way to do this without the loads attached.
- **Fix:** Add test pads (+ a GND pad) on +5V, VDD_CORE, +2V5, +1V8, +3V3, ISO and +1V1. Optionally add 0 Ω links in the U9/U12/U13 outputs for a load-free first power-up.

### SYS-ABS-7 — NOTE (consolidated: U1_power-13) — PLL/SerDes supply filtering reduced vs Olimex
- **Evidence (design):** VDD_PLL = VDD_CORE → R39 1 Ω → C47 4u7. VDD_SER_PLL = R81 1 Ω → C48 4u7. VDD_SER = R82 1 Ω → C49 + C72 4u7. Olimex used `FB0805/600R/2A` ferrites (L-designators, Olimex sch text) plus 1 nF / 100 nF HF caps in this area.
- **Evidence (spec):** DS1001 p131: "VDD_PLL … VDD_SER and VDD_SER_PLL … All these voltages should be connected to noise filters". An RC of 1 Ω × 4.7 µF gives a corner of about 34 kHz. That is a filter, but it is weaker at high frequency than a ferrite + HF cap. No numeric requirement is given.
- **Fix:** Optional. Consider 0402/0603 ferrite footprints in place of R39/R81/R82, plus a 100 nF on each of these nets.

### SYS-ABS-8 — consolidated table — decoupling per IC / rail

| IC / rail | Caps on net (q.py) | Verdict / owner |
|---|---|---|
| U1 VDD_CORE (28 balls) | 17 × 4u7 + C71 22u (no 100n/HF) | WARNING U1_power-4, U14U3-5 (output-cap window) |
| U1 VDDIO banks + VDD_CLK (+2V5) | shared +2V5 pool: 9 × 100n + 7 × 4u7 on FpgaIOs/FpgaMisc sheets | NOTE U1_power-13 (no DS count) |
| U1 VDD_WC + U10/U11 (+1V8) | C34, C68, C69 100n; C35, C70 4u7 | LDO-6 (U9 Cout < 22 µF for < 3 V) |
| U1 VDD_PLL / SER / SER_PLL | 4u7 each (2 on VDD_SER) | SYS-ABS-7 |
| U7 IOVDD ×6 + U2 (+2V5) | C5, C85–C90 (7 × 100n) | OK, U7_RP2040 |
| U7 USB_VDD / ADC_AVDD / VREG_VIN (+3V3) | C82 4u7 at U7, C45 100n (IC1), C80 4u7 (U13) | WARNING U7_RP2040-6 |
| U7 DVDD / VREG_VOUT (+1V1) | C15 4u7, C81 100n | WARNING U7_RP2040-6 |
| IC1 VCC (+3V3) / VCC(I/O) | C45 100n / C51 100n | OK, IC1 file |
| U6 VCCA (+2V5) / VCCB (ISO) | C39 100n / C38, C63 4u7 | OK, U6 file |
| CR1 VDD | single 100n | NOTE CR1-6 |
| U3/U4/U9/U12/U13/U14 inputs (+5V) | C33, C64, C75, C78 4u7; C65 22u; C36 100n | U14U3-9 (location), SYS-BOM-6 (rating) |
| U9/U12/U13/U4 outputs | 4u7 each (C70, C77, C80, C38/C63) | WARNING LDO-6, LDO-7 |

No IC or rail is left without decoupling. All deficits are owned by Phase 1, so this table adds no new severity.

### SYS-ABS-9 — WARNING (consolidated: D2-2, IC1-3, USB-2/3, U14U3-10, LDO-11) — reverse-current paths
- **Evidence (design):**
  - **J2 VBUS (A4/A9/B4/B9) sits directly on `+5V`.** When J5 alone is plugged in, J5's host feeds +5V through D2, and +5V is exported onto J2's VBUS pins. When both are plugged in, J2's host is back-driven (D2-2, IC1-3).
  - The U3 TPS22919 body diode back-feeds ISO → +5V from J1.2 (U14U3-10).
  - U3.OUT and U4.OUT are both on `ISO` (ERC pin_to_pin error, erc.md l.16; LDO-11).
  - J4.1/J4.2 expose +2V5/+1V8 to an off-board connector with no series protection (J4-3), so an external supply could back-feed the LDOs.
- **Evidence (spec):** See the Phase 1 citations. No ideal diode or switch exists on J2 VBUS.
- **Fix:** Add a Schottky diode or ideal-diode/load switch from J2 VBUS (the same topology as D2). Then the two USB ports OR into +5V and nothing is exported.

---

## 5. Olimex → MillerV2 removals checked for functional impact

| Olimex Rev C had | MillerV2 | Impact |
|---|---|---|
| Annotated A1/A2/A4 differences on balls U14/U16/V14/V16 ("Ball U16 is SER_TX_P1 in A2/A4!"; Olimex refdes not compared, since they are not MillerV2 refdes) | same options (R41–R44), **all DNP** | breaks A1 (SYS-BOM-1) |
| SWD1 connector + NA 22 Ω on RP2040_SWCLK/SWDIO | SWCLK/SWDIO unconnected | debug only (SYS-ABS-4) |
| 13 × PWR_FLAG | 0 | ERC noise (SYS-ABS-1) |
| FB0805 600 Ω ferrites on PLL/SER supplies; value strings `1nF/50V/10%/X7R/C0402` ×45 and `100nF/10V/20%/X5R/C0402` ×39 (pdftotext occurrences, approximately the part count) | 1 Ω + 4u7; 0 × 1 nF; 26 × 100 nF total | SYS-ABS-7 (NOTE) |
| Full value strings (V, dielectric, %, package) on every passive | value only | SYS-BOM-5/6/7 |
| `TPS62A02ADRLR` (10 text occurrences, i.e. several bucks; per-rail mapping not verified) | one TPS62A02A (core) + 4 × MIC5219 LDOs | thermal / Cout: LDO-6/7/8/9 |
| TVS1–TVS5 footprints (`NA(GG0402052R542P)`, not fitted) | none | not a functional removal (SYS-ABS-2) |
| 1N5819S4/SOD123 | "SS12" on SOD-123 | identity only (SYS-BOM-8) |

## 6. Open questions for the designer
1. Is the A1 die the build target for this BOM? If so, fit R41–R44. Do you want KiCad variants for A1/A2/A4?
2. Is the J5 (RP2040) USB port expected to be hot-plugged by students? That decides whether SYS-ABS-2 becomes a WARNING.
3. Which assembler or BOM format will be used (LCSC/JLC numbers vs MPN)? That decides which field to populate for SYS-BOM-5.
4. Should the LovelyLittleLibary and the BGA-324 footprint be vendored into `Library/` (SYS-BOM-10)?
5. Is SWD on the RP2040 wanted for DirtyJTAG firmware development (SYS-ABS-4)?
