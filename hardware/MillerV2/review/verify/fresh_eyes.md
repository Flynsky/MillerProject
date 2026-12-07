# Fresh-eyes pass — MillerV2 (last pass before fab)

## 1. Header
- **Scope:** I looked for anything MISSED by candidates.md, V1–V6, components/* and system/*. I did not re-report any item already in those files. Every FE below has a "Relation to existing" line, so the lead does not count it twice.
- **Inputs read:**
  - `review/schematic.pdf`: all 5 sheets, rendered at 110 dpi, plus `pdftotext -layout`.
  - All text notes / text boxes / title blocks: grep of `*.kicad_sch` and `MillerV2.kicad_pcb`, used for text only and not for connectivity.
  - Netlist via `scripts/q.py` (ground truth). `erc.md`, `pcb_parity.md`, `parts.md`.
  - Datasheets:
    - `W25Q16JV.pdf` p5 (features), p57 §9.2.
    - `ZD25WQ16C.pdf` p1 (features).
    - `MIC5219.pdf` p6 (Electrical Characteristics, ILIMIT).
    - `TPS22919.pdf` p5 (ISC), p13 §8.3.2.
    - `GateMate_DS1001.pdf` p29 (unused-bank note), p131 (supply text), p158 Table 4.2.
    - `MMBT2222A.pdf` was not needed (the arithmetic only).
  - History (context only, not a spec):
    - `hardware/MillerV1/BOM/MillerV1-BOM-MPN6.csv`
    - `doc/reports/report_fynn.tex` l.229–232.
- **Coverage check:** before writing, I grepped components/, system/, CHECKPOINT.md and verify/ for every topic. Topics already covered and therefore NOT reported here:
  - ESD/TVS (SYS-ABS-2, USB-7), test pads (absent_bom), SWD access (U7), RUN/reset (W18).
  - VBUS sense (IC1-5), JTAG pulls (SYS-BUS), J1 CCW symbol vs odd/even footprint (J1-1).
  - Leftover labels VGA/SUSPEND/RCV/EA_B8 (U1_io-2), R55/R56 (IC1-8), RTERM tolerance (U1_power-12).
  - VDD_SER under economy mode (U1_power-6), crystal footprint (U7-11), CR1 footprint/symbol (CR1-*).
  - DC-bias derating (LDO, absent_bom), ADC_AVDD sequencing (RP2040 p.151 allows it), Q1 overdrive (Q1-1).
  - The +5V_USB Olimex power symbols: all 11 instances have Value "+5V", and the netlist has one `+5V` net, so they are harmless. The library leftover is W23.

## 2. Findings

### FE-1 — NOTE — Title block / revision data is stale (V1 / Olimex) and inconsistent with the PCB
- **Ref / net:** Documentation only; no net.
- **Problem:** The schematic identifies itself as MillerV1, Rev C (Olimex's revision letter), with Olimex as the comment. The PCB says V2. The four sub-sheets have no title, date or revision. A fab/assembly package built from this PDF will carry the wrong board name and revision.
- **Evidence (design):**
  - `MillerV2.kicad_sch` title_block: `(title "MillerV1") (date "2026-03-30") (rev "C") (comment 1 "based on GateMateA1-EVB") (comment 2 "https://www.olimex.com/")`. The PDF metadata Title is "MillerV1" (pdfinfo).
  - Sheets 2–5 (DirtyJtag, FpgaIOs, FpgaMisc, Power) have no `title_block`. The PDF shows empty "Title:", "Date:", "Rev:" on pages 2–5.
  - `MillerV2.kicad_pcb` l.10–14 title_block: `(title "Miller Project") (rev "V2") (comment 4 "AISLER Project ID: ONLRNPVO")`. Silkscreen gr_text l.42437 says "GateMate Evboard V2".
- **Evidence (spec):** There is no datasheet rule. The comparison is internal: the schematic says "MillerV1"/"C", while the PCB says "Miller Project"/"V2" and the silk says "Evboard V2".
- **Fix:**
  - Set the root title_block to the real board name, for example "MillerV2". Use the same revision string as the PCB, with a real date.
  - Make comment 1/2 an attribution ("derived from Olimex GateMateA1-EVB Rev C"; check the licence terms Olimex publishes), not an author line.
  - Give all sub-sheets the same title_block, which KiCad can do via the page-settings "apply to all sheets".
- **Relation to existing:** New. No existing ID covers it.

### FE-2 — CHECK — Changelog describes a power architecture that is not in the netlist (no I/O buck)
- **Ref / net:** U12 (MIC5219, +2V5), U14 (TPS62A02A, VDD_CORE), U9 (+1V8).
- **Problem:** The root "Concept" changelog (MillerV2.kicad_sch l.6342) says:
  - "Power IC mit mehreren Buck convertern"
  - "-> buck for VDD_CORE"
  - "-> adj Buck for IO voltages"
  - "-> LDO for fixed 2V5 things: VDD_CLK, RAM"
  - "-> LDO for fixed 1V8 things: SRAM"

  The netlist has no multi-buck IC and no I/O buck.
- **Evidence (design):**
  - The only switcher is U14 (TPS62A02ADRL → VDD_CORE).
  - `+2V5` comes from LDO U12.5 and feeds:
    - all FPGA VDDIO banks except WC;
    - VDD_CLK T14;
    - RP2040 IOVDD;
    - U2 flash;
    - CR1;
    - U6 VCCA;
    - LEDs;
    - J4.1.
  - "RAM" is not on +2V5: U10.8/U11.8 = `+1V8` (q.py ref U10 U11).
- **Evidence (spec):** This is a note vs netlist contradiction. Its practical consequence is W7: the U12 thermal limit is about 150–190 mA (MIC5219 θJA). That limit exists only because the "adj Buck for IO voltages" was not implemented.
- **Fix:** Ask the designer whether the I/O buck was dropped deliberately.
  - If yes: correct the changelog and resolve W7 as reported.
  - If no: the missing buck is the W7 fix.
- **Relation to existing:** Explains W7 and SYS-PWR thermal/budget. It does not re-argue them.

### FE-3 — NOTE — Note "Needed only for the RP2040 USB Phy" (U13, +3V3) contradicts the netlist
- **Ref / net:** U13.5 → `+3V3`.
- **Problem:** The Power sheet note at U13 (Power.kicad_sch l.11298) and the changelog line "LDO for fixed 3V3 things: RP2040USB" present +3V3 as optional, USB-only. In fact +3V3 supplies the RP2040 core regulator and the TUSB1106. If anyone treats U13 as DNP-able (for example on a variant without the programmer USB), the RP2040 does not run at all and the J2 USB PHY is unpowered.
- **Evidence (design):** `q.py net '^\+3V3$'` = U13.5, U7.44 **VREG_VIN**, U7.43 ADC_AVDD, U7.48 USB_VDD, IC1.15 VREG(3.3), IC1.16 VCC(5.0), C45, C80, C82, R70.
- **Evidence (spec):** RP2040.pdf §2.9 (p.151–153): VREG_VIN supplies the on-chip core regulator that generates DVDD. Without it the chip has no core supply. TUSB1106.pdf p.4 Table 1 (PW column 15/16) says Vreg(3.3) is "Used as a supply-voltage input for 3.3 V ± 10% operation", and VCC(5.0) in the "regulator bypass option. Connect to Vreg(3.3)". So +3V3 is the PHY's only main supply.
- **Fix:**
  - Change the note to "+3V3: RP2040 core (VREG_VIN), USB_VDD, ADC_AVDD and TUSB1106 supply".
  - Correct the U9 note the same way. "Needed only for RAM" is also incomplete: `+1V8` also supplies U1 VDD_WC (A2, C2, D5, F2, F5) and J4.2. DS1001 p.29 says: "Unused GPIO banks should still be supplied with power to avoid interference."
- **Relation to existing:** New (documentation). No electrical change.

### FE-4 — CHECK — RP2040 boot flash U2: symbol, changelog and V1 BOM history all point to a Winbond W25Q16JV, which is out of spec on +2V5
- **Ref / net:** U2.8 = `+2V5` (q.py ref U2). U2 Value `ZD25WQ16C`, lib symbol `Memory_Flash:W25Q16JVSS`, no MPN (parts.md).
- **Problem:** Three documentation sources steer the buyer or assembler toward a Winbond W25Q16JV:
  1. The changelog line (MillerV2.kicad_sch l.6342): "PR2040 Flash did not work, replacement from Winbond did work".
  2. The U2 symbol is the Winbond W25Q16JVSS library symbol.
  3. The V1 BOM `MillerV1-BOM-MPN6.csv` row U8 has Value "ZD25WQ16CSIGT(SOIC-8_208mils)", but column `Manufacturer_Part_Number` = **W25Q16JVSSIQ** ("SPI NOR Flash 16Mbit SOIC-8W - Winbond (alt: ZD25WQ16CSIGT via LCSC)").

  The DirtyJtag sheet note itself says "Requires a Flash that runs at 2V5", and the W25Q16JV does not. The V1 report (report_fynn.tex l.229–232) says the Winbond replacement also failed "nach einer Weile" (after a while), with the symptom "RP2040 verlässt den Bootmodus nicht" (the RP2040 does not leave boot mode). That V1 failure is unexplained. I do not assert a root cause: V1's IOVDD voltage was not verified here.
- **Evidence (spec):**
  - W25Q16JV.pdf p5: "Single 2.7V to 3.6V supply". p57 §9.2: VCC min 2.7 V (fR = 50/104 MHz).
  - ZD25WQ16C.pdf p1: "Wide supply range from 1.65V to 3.6V".
  - +2V5 target is 2.509 V (E1/V1), which is below 2.7 V.
- **Fix:**
  - Set U2 MPN = ZD25WQ16CSIGT, and the datasheet/LCSC field to that part.
  - Replace the W25Q16JVSS symbol with a neutral or ZD symbol.
  - Add a field note "do NOT substitute W25Q16JV (2.7 V min)".
  - Correct the changelog line.
  - Designer: confirm which part actually failed on V1 and at what IOVDD.
- **Relation to existing:** W15 covers U2's package code only, and MEM-3 covers U5 only (same 2.7 V argument). MEM-8 covers QE/WP/HOLD. None of these covers the U2 symbol, changelog or BOM-history path.

### FE-5 — CHECK — VDD_PLL filter note "fg:~1KHz" vs actual RC ≈ 34 kHz
- **Ref / net:** R39 (1 Ω) VDD_CORE → `/Power/VDD_PLL` = U1.P16 + C47 (4u7). Note text "fg:~1KHz" next to C47 (Power.kicad_sch l.11312).
- **Problem:** The note states a 1 kHz corner, but the fitted parts give about 34 kHz. Either the note or the parts are wrong.
- **Evidence (design):** `q.py ref R39 C47`. R39.2 = VDD_PLL, which has only C47 and U1.P16. C42 (4u7) is on the VDD_CORE side and does not count.
- **Evidence (calc):**
  - fc = 1/(2π·1 Ω·4.7 µF) = **33.9 kHz**, and higher once DC-bias loss is included.
  - Getting 1 kHz needs R·C = 159 µs: either 34 Ω with 4.7 µF, or 159 µF with 1 Ω.
  - 34 Ω in series with the PLL supply would drop 34 mV per mA. DS1001 Table 4.2 (p.158) speed-mode window is 1.05–1.15 V, so only a few mA of PLL current would be tolerable. The PLL current was not looked up here.
  - DS1001 p.131 only says "All these voltages should be connected to noise filters". It sets no corner, so intent decides.
- **Fix:** Delete or correct the note (for example "fc ≈ 34 kHz"). If a lower corner really is wanted, use a ferrite bead plus a larger capacitor rather than a resistor.
- **Relation to existing:** U1_power lists "RC fc≈34 kHz" as OK but does not flag that the note contradicts it. This is new as a note-vs-design item.

### FE-6 — NOTE — Q1 design note arithmetic is wrong (root cause of Q1-1)
- **Ref / net:** R49 (1.5k) +2V5 → Q1.1 base. Note at MillerV2.kicad_sch l.6259: "R=(+2V5 - VBE)/(I_LED/hFE) (2.5V-0.7V)/(1.5mA/15)=1.5kOHm".
- **Problem:** The design note that sized R49 has an arithmetic error.
- **Evidence (design):** `q.py ref R49 Q1`: R49 = 1.5k between `+2V5` and Q1.1 (B). Q1.2 (E) = GND. Q1.3 (C) → R83 2k → PWR_LED2 → +5V.
- **Evidence (calc):** (2.5 − 0.7) V / (1.5 mA / 15) = 1.8 V / 0.1 mA = **18 kΩ**, not 1.5 kΩ. The note's own formula gives a 12× larger resistor.
- **Fix:** Use 10k–18k as suggested in Q1-1, and correct the note.
- **Relation to existing:** This extends Q1-1 (clocks_discretes.md, NOTE, overdrive about 20×) and gives its cause. Do not count it separately if Q1-1 is kept.

### FE-7 — NOTE — ISO note "3.3V, 1.8V 500mA current limited" does not match the part
- **Ref / net:** U4 (MIC5219) OUT → `ISO`; U3 (TPS22919) OUT → `ISO`. Note text at MillerV2.kicad_sch l.6364.
- **Problem:** The 500 mA in the note is most likely the MIC5219's rated output: the datasheet field links to "MIC5219-500mA-Peak-Output…". However, the note calls it a current *limit*, which it is not.
- **Evidence (design):** U4.5 OUT and U3.6 OUT are both on `ISO` → J1.2. U4/U3 IN = +5V. No other current-limiting element is on `ISO` (`q.py net '^ISO$'`).
- **Evidence (spec):**
  - MIC5219.pdf p.6: "Current Limit ILIMIT — 700 (typ) 1000 (max) mA, VOUT = 0 V". So the 3.3/1.8 V path limits at 0.7–1.0 A, not 500 mA.
  - The 5 V path (U3) actually has the ~500 mA figure. TPS22919.pdf p.5: ISC = 30/500/900 mA when VOUT ≤ VSC (hard short), but 3 A typ when VOUT ≤ VIN − 1.5 V (p.13 §8.3.2).
  - Both are far above what an ISO 7816 card may draw. ETSI TS 102 221 V15.0.0 §5.2 (class B; `references/ts_102221v150000p.pdf`) only requires the terminal to "counteract spikes … with an amplitude of at most 60 mA". The steady-state maximum is in Table 6.4, which I did not re-read.
- **Fix:** Correct the note. If a real card-VCC current limit is intended (card short at insertion), it needs a dedicated limiter or a smart-card interface IC.
- **Relation to existing:** SYS-PWR-11 (short circuits, MIC5219 ≤ 1 A); V4/E5–E6 (ISO interface). This item is only the note correction.

Counts: ERROR 0 · WARNING 0 · CHECK 3 (FE-2, FE-4, FE-5) · NOTE 4 (FE-1, FE-3, FE-6, FE-7).

## 3. Schematic text notes that state design intent (verbatim, file:line) → DESIGN_INTENT / finding mapping

Symbol-internal text ("Pins:46", "IO North", …) and pure section titles are omitted.

| # | File:line | Quote | Maps to / question for designer |
|---|---|---|---|
| T1 | MillerV2.kicad_sch:6342 | "This Board uses an GateMate FPGA in combination with an USB PHY and ab ISO 7816 Interface to simulate an." | Sentence truncated. **Q:** Simulate *what*: a smart card (slave/card emulation) or a terminal? This decides U6/J1 direction and the slave-mode back-feed (U14U3-10). |
| T2 | MillerV2.kicad_sch:6342 | "Supports A2 as default configuration and A2 and A4 with some DNP changes. The footprints are the same." | Contradicts Value CCGM1A1 → V2/E3 (already reported). DESIGN_INTENT "A1/A2/A4" needs updating. |
| T3 | MillerV2.kicad_sch:6342 | "- Combine the two USB-C 5V LEDs into one" | Consistent: PWR_LED1 = +5V. PWR_LED2 (Q1) indicates +2V5. |
| T4 | MillerV2.kicad_sch:6342 | "- Power IC mit mehreren Buck convertern" / "-> buck for VDD_CORE" / "-> adj Buck for IO voltages" / "-> LDO for fixed 2V5 things: VDD_CLK, RAM" / "-> LDO for fixed 1V8 things: SRAM" / "-> LDO for fixed 3V3 things: RP2040USB" | FE-2, FE-3. DESIGN_INTENT power section should say "one buck plus three LDOs". |
| T5 | MillerV2.kicad_sch:6342 | "- PR2040 Flash did not work, replacement from Winbond did work" | FE-4 |
| T6 | MillerV2.kicad_sch:6342 | "- Fixed 5V Diode" | D2 → W14 (SS12 vs SOD-123) |
| T7 | MillerV2.kicad_sch:6342 | "- removed reset, header, 1nF caps" | **Q:** Was "reset" the Olimex supervisor U2 or RP-RST1? If it was RP-RST1, W18's "no RP2040 reset button" was deliberate. Was the "header" the SWD header? If so, the missing SWD (U7) was deliberate. |
| T8 | MillerV2.kicad_sch:6342 | "- Upgraded Interface to not reqire soldering to switch from master to slave and using a more common swich" | **Contradicts T10** ("If used as Master: Place all components", which implies slave = depopulate). **Q:** Is slave mode switched by firmware only? If so, U3/U4 must tolerate reader VCC on ISO (U14U3-10 back-feed). |
| T9 | MillerV2.kicad_sch:6364 | "- Supports 3 classes: A,B,C" / "- Different Supply Voltages: 5V, 3.3V, 1.8V" / "- three AS - Application Specific pins" / "- does not support +21V DC [Programming]" | E5 (class C vs TXB VCCA), V4 ("3.3V" should be 3.0 V class B). DESIGN_INTENT ISO item. |
| T10 | MillerV2.kicad_sch:6364 | "If used as Master: - Place all components - 5V direct pass though of the USB Voltage - 3.3V, 1.8V 500mA current limited - isoV0 and isoV1 never both high!" | FE-7. W12 (interlock is RTL-only by this note). The master/slave contradiction is in T8. |
| T11 | MillerV2.kicad_sch:6221 | ".55V" (stray text next to U4 ADJ / FB_I) | **Q:** Leftover? It matches no MIC5219 value (ADJ reference = 1.242 V, MIC5219 p.17). Delete it or explain it. |
| T12 | MillerV2.kicad_sch:6259 | "This checks +2V5 and Vcore as PG of Vcore enables +2V5 R=(+2V5 - VBE)/(I_LED/hFE) (2.5V-0.7V)/(1.5mA/15)=1.5kOHm" | Intent: PWR_LED2 = "+2V5 and VDD_CORE good" indicator. Arithmetic is wrong (FE-6 / Q1-1). |
| T13 | MillerV2.kicad_sch:6315 | "LVDS Diff. Pairs Zdiff=100 Ohms!" | J4 SerDes/SER_CLK → U1_power-11, J4-5 (layout requirement) |
| T14 | MillerV2.kicad_sch:2610/2620 | "1.8V" "(1.65V to 1.95V)" (PSRAM symbol text) | Intent: PSRAM on 1.8 V → MEM-1, E1 (+1V8 = 1.805 V) |
| T15 | DirtyJtag.kicad_sch:3718 | "Diode to prevent problems with the other USB-C jack" | Intent: OR-ing of J5/J2. Only J5 has a diode → W2 |
| T16 | DirtyJtag.kicad_sch:3761 | "IO is at 2.5V for interfacing with FPGA" | Intent: RP2040 IOVDD = 2.5 V (confirmed by netlist). Add to DESIGN_INTENT. |
| T17 | DirtyJtag.kicad_sch:3787 | "Requires a Flash that runs at 2V5" | FE-4 |
| T18 | DirtyJtag.kicad_sch:3801 | "IBEX JTAG external" (J3 block title) | Intent: J3 = external probe for the Ibex debug module, not for FPGA configuration → E7. DESIGN_INTENT should replace "ARM 10-pin … to the FPGA" (V5 side note: the pinout is not ARM-Cortex). |
| T19 | DirtyJtag.kicad_sch:3775 | "Notes: 1. RP2040 supports 5MHz to 15MHz crystals … 7. CLOCK GPOUTx …" | Generic RP2040 clock text copied in. No design intent beyond 12 MHz Y1 (W20). |
| T20 | FpgaMisc.kicad_sch:8216 | "Powergood pulls RST_N high per default. Reset Button can pull it low." | **Stated intent behind R76** (E2/W10). Relevant to the E2 fix: if R76 is replaced by a diode (Olimex D1 style), the diode only pulls *low*, so the pull-up R78 (10k → +2V5, now DNP) must be fitted. Otherwise RST_N relies on the internal 50 kΩ pull-up only. |
| T21 | FpgaMisc.kicad_sch:8164 | "POR_EN has an internal pull-down resistor and can be left open if not used" | W10 / U1_config (POR disabled deliberately) |
| T22 | FpgaMisc.kicad_sch:8151 | "Ball V15 is SER_RTERM1 in A2/A4!" | R77 DNP option → U1_power-10 |
| T23 | FpgaMisc.kicad_sch:8108 and Power.kicad_sch:11284 | "Note!: Take in mind that SerDes is not working when VDD_CORE = 0.9V (Low power mode), because VDDSER and VDDSER_PLL have got minimum working voltage: 0.95V!" | Note value 0.95 V ≠ DS1001 Table 4.2 p.158 "VDDSER 1.00 … 1.15 V", "VDDSER_PLL 1.00 … 1.15 V". So SerDes is also out of spec in **economy** mode (1.0 V − R81/R82 drop). See U1_power-6. Correct the note to 1.00 V. |
| T24 | FpgaIOs.kicad_sch:7314 | "Unequal Pins A1/A2/A4! Ball N18 is SER_RTERM3 in A4! Ball T18 is SER_RTERM2 in A4!" (+ "/SER_xX_x2/3 in A4!" labels on SB balls, "Free Bank" ×3) | Die-variant intent → U1_power-9. "Free Bank" = NA/NB/EB free for the user (EB → J4). |
| T25 | Power.kicad_sch:11376 | "Unequal Pins A1/A2/A4! Ball U16,V16,U14,V14 is here DNP for A2/A4, as 2nd SerDes interface is not used. Ball N16 is VDD_SER in A4!" | E3 (A1 needs U16 = GND), R40 option |
| T26 | Power.kicad_sch:11270 | "Needed only for RAM" (U9 +1V8) | FE-3 (also VDD_WC, J4.2) |
| T27 | Power.kicad_sch:11298 | "Needed only for the RP2040 USB Phy" (U13 +3V3) | FE-3 |
| T28 | Power.kicad_sch:11401 | "Needed for FPGA IOs, Flash and more" (U12 +2V5) | W7 |
| T29 | Power.kicad_sch:11312 | "fg:~1KHz" | FE-5 |
| T30 | Power.kicad_sch:11458 | "Vout=0.6*(1+Ra/Rb)" | U14 divider → W8 (math correct, TPS62A02A VFB 0.6 V) |
| T31 | Power.kicad_sch:11326/11338/11364/11389 | "Component side North/East/South/West edge" (VDD_CORE cap pairs C53/C58, C54/C59, C55/C60, C56/C61) | Placement intent for BGA decoupling (layout) |
| T32 | MillerV2.kicad_pcb:42262, 42437 (silk) | "based on GateMate A1-EVB", "GateMate Evboard V2" | FE-1 |
