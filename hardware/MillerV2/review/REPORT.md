# MillerV2 — Schematic & Pinout Review

branch MergingOlimex @ 78e9b9b + uncommitted edits; schematic saved 2026-12-07 23:04:25, PCB 23:04:29 (in sync) · 2026-12-07 · KiCad 10.0.8

**Ready to order: No – 2 errors** — 2 errors, both from the new LCSC numbers: U14 is the wrong package (E-11) and J2/J5 are a different connector with a different land pattern (E-12). The schematic itself is electrically ready and the PCB matches it. Also fill the missing LCSC numbers and clean the fields (W-18), and check the button land pattern (C-29).

Findings: 2 errors, 7 warnings, 23 checks, 24 notes

**Top risks**

1. E-11: U14 LCSC part is the SOT-23-6 TPS62A02APDDCR; the footprint is SOT-563 with a different pinout.
2. E-12: J2/J5 LCSC part is USB4215-03-A; the footprint is USB4216-03-A, and the land patterns differ.
3. W-18: LCSC numbers missing on IC1, U2, U10, U11, C82, Y1 (U1 consigned); some LCSC fields contain extra text or spaces.
4. C-29: button LCSC part (G-Switch) vs Würth footprint — compare land patterns.
5. Gateware rules for the ISO supply: never isoV0 and isoV1 together (W-07); isoV2 = Z for class B, 0 for classes C and A (C-05); wait ≈1 s after switching the card off.

## 1. Errors and warnings

### E-11 ERROR — U14 (LCSC C25687169) (VDD_CORE)

The LCSC number on U14 is TPS62A02APDDCR — the SOT-23-6 (DDC) package. Symbol and footprint are the SOT-563 (DRL) TPS62A02A. The DDC part does not fit the 1.6 × 1.6 mm footprint, and its pinout is different (e.g. EN is pin 4 on DRL but pin 1 on DDC, GND pin 1 vs 2, FB 5 vs 6, PG 6 vs 5). JLCPCB would place a part that cannot be soldered to this footprint.

**Fix:** Either put the LCSC number of TPS62A02ADRLR (SOT-563) on U14, or switch U14 to the SOT-23-6 footprint and DDC pin map (both 2 A, FPWM).  
*Evidence:* JLCPCB parts data for C25687169: “TPS62A02APDDCR, TSOT-23-6”; TPS62A02A.pdf §4 Device Comparison Table and Table 5-1 (pin numbers for SOT563-6 vs SOT23-6); netlist U14 footprint Package_TO_SOT_SMD:SOT-563. *(CONFIRMED (JLC data + datasheet))*

### E-12 ERROR — J2, J5 (LCSC C37616412) (USB)

The LCSC number on J2/J5 is GCT USB4215-03-A, but the footprint is USB4216-03-A. The two drawings have different land patterns: USB4216 has a 10.19 mm pad row, two Ø0.65 mm locating holes and four SMD shell pads; USB4215 has an 8.64 mm pad row and four oval through-hole slots for the shell tabs and no SMD shell pads. The ordered connector would not fit.

**Fix:** Use a USB4216-03-A (consigned if JLCPCB has none), or change both footprints to the USB4215-03-A layout (plated slots for the shell).  
*Evidence:* GCT drawings USB4215 and USB4216 (“Recommended PCB Layout”, both rev. 2024/2025); JLCPCB parts data for C37616412: “USB4215-03-A”; netlist J2/J5 footprint USB421603A. *(CONFIRMED (drawings))*

### W-07 WARNING — U3.6, U4.5; U1 isoV0/isoV1 (ISO)

Two card-supply sources (U3 5 V switch, U4 LDO) drive net ISO from independent FPGA pins with only a schematic note ("never both high") as interlock; both on puts 5 V on a class B/C card. Discharge only via the U4 divider R34+R35 = 53.6k into ≈7 µF (τ ≈ 0.38 s, 5 V → 0.4 V in ≈1 s).

**Fix:** Hardware interlock (e.g. U4 EN gated by ~isoV0), discharge FET, or a smart-card interface IC.  
*Evidence:* Netlist: ISO = U3.6 + U4.5; U3.ON = isoV0 (U1.G16), U4.EN = isoV1 (U1.G17). TPS22919.pdf p.5 (QOD); MIC5219.pdf. *(CONFIRMED with correction (V4: a slow discharge path exists))*

### W-11 WARNING — U14, C40–C61 etc. (VDD_CORE)

≈59 µF directly on VDD_CORE (17 × 2.2 µF + 22 µF, reduced from 102 µF at 21:28), plus 18.8 µF behind R39/R81/R82; TPS62A02A is characterized for 10–47 µF → loop stability uncharacterized.

**Fix:** Effective value at 1.1 V is close to nominal (low DC bias), so still above 47 µF: drop a few 2.2 µF or verify stability by load-step test on the prototype.  
*Evidence:* Netlist: VDD_CORE caps, none DNP. TPS62A02A.pdf p.13, Table 8-3 p.12. *(CONFIRMED (V2))*

### W-12 WARNING — U7.2 (GPIO0), U7.6 (GPIO4), U7.3 (GPIO1); J3.6–10 (IBEX_~{TMS}, IBEX_~{RESET}, IBEX_~{TCK})

The Ibex soft-JTAG lines go to both RP2040 GPIO0–4 and header J3. The shipped dirtyJtag.uf2 drives GPIO0 (UART0 TX) and GPIO4 (UART1 TX) push-pull, so an external probe on J3 fights the RP2040, and serial traffic toggles Ibex TMS/RESET.

**Fix:** Series 0 Ω DNP links (or resistors) on GPIO0–4, or rebuild firmware without UART on these pins, or move the Ibex JTAG to other balls.  
*Evidence:* Netlist: J3.6–10 = U7.2–6 = U1 SA balls. dirtyJtag.uf2 (pico SDK 1.5.1 build) + pico-dirtyJtag dirtyJtagConfig.h PIN_UART1_TX 4; TinyUSB board_init GPIO0 UART0 TX; RP2040.pdf p.232. *(CONFIRMED, downgraded from ERROR (V5))*

### W-13 WARNING — R10, U7.26 (RUN), U7.31 (GPIO20) (~{RST_FPGA}, JTAG_RST)

RP2040 RUN is tied to the FPGA reset via R10, so every FPGA reset also resets the programmer; GPIO20 (firmware FPGA-reset pin) is unconnected, so the host cannot reset the FPGA; no RP2040 reset button. Olimex has R(100R) on GPIO20 and a separate RP-RST button.

**Fix:** Move R10 from RUN to GPIO20; give RUN its own pull-up/button.  
*Evidence:* Netlist: R10 100 Ω U7.26↔~{RST_FPGA}; JTAG_RST single-pin net on U7.31. Olimex GateMateA1-EVB Rev C schematic (R20 on GPIO20, R52 NA). *(CONFIRMED (V5))*

### W-14 WARNING — U4.5 output caps (ISO)

For Vout < 3 V the MIC5219 datasheet asks for ≥22 µF output capacitance (start-up overshoot). +1V8 (24.6 µF) and +2V5 (≈37 µF) now meet it; ISO in class B/C (3.0 / 1.8 V) still has only ≈7 µF (C63 4.7 µF + C38 2.2 µF + C76 100 nF). All output caps are MLCC though the datasheet asks for ESR ≈1 Ω or less and warns about very low ESR.

**Fix:** Add ≈22 µF on ISO (mind U3 inrush in class A and the slower power-off, W-07), or accept and check the class C start-up on the prototype.  
*Evidence:* Netlist 21:28: ISO caps C38 2u2, C63 4u7, C76 100n; +1V8 C70 22u added; +2V5 C77 22u added. MIC5219.pdf p.13 §4.3. *(CONFIRMED (V6))*

### W-15 WARNING — U12 (+2V5)

SOT-23-5 thermal limit: (5 − 2.5) V × I with θJA 220 (170 with 1 in² copper) °C/W allows only ≈150–190 mA at 40 °C. +2V5 feeds all FPGA IO banks, VDD_CLK, RP2040 IOVDD, flash, oscillator, LEDs and J3.1/J4.1. Real load unknown.

**Fix:** Budget the +2V5 load; if > ≈150 mA, use a buck or a larger-package LDO.  
*Evidence:* MIC5219.pdf p.13 Table 4-1, p.14 Eq 4-2; netlist +2V5 loads (102 pins, incl. bank EA, U8 VCCA and the ISO pull-up R47). *(CONFIRMED (V6; load UNCERTAIN))*

### W-18 WARNING — IC1, U1, U2, U10, U11, Y1, C82, CFG_FAIL1, FPGA_RST2, buttons, CR1 (—)

LCSC numbers are now on 186 parts, and every one I could look up matches its value and package except U14 (E-11) and J2/J5 (E-12). Still missing: IC1 (TUSB1106PWR), U2 (ZD25WQ16C — the datasheet link already names C5353597), U10/U11 (LY68S3200SLT), C82 (2u2), and U1 (CCGM1A2, not stocked → consign). Y1’s LCSC field holds “ABRACON ABM8-272-T3” instead of a C-number. Several LCSC fields contain extra text or spaces (CFG_FAIL1/FPGA_RST2 “TJ-S1005CL4T5ALC2R-A5 C917184”, the three buttons “ C778166”, CR1 “C2442721 ”), which can break JLCPCB’s BOM matching. The ten resistor numbers C5558xxxx/C5627xxxx were not in the public JLCPCB parts mirror I could query, so their values are unverified.

**Fix:** Fill the missing C-numbers (e.g. JLCPCB has TUSB1106IPWRQ1 = C2671848, same TSSOP-16), clean the fields to a bare “C123456”, and check the ten resistor numbers in the JLCPCB BOM tool.  
*Evidence:* JLCPCB parts data (jlcsearch mirror) for all 38 distinct C-numbers; netlist 23:04 LCSC fields. *(CONFIRMED)*

## 2. Checks and notes (summary)

**Power and supplies**

- **C-02, N-01** VDD_CORE = 1.099 V (speed mode) — confirm; never fit R61 and R64 together; specify the divider as 1 %.
- **C-07** +5V budget ≈420–750 mA vs 500 mA USB default; no fuse or TVS; class A card may get < 4.5 V on J5 power.
- **C-21** SER_RTERM needs 200 Ω ±1 %; DS1001 gives VDD_SER max as 1.10 V and 1.15 V — confirm with Cologne Chip.
- **C-25, N-18** VDD_PLL/VDD_SER filters are 1 Ω + caps (≈34 kHz, the note says 1 kHz) — weaker than Olimex; optional ferrites.
- **N-06** RP2040 USB_VDD and ADC_AVDD have no own 100 nF; the two DVDD pins share one.
- **N-11** Q1 base drive ≈20× more than needed (R49 10k would do); BOM fields mix two manufacturers.

**ISO 7816 interface**

- **C-05, C-06** Gateware rules: isoV2 = Z for class B, 0 for classes C and A, never driven high; isoV0/isoV1 are held off by 10k until configuration.
- **C-10** J1 symbol is drawn counter-clockwise but the footprint is odd/even — document the cable; AS0/AS1 card contacts undocumented; no card detect.
- **N-17** U3 body diode: an externally powered device on J1.2 back-feeds +5V.
- **N-23** U15 symbol pins are “unspecified” (ERC sees nothing); keep the 1.8 V ISO setpoint ≥ 1.65 V for U8.

**USB**

- **N-24, N-25, N-26** Accepted by the designer: SOFTCON floats until configuration; J2 VBUS tied straight to +5V; VBUS now ≈13 µF nominal (probably within 10 µF effective).
- **C-18** No VBUS sensing on J2 for self-powered operation from J5.
- **C-08** No ESD/TVS on USB or headers (Olimex had none fitted either).
- **N-04** RP2040 USB series resistors are 33 Ω; 27 Ω is specified.

**Configuration, debug and headers**

- **C-03** Default DIP straps select SPI from the unfitted flash → CFG_FAILED; JTAG needs SW1+SW2 on — label the switch.
- **C-04** UART: FPGA R9 → RP2040 GPIO12 (UART0 TX) looks TX-to-TX — check against the firmware and LAB_GUIDE.
- **C-09, N-15** J3 (Ibex JTAG): ARM 10-pin pin-1 position and shroud orientation unverified; GNDDetect open.
- **C-29** Buttons: LCSC part G-Switch GT-TC048A-H025-L1 on a Würth WS-TASV footprint — same 4.2 × 3.2 mm body, land pattern unverified.
- **C-13** JTAG_LED is driven by both the FPGA and the RP2040 without a series resistor.
- **C-11, N-16** J4 exposes CLK0 (fights CR1), SerDes without AC coupling, the reset net and unprotected 2.5 V I/O; some differential pairs are split.
- **C-12** Eight single-pin labels (VGA_HSync/VSync, SUSPEND, RCV, Extern2/14, JTAG_RST/TRST) — remove or connect.
- **N-08** No SWD or rail test points for the RP2040.

**Clock and memory**

- **C-19, N-05, N-12** CR1 is 10 MHz but its symbol says 100 MHz and uses an Abracon land pattern; Y1 load caps 18 pF → 15 pF.
- **C-20, C-23, N-02** Flash must be ZD25WQ16CSIGT (works at 2.5 V), not the W25Q16JV the symbol names — set the MPN on U2 and U5.
- **C-14, N-14** Both PSRAMs share CE#/SCLK, so they only work in lockstep as one 8-bit memory; init sequence is harmless.
- **C-22** U2 /WP and /HOLD have no pull-ups (fine while QE = 0).

**Documentation and housekeeping**

- **C-24, N-09, N-19, N-20, N-21** Schematic notes, net names and title blocks are outdated (IO buck that no longer exists, rail notes, “current limit”, iso_ASO, “MillerV1”).
- **N-27** Power LED runs at ≈15 mA through R65 = 200 Ω (→ 1 kΩ); JTAG_LED2/3/4 are really CFG_DONE, power and user LEDs — rename.
- **N-03, N-07** Footprint libraries are not in the repo; no PWR_FLAGs (ERC noise); U1 symbol is the A1 variant.
- **C-16** DS1001 gives no VOH/VOL and no supply-order rule with POR off — bench-check.
- **INTENT-1, INTENT-2** DESIGN_INTENT.md was written by the reviewer — confirm card classes, J1/J4 use, rail loads and core mode; some schematic notes contradict each other.

## 3. Appendix

### Method and scope

- Snapshot 2026-12-07 23:04:25. All changes since the 2026-12-04 review are logged in verify/V7.md; everything fixed since then is listed in Appendix B.
- Scope: schematic, pinout and symbol↔footprint mapping of all 201 parts, netlist-based; layout out of scope.
- Method: Phase 0 scripted extraction (kicad-cli 10.0.8 netlist/ERC/BOM, PCB pad parity) → 12 per-component reviewers → 3 system reviewers → 6 adversarial verifiers + 1 fresh-eyes pass.
- DESIGN_INTENT.md was drafted by the reviewer from README/LAB_GUIDE/schematic notes; intent-dependent items are listed as CHECK.
- Symbol↔footprint: all symbol pins of all ICs map to matching pads.

### Parts reviewed

| Ref | Part | Datasheet | Status |
|---|---|---|---|
| U1 | Cologne Chip CCGM1A2 (FBGA-324) | GateMate_DS1001.pdf + pin list CSV | reviewed (3 agents: power, config, IO) |
| U7, Y1 | RP2040; Abracon ABM8-272-T3 | RP2040.pdf, RP2040_hw_design.pdf, ABM8-272-T3.pdf | reviewed |
| IC1 | TI TUSB1106PWR | TUSB1106.pdf (SCAS818E) | reviewed |
| U8 | TI SN74LVC2T45DCUR | sn74lvc2t45.pdf (SCES516N) | reviewed 2026-12-06 |
| U15 | TI SN74LVC2G07DBVR | sn74lvc2g07.pdf (SCES308M) | reviewed 2026-12-06 |
| U4, U9, U12, U13 | Microchip MIC5219YM5 | MIC5219.pdf (DS20006021A) | reviewed |
| U14, L3 | TI TPS62A02ADRL; Murata DFE252012F-1R0M | TPS62A02A.pdf (SLUSEG9E); L3: none | reviewed; L3 UNVERIFIED |
| U3 | TI TPS22919DCK | TPS22919.pdf (SLVSEN5B) | reviewed |
| U10, U11 | Lyontek LY68S3200SLT | LY68S3200SLT.pdf (Rev 1.2) | reviewed |
| U2, U5 | Zetta ZD25WQ16C; W25Q16 (DNP) | ZD25WQ16C.pdf; W25Q16JV.pdf (Rev D) | reviewed |
| CR1 | ECS-TXO-3225MV-100 | ECS-TXO-3225MV.pdf | reviewed |
| D2 | SS12 / B5819W (SOD-123) | SS12_Vishay.pdf (SMA only) | reviewed; B5819W UNVERIFIED |
| Q1 | MMBT2222A (SOT-23) | MMBT2222A.pdf (Diodes DS30041 Rev 18-2) | reviewed; JSMSEMI part UNVERIFIED |
| J2, J5 | GCT USB4216-03-A | USB4216-03-A_GCT.pdf | reviewed |
| J3 | Samtec FTSH-105-01-L-DV-K | FTSH-105-01-L-DV-K.pdf (catalog) | reviewed; pin-1/shroud UNVERIFIED |
| J1, J4 | generic 2.54 mm headers | — | reviewed (pinout vs netlist) |
| LEDs (7), FPGA_BUT1, FPGA_RST1, RP-BOOT1, CFG_SET1 | 0402 LEDs; Würth 434133025816; DSHP04TS-S | none available | reviewed electrically; mechanical pinout UNVERIFIED |
| R, C (161) | passives | — | checked in context of the ICs they serve |
| MH1–MH4 | mounting holes | — | not reviewed |

### Datasheets used

| File | Source | Revision |
|---|---|---|
| ABM8-272-T3.pdf | https://abracon.com/datasheets/ABM8-272-T3.pdf | Rev B |
| MIC5219.pdf | https://ww1.microchip.com/downloads/en/DeviceDoc/MIC5219-500mA-Peak-Output-LDO-Regulator-DS20006021A.pdf | DS20006021A |
| TPS22919.pdf | https://www.ti.com/lit/ds/symlink/tps22919.pdf | — |
| TPS62A02A.pdf | https://www.ti.com/lit/ds/symlink/tps62a02a.pdf | SLUSEG9E (Jun 2024) |
| ECS-TXO-3225MV.pdf | https://ecsxtal.com/store/pdf/ECS-TXO-3225MV.pdf | — |
| TXB0108.pdf | https://www.ti.com/lit/ds/symlink/txb0108.pdf | SCES643L (Feb 2026) — part removed, kept for resolved items |
| USB4216-03-A_GCT.pdf | https://gct.co/files/drawings/usb4216.pdf | drawing, PDF mod. 2025-07-28 |
| GateMate_DS1001.pdf | https://colognechip.com/docs/ds1001-gatemate1-datasheet-latest.pdf | DS1001 "latest" (PDF dated 2026-11-17) |
| RP2040.pdf | https://datasheets.raspberrypi.com/rp2040/rp2040-datasheet.pdf | PDF dated 2026-11-19 |
| SS12_Vishay.pdf | https://www.vishay.com/docs/88746/ss12.pdf | Vishay 88746 |
| RP2040_hw_design.pdf | https://datasheets.raspberrypi.com/rp2040/hardware-design-with-rp2040.pdf | PDF dated 2026-08-20 |
| W25Q16JV.pdf | https://www.winbond.com/resource-files/w25q16jv%20spi%20revd%2008122016.pdf | Rev D |
| FTSH-105-01-L-DV-K.pdf | https://suddendocs.samtec.com/catalog_english/ftsh_smt.pdf | Samtec catalog page |
| MMBT2222A.pdf | https://www.diodes.com/assets/Datasheets/ds30041.pdf | — |
| ZD25WQ16C.pdf | https://atta.szlcsc.com/upload/public/pdf/source/20230227/377F8688CFA586E30BAF3C1DACB7B6CC.pdf | PDF dated 2022-12-21 |
| LY68S3200SLT.pdf | https://datasheet.lcsc.com/datasheet/pdf/f181a6134f23b74ac675bd9263d5401f.pdf?productCode=C261882 | Rev 1.2 |
| sn74lvc2t45.pdf | https://www.ti.com/lit/ds/symlink/sn74lvc2t45.pdf | SCES516N (Jun 2024) |
| sn74lvc2g07.pdf | https://www.ti.com/lit/ds/symlink/sn74lvc2g07.pdf | SCES308M (Nov 2026) |
| TUSB1106.pdf | references/tusb1106.pdf (repo) | SCAS818E (Sep 2010) |
| ts_102221v150000p.pdf | references/ (repo) | ETSI TS 102 221 V15.0.0 |
| usb_20.pdf | references/ (repo) | USB 2.0 spec |
| GateMateA1-EVB_Rev_C.pdf | references/ (repo) | Olimex reference schematic |
| ISO_7816-3_2006.pdf | ~/Downloads (not in repo) | ISO/IEC 7816-3:2006 |

### Unverified

- Würth 434133025816 push buttons and DSHP04TS-S DIP switch: no datasheet obtained (mechanical pin pairing taken from footprint only).
- Murata DFE252012F-1R0M (L3): Isat not verified.
- B5819W (actual D2 part) and JSMSEMI MMBT2222A (actual Q1 part): only substitute datasheets.
- LED forward voltages: no LED MPN; values assumed.
- GateMate VOH/VOL and supply-order rules with POR disabled: not in DS1001.
- A4 die option (R16–R19, R40): no A4 datasheet.
- Coverage script (scripts/coverage.py --strict): every non-passive part has a component review; every symbol pin has its own status row except 67 U1 GND balls, which are covered by an explicit enumerated "70 GND balls, all OK" group row in the U1 power review.

### Refuted findings

- **R-1** Schematic/PCB desync on /CFG_FAILED (PCB net "{slash}CFG_FAILED"). — Only an escaping difference: the schematic label is stored as "{slash}CFG_FAILED"; both sides connect exactly U1.V2 and R51.1 (U1_config review).
- **R-2** VDD_CORE = 1.199 V (initial rails.md). — R64 is DNP; fitted divider gives 1.099 V. rails.md script corrected.
- **R-3** VDD_CORE out of spec with 5 % resistors (1.036–1.169 V). — 3.01k/6.04k are E96 values → 1 % parts; 1.073–1.126 V is in spec (V2). Kept as N-01.
- **R-4** "Olimex has a diode (1N5819) at the R76 position." — In the Olimex design that 1N5819 discharges the delay network of an HX7027 supervisor; it is not between power-good and reset (V1). The proposed diode fix stands on its own.
- **R-5** ISO rail has no discharge path. — The U4 divider R34/R35 discharges ISO (τ ≈ 2 s with proposed values) (V4). W-07 kept with correction.
- **R-6** J2/J5 symbol pins A9/B9/A12/B12 have no footprint pad. — GCT USB4216 shares those contacts with A4/B4/A1/B1 pads; expected (V3).
- **R-7** Project fp-lib-table points to non-existent libary/.pretty. — True at the review snapshot (committed file and 23:28 export); fixed by a later edit (23:38) that points to Library/Library.pretty. Remaining reproducibility issue kept as N-03 (V6).
- **R-8** MIC5219 equation in the "traditional" form Vout = 1.242·(1+R1/R2). — Datasheet Eq 4-14 (p.17) is Vout = 1.242·(R2/R1+1) with R1 = OUT→ADJ because the bandgap is referenced to OUT; confirmed by two reviewers, the V1 verifier and the lead.

### ERC summary

| Severity | Type | Count |
|---|---|---|
| warning | lib_symbol_issues | 278 |
| warning | endpoint_off_grid | 17 |
| error | power_pin_not_driven | 12 |
| warning | similar_labels | 8 |
| warning | footprint_link_issues | 8 |
| warning | isolated_pin_label | 8 |
| warning | pin_to_pin | 6 |
| warning | ground_pin_not_ground | 4 |
| error | pin_to_pin | 1 |
| warning | unconnected_wire_endpoint | 1 |
| warning | lib_symbol_mismatch | 1 |

- ERC "clean" is not proof: e.g. IC1 symbol pins are all passive, so ERC checked nothing on the TUSB1106.
- 278 lib_symbol_issues: OLIMEX_* symbol libraries not in the project tables.
- 8 similar_labels: ISO_RST/ISO_CLK local labels vs iso_rst/iso_clk globals (case only; deliberate per DESIGN_INTENT).
- 6 pin_to_pin warnings: U15 pins are "unspecified" (N-23).
- 12 power_pin_not_driven: 8 are missing PWR_FLAGs (N-07), 4 are U1 U14/U16/V14/V16, which the A1-style symbol calls GND but which are open SER1 pins on the CCGM1A2 (correct, N-07).
- pin_to_pin error U3.OUT ↔ U4.OUT = W-07.

### Full detail of checks and notes

| ID | Severity | Ref.Pin | Net | Problem | Evidence | Fix |
|---|---|---|---|---|---|---|
| C-02 | CHECK | R53/R54/R61/R64 (U14 FB) | VDD_CORE | VDD_CORE = 1.099 V (R64 DNP) = speed mode (DS1001 1.05–1.15 V). Is speed mode intended? R61 and R64 must never both be fitted (≈1.2 V ≈ abs max). | TPS62A02A.pdf p.5 (VFB); DS1001 Table 4.2 p.158; verify/V2.md. | Confirm mode; mark "fit R61 OR R64"; specify 1 %. |
| C-03 | CHECK | CFG_SET1, U1 CFG_MD0–3 | /FpgaMisc/CFG_MD0..3 | Default straps (all switches off) = 0000 = SPI active from the DNP flash U5 → CFG_FAILED; JTAG config needs 1100 (SW1+SW2 on; SW1 drives MD3). The FPGA SPI bus has no master fitted, so only JTAG configuration via the RP2040 is possible. | DS1001 p.148 mode table; netlist CFG_MD pulls 10k to GND + DIP to +2V5. | Confirm intended default mode and label the DIP switch. |
| C-04 | CHECK | U1.R9/T9 ↔ U7.15/16 (GPIO12/13) | DBG-UART_TX/RX | UART direction: FPGA R9 → RP2040 GPIO12 (UART0 TX). LAB_GUIDE says R9 = FPGA TX → TX-to-TX unless firmware uses PIO. Wiring is identical to Olimex. | Netlist; RP2040.pdf GPIO function table; software/LAB_GUIDE.md. | Confirm against the dirtyJtag firmware and fix LAB_GUIDE/constraints. |
| C-05 | CHECK | R32, U1 isoV2 | isoV2, /FB_I | isoV2 selects the ISO class through R32: Z → 3.03 V (class B), low → 1.80 V (class C). It must never be driven high (≈3.5 V, simulated). In class A (U3 on, ISO = 5 V) the ADJ node sits at 2.95 V with isoV2 = Z, above the 2.9 V input limit of the 2.5 V bank. | MIC5219.pdf Eq 4-14; GateMate_DS1001.pdf p.161 Table 4.5; verify/iso_ldo_sim.cir (Z 3.037 V, low 1.805 V, class A ADJ 2.95 V Z / 1.55 V low). | Gateware: isoV2 = Z for class B, 0 for class C and for class A. |
| C-06 | CHECK | U3.3 (isoV0), U4.3 (isoV1), R29, R26 | isoV0, isoV1 | isoV0 drives the TPS22919 ON pin (VIH ≥ 1.0 V) and isoV1 the MIC5219 EN (≥ 2.0 V) from the 2.5 V bank EA — both fine. Before configuration both rely on R29/R26 10k to GND against any internal FPGA pull-up. | TPS22919.pdf p.5; MIC5219.pdf p.7; netlist R26/R29 10k → GND. | Confirm the FPGA IO default state (weak pull-up would give ≈ 1/5 of the bank voltage across 10k — below both thresholds). |
| C-07 | CHECK | +5V budget, D2 | +5V | Total +5V load vs 500 mA USB default: datasheet-based ≈420–460 mA incl. a 500 mA core; DESIGN_INTENT assumptions ≈710–750 mA exceed it. No fuse/TVS/overvoltage protection; class A card gets raw VBUS minus D2 drop (may fall below 4.5 V on J5 power). | Current budget (system/power.md) from datasheet supply currents; usb_20.pdf §7.2.1; SS12_Vishay.pdf p.2 (Vf). | Confirm real loads; add a polyfuse/TVS; consider USB-C 1.5 A advertisement. |
| C-08 | CHECK | J2, J5, J1, J3, J4 | — | No ESD/TVS on USB D±/VBUS/CC (J5 goes straight to RP2040, 2 kV HBM) or on headers. Olimex also had none fitted. | Netlist; RP2040.pdf p.592 Table 644 (2 kV HBM); TUSB1106.pdf p.1. | Decide if ESD arrays are wanted for a lab board. |
| C-09 | CHECK | J3 | IBEX_* | J3 carries the Ibex soft-core JTAG (bank SA), not the FPGA config JTAG. Reviewers disagree whether the FTSH pad numbering puts signals on the standard ARM 10-pin positions; -K shroud orientation unverified (Samtec drawing lacks pin 1). | Netlist J3.6–10 ↔ U1 SA balls / U7.2–6; FTSH-105-01-L-DV-K.pdf (no pin-1 drawing); PCB pad coordinates (connectors review) vs V5 verifier. | Check J3 pad 1 vs ARM 10-pin pinout on the PCB. |
| C-10 | CHECK | J1 | /ISO_*, iso_ASO, iso_AS1 | J1 symbol is drawn counter-clockwise, the 2×4 header footprint is odd/even: physically pin 1 (GND) is opposite pin 2 (card VCC) — a cable built from the drawing is wrong. New mapping 1 GND, 2 VCC, 3 CLK, 4 RST, 5 I/O, 6 AS0, 7 AS1, 8 GND; which card contacts AS0/AS1 go to is not documented; no card-detect. | Netlist J1; KiCad PinHeader_2x04 footprint (odd/even numbering); ts_102221v150000p.pdf contact list (C1–C8). | Redraw J1 as odd/even; document the cable (J1 pin ↔ card contact). |
| C-11 | CHECK | J4 | CLK0, SER_*, ~{RST_FPGA}, Extern* | J4: CLK0 is also routed to J4.27 through 100 Ω while CR1 OE is hard-tied on (external driver fights the oscillator); SerDes lines without AC coupling; reset exposed (SPI_FWD no longer on J4.23 — now GND); 2.5 V bank EB I/O unprotected (VIN max 2.9 V); +2V5 and +1V8 on adjacent pins. | Netlist J4; DS1001 p.161, p.169. | Confirm J4 usage and mating hardware. |
| C-12 | CHECK | U1, U7 | VGA_HSync, VGA_VSync, SUSPEND, RCV, Extern2, Extern14, JTAG_RST, JTAG_TRST | Eight single-pin labels: leftovers from V1/Olimex or missing connections? (JTAG_RST: see W-13.) | nets.md single-pin list; ERC isolated_pin_label. | Remove or connect. |
| C-13 | CHECK | U1.R14, U7.37 (GPIO25) | JTAG_LED | JTAG_LED is driven by both the FPGA and the RP2040 with no series resistor → output contention possible. | Netlist. | Add series resistor or remove one driver. |
| C-14 | CHECK | U10, U11 | PSRAM_CS#, PSRAM_SCLK | Both PSRAMs share CE# and SCLK (one ball) → only usable in lockstep as one 8-bit memory. Intended? | Netlist; LY68S3200SLT.pdf. | Confirm. |
| C-16 | CHECK | U1 (all IO), U7 | — | GateMate DS1001 gives no numeric VOH/VOL; FPGA→RP2040/PSRAM/PHY level margins and the supply-order requirement with POR disabled are UNVERIFIED. | GateMate_DS1001.pdf p.161 Table 4.5 (input thresholds only, no VOH/VOL), p.28. | Bench-check levels; ask Cologne Chip. |
| C-18 | CHECK | J2 | VBUS | No VBUS detection for the J2 device port (self-powered device should sense VBUS to control SOFTCON). | usb_20.pdf §7.1.5; TUSB1106.pdf. | Add a VBUS divider to an FPGA pin if self-powered operation from J5 is intended. |
| C-19 | CHECK | CR1 | CLK0 | CR1 is 10.000 MHz (ECS code -100), symbol name says 100 MHz; GateMate PLL reference range not found in DS1001. | ECS-TXO-3225MV.pdf p.2. | Confirm 10 MHz; fix symbol name. |
| C-20 | CHECK | U5 (DNP) | +2V5 | If U5 is ever fitted it must be a 1.65–3.6 V part (ZD25WQ16C), not the W25Q16JV its symbol suggests (2.7–3.6 V). | W25Q16JV.pdf p.57; ZD25WQ16C.pdf. | Fix U5 value/MPN. |
| C-21 | CHECK | R20, U1.V12 | Net-(U1A-SER_RTERM) | SER_RTERM must be 200 Ω ±1 %; VDD_SER max is given inconsistently in DS1001 (1.10 V vs 1.15 V) while VDD_SER is fed from VDD_CORE (1.099 V). | DS1001 p.159. | Specify 1 %; confirm VDD_SER limit with Cologne Chip. |
| C-22 | CHECK | U2 | — | U2 /WP and /HOLD have no pull-ups (QE = 0 at delivery, same as reference designs). | ZD25WQ16C.pdf p.10 (QE default 0); netlist U2.3/U2.7. | Acceptable if quad mode is never enabled without firmware control. |
| C-23 | CHECK | U2 | +2V5 | Procurement risk on U2: the symbol is Winbond W25Q16JVSS, the root-sheet change log says "replacement from Winbond did work", and the V1 BOM lists W25Q16JVSSIQ, yet W25Q16JV needs 2.7–3.6 V and U2 sits on +2V5. U2 has no MPN. | Netlist U2 lib Memory_Flash:W25Q16JVSS, value ZD25WQ16C; W25Q16JV.pdf p.5/p.57; ZD25WQ16C.pdf (1.65–3.6 V); schematic note (fresh_eyes T-table). | Set MPN ZD25WQ16CSIGT and add "do not substitute W25Q16JV". |
| C-24 | CHECK | U12, U14 | +2V5 | The schematic change log describes an "adj Buck for IO voltages" / multi-buck PMIC and RAM on 2V5; the netlist has one buck (VDD_CORE) and all IO banks on the U12 LDO (cause of W-15), RAM on +1V8. | Schematic text notes vs netlist (verify/fresh_eyes.md FE-2). | Update notes or reinstate the IO buck. |
| C-25 | CHECK | R39, C47, U1.P16 | /Power/VDD_PLL | Note says VDD_PLL filter corner "fg ~1 kHz", but R39 = 1 Ω with C47 = 4.7 µF gives ≈34 kHz. | Netlist R39 1 Ω, C47 4.7 µF; fc = 1/(2π·1·4.7µ) ≈ 33.9 kHz. | Confirm intended filtering (DS1001 PLL supply noise requirement). |
| C-29 | CHECK | RP-BOOT1, FPGA_BUT1, FPGA_RST1 (LCSC C778166) | — | The LCSC part for the three buttons is a G-Switch GT-TC048A-H025-L1 (SMD 4.2 × 3.2 mm), while the footprint is the Würth 434133025816 WS-TASV (J-bend). Same body size, but I could not get the G-Switch land pattern, so the pad match is unverified. | JLCPCB parts data C778166; Würth 434133025816 datasheet; G-Switch drawing not obtainable. | Compare the two land patterns in the JLCPCB/EasyEDA footprint before ordering, or order the Würth part. |
| N-01 | NOTE | R53/R54/R61/R64 | VDD_CORE | Divider tolerance: with 1 % (E96 values) VDD_CORE = 1.073–1.126 V, in spec; state 1 % explicitly in BOM. | TPS62A02A.pdf p.5 (VFB 591–609 mV); GateMate_DS1001.pdf p.158 Table 4.2; calculation verify/V2.md. | Specify 1 %. |
| N-02 | NOTE | U2 | — | U2 value lacks package code; footprint is 208 mil → MPN ZD25WQ16CSIGT (matches linked LCSC C5353597). | ZD25WQ16C.pdf p.82 | Set MPN. |
| N-03 | NOTE | fp-lib-table, U1, U15, LovelyLittleLibary parts | — | Footprints are not reproducible from the repo (BGA-324 in no library, OLIMEX_IC-FP not in any table, LovelyLittleLibary only in the user's global table). Fab outputs are fine: all footprints are embedded with pads in the .kicad_pcb. | MillerV2.kicad_pcb (192 embedded footprints with pads); fp-lib-table; ~/.config/kicad/10.0/fp-lib-table (verify/V6.md). | Add libraries to the repo/project tables. |
| N-04 | NOTE | R6, R7 | /Debugger/D+, D− | RP2040 USB series resistors 33 Ω vs 27 Ω specified (Olimex uses 27 Ω); FS USB tolerates it. | RP2040.pdf p.13; RP2040_hw_design.pdf §2.4.1 | Use 27 Ω. |
| N-05 | NOTE | C6, C7, Y1 | XIN/XOUT | Y1 CL = 10 pF, load caps 18 pF → CL,eff ≈ 12 pF (≈ −15…−45 ppm, fine for USB); Olimex used a 20 pF crystal with the same caps. | ABM8-272-T3.pdf p.1; RP2040_hw_design.pdf p.11 | Use 15 pF. |
| N-06 | NOTE | U7.43, U7.48, U7.23/50 | +3V3, +1V1 | No dedicated 100 nF on RP2040 USB_VDD / ADC_AVDD; the two DVDD pins share one 100 nF. | RP2040_hw_design.pdf p.8–9 | Add 100 nF each. |
| N-07 | NOTE | schematic | — | No PWR_FLAG anywhere: 8 of 12 "power pin not driven" ERC errors are rail-flag noise. The other 4 (U1 U14/U16/V14/V16) and the 4 ground_pin_not_ground warnings come from the A1-style symbol naming these balls GND; on the CCGM1A2 they are SER1 signal pins and must stay open (R41–R44 DNP is correct). | erc.md; GateMate_DS1001.pdf p.168. | Add PWR_FLAGs; optionally rename the four U1 pins to their A2 functions. |
| N-08 | NOTE | U7 | SWD | RP2040 SWD and rail test points are not brought out (Olimex had SWD). | Netlist | Add pads. |
| N-09 | NOTE | IC1, U1, J1 | TranFTCO_N, iso_ASO | Misleading names: TUSB1106 pin 2 "SO_FTCO_N" is SOFTCON (active high), pin 9 garbled; net iso_ASO uses the letter O (AS0 intended); ISO note still says "three AS pins", only AS0/AS1 remain. | TUSB1106.pdf p.4 | Rename. |
| N-11 | NOTE | Q1, R49 | Net-(Q1-B) | Q1 lights PWR_LED2 when +2V5 is up; base drive ≈1.2 mA (≈20× needed); BOM fields mix Nexperia datasheet with JSMSEMI LCSC part. | MMBT2222A.pdf p.4 (hFE/VCE(sat)); netlist R49 1.5k, R83 2k. | Optional: R49 10k; align fields. |
| N-12 | NOTE | CR1 | — | CR1 symbol name "Oscillator-100MHZ_TXC-7W" and Abracon ASE land pattern used for an ECS part; single 100 nF decoupling. | ECS-TXO-3225MV.pdf p.1 Fig 1 (pad layout); netlist CR1 decoupling. | Clean up. |
| N-14 | NOTE | U10, U11 | PSRAM_* | PSRAM SCLK/data are not held low during the 150 µs init; harmless because CE# is pulled up. | LY68S3200SLT.pdf p.3 | — |
| N-15 | NOTE | J3.5 | — | J3 GNDDetect (std pin 9) unconnected. | Netlist: J3.5 unconnected; ARM 10-pin pin 9 = GNDDetect. | Optional. |
| N-16 | NOTE | J4 | SER_*, Extern* | Several J4 differential pairs are split or on non-adjacent pins. | Netlist J4 pin ↔ U1 A/B ball pairs; GateMate_DS1001.pdf pin list (A/B pairs). | Optional. |
| N-17 | NOTE | U3 | ISO | TPS22919 body diode conducts OUT→IN: an externally powered device on J1.2 would back-feed +5V. | TPS22919.pdf p.12 Functional Block Diagram (body diode, no reverse blocking); netlist J1.2 = ISO. | Document. |
| N-18 | NOTE | R39, R81, R82 | VDD_PLL, VDD_SER_PLL, VDD_SER | PLL/SerDes supply filtering reduced vs the Olimex reference (1 Ω + caps only). | GateMate_DS1001.pdf p.131 (VDD_PLL/VDD_SER supply); Olimex GateMateA1-EVB Rev C schematic. | Optional ferrites. |
| N-19 | NOTE | title blocks | — | Root sheet title block says "MillerV1", Rev C, Olimex URL; sheets 2–5 have no title/date/revision; PCB says "Miller Project" V2. | schematic.pdf | Update title blocks. |
| N-20 | NOTE | notes at U13, U9 | +3V3, +1V8 | Notes "Needed only for the RP2040 USB Phy" (+3V3) and "Needed only for RAM" (+1V8) are wrong: +3V3 also feeds RP2040 VREG_VIN and TUSB1106; +1V8 also feeds FPGA bank WC and J4.2. | Netlist rail loads (rails.md). | Correct notes. |
| N-21 | NOTE | note at U4 | ISO | ISO note calls 500 mA a "current limit"; MIC5219 current limit is 700 mA typ / 1000 mA max. | MIC5219.pdf p.6 (current limit 700 mA typ / 1000 mA max). | Correct note. |
| N-23 | NOTE | U15, U8.8 | — | U15 symbol (LovelyLittleLibary) has all pins "unspecified" and no datasheet/MPN field, so ERC checks nothing on it. U8 VCCB minimum is 1.65 V while class C allows 1.62 V — keep the ISO 1.8 V setpoint ≥ 1.65 V incl. tolerance. | ERC pin_to_pin warnings U15; sn74lvc2t45.pdf p.4 §5.3; ts_102221v150000p.pdf Table 5.9. | Set pin types and fields; check the U4 1.8 V tolerance. |
| N-24 | NOTE | IC1.2 (SOFTCON) | TranFTCO_N | Accepted by the designer: SOFTCON has no pull-down. Until the FPGA is configured it floats, so the TUSB1106 may connect the 1.5 kΩ D+ pull-up and the host sees an attach it gets no answer to ("device not recognized"); the PHY does not drive D± because ~OE is now pulled high (R56 100k). | Netlist (21:10): R56 100k +2V5 → Tran~{OE}; TranFTCO_N only IC1.2 ↔ U1. TUSB1106.pdf Table 1 / function table. | Optional: 100k pull-down on SOFTCON. |
| N-25 | NOTE | J2.A4/B4, D2 | +5V | Accepted by the designer (2026-12-06): J2 VBUS stays tied to +5V without a diode. Powered from J5 the board drives ≈4.5 V back onto the J2 host’s VBUS; with both cables in the same laptop the two ports are paralleled through D2. Designer prefers no diode drop on the J2 path. | Netlist: +5V = J2.A4/A9/B4/B9 + D2.K; D2.A = J5 VBUS. usb_20.pdf §7.2.1. | None (design decision). |
| N-26 | NOTE | C33, C36, C64, C75, C78, C84, C91, C92 | +5V | VBUS capacitance after the 22:11 change: 6 × 2.2 µF + 2 × 100 nF = 13.4 µF nominal, roughly 6–8 µF effective at 5 V in 0402 — now probably inside the USB 2.0 10 µF attach limit. Earlier the designer had accepted exceeding it (2026-12-06). | usb_20.pdf §7.2.4.1; netlist 22:11. | None (design decision). |
| N-27 | NOTE | JTAG_LED2/3/4, R65 | +5V, CFG_DONE, FPGA_LED | LED housekeeping after the 22:01 rework: the power LED JTAG_LED3 (yellow) runs from +5V through R65 = 200 Ω → ≈15 mA in an 0402 LED and ≈45 mW in an 0402 resistor (typ. 62.5 mW rating) — very bright and warm; the FPGA-pin LEDs get ≈2.5–2.7 mA, which is fine (CFG_DONE push-pull 12 mA, CFG_FAILED_N open-drain with internal pull-up, DS1001 p.142/143). Designators JTAG_LED2 (CFG_DONE), JTAG_LED3 (power) and JTAG_LED4 (FPGA user LED) no longer describe their function. | Netlist 22:01; DS1001 pin table p.142, Table 3.3 p.143. | R65 ≈1 kΩ (≈3 mA); rename the LEDs (e.g. CFG_DONE1, PWR_LED1, FPGA_LED1). |

## 4. Changes since the previous review

| ID | Was | How resolved |
|---|---|---|
| W-16 | D2 value/datasheet SS12 (SMA) did not match the SOD-123 footprint and LCSC part. | 23:04: D2 = B5819W, LCSC C84354 (B5819W-TP, SOD-123), datasheet link updated. |
| C-28 | U14 input cap C65 replaced by C91/C92 (2 × 2.2 µF). | 23:04 PCB: C91/C92 placed 2.9 / 3.9 mm from U14. |
| C-15 | L3 saturation current unknown. | LCSC data for C435392 (DFE252012F-1R0M): 3.3 A / 4.7 A, above the 2 A converter rating. |
| W-20 | Reset button only pulled ~RST_FPGA to ≈0.6 V against the 200 Ω reset-LED path (RP2040 RUN VIL 0.7 V). | 22:11: R1 1k → 100 Ω → ≈0.19–0.22 V while pressed, reset LED ≈1.5–1.9 mA (verify/rstbtn_sim.cir with R1 = 100). |
| E-10 | CFG_FAIL1/FPGA_RST2/FPGA_LED1 anodes on +5V back-drove 2.5 V FPGA pins (reset node 3.06 V). | 22:01: CFG_FAIL1 and FPGA_RST2 anodes back on +2V5 with 200 Ω, FPGA user LED now yellow on +2V5 with 200 Ω; the power LED moved to +5V/GND. Side effect on the reset-button level → W-20. |
| C-27 | R77 200 Ω fitted on V15 although SerDes 1 is unused on the CCGM1A2. | 21:28: R77 DNP (V15 open, DS1001 p.168 Case 2). |
| W-17 | Green LEDs on +2V5 through 2 kΩ effectively dark. | 21:28: CFG_DONE LED now yellow (≈0.3 mA, dim but visible); FPGA_LED1/CFG_FAIL1/FPGA_RST2 anodes moved to +5V — which creates E-10. |
| W-01 | TUSB1106 ~OE/SOFTCON/SUSPND floating before FPGA configuration (PHY could drive D±). | 21:10: R56 100k pull-up on ~OE, R55 100k pull-up on SUSPND → PHY outputs off until configured. SOFTCON pull-down deliberately left out (N-24). |
| W-06 | USB-C shell pads of J2/J5 numbered "0" with no net. | 21:12 PCB: shell pads renamed SH and connected to GND. |
| E-03 | U1 value "CCGM1A1/2/4" did not define the die; population is die-specific. | 20:49: U1 = CCGM1A2. R41–R44 DNP (U14/U16/V14/V16 open) is correct for A2 with SerDes 1 unused (DS1001 p.168 Case 2). Remaining R77 question → C-27. |
| C-01 | Which die is the production build? | CCGM1A2 (20:49). |
| W-04 | U13 EN fed through 100k (EN may fall below 2.0 V on J5 power). | 20:49: R69 = 10k → EN ≥ 4.25 V − 10 kΩ·25 µA = 4.0 V (MIC5219.pdf p.7). |
| N-13 | R55 (+2V5) / R56 (+1V8) VCC(I/O) selection could short the rails. | 20:49: R56 removed, IC1 VCC(I/O) tied to +2V5; R55 is now the 100k SUSPND pull-up. |
| E-04 | USB device pull-up R36 fitted on D−, D+ pull-up R33 DNP → low-speed enumeration. | 20:28: R33 fitted (VPU → J2 D+ A6/B6), R36 DNP. Full-speed attach as the gateware expects (TUSB1106 VPU switched by SOFTCON — see W-01 for its default state). |
| E-09 | ISO divider (R34/R35/R32 = 22k/10k/15.3k) could not produce class B (Z 1.81 V, low 1.59 V, high 2.58 V). | 20:14: R35 = 31.6k, R32 = 14.3k → isoV2 Z 3.03 V (class B), low 1.80 V (class C), simulated in verify/iso_ldo_sim.cir. Class A gateware rule kept as C-05. |
| E-07 | U15 on +2V5 (VIH 1.7 V) cannot read class C card I/O highs. | 20:14: U15.5 and C83 on +1V8 → VIH = 0.65·1.8 ≈ 1.17 V; U8, R47 and bank EA stay on +2V5. 1A accepts the 2.5 V FPGA drive, 2Y is pulled to +2V5 (inputs/outputs 5.5 V tolerant, no back-feed into +1V8). |
| E-01 | MIC5219 dividers in the traditional orientation (+1V8 = 3.97 V, +3V3 = 1.99 V, ISO 3.97/2.10 V). | 19:49: R57/R58 = 22k/10k → +1V8 1.807 V; R70/R71 = 6.04k/10k → +3V3 3.298 V; R67/R68 = 10k/10k → +2V5 2.484 V; ISO divider re-dimensioned (remaining class-B problem → E-09). Designer confirmed the datasheet reference orientation. |
| E-08 | isoV1 from the 1.8 V bank cannot reach the 2.0 V MIC5219 enable threshold. | 19:42: bank EA back on +2V5 (isoV1 ≈ 2.5 V ≥ 2.0 V, MIC5219.pdf p.7). |
| E-02 | R76 tied PG_Core to the reset net (rails dropped on reset; later: reset node over-driven to 3.2–4.0 V). | R76 removed from PG_Core/~{RST_FPGA} (now the AS1 series resistor); R78 (now 10k) to +2V5 fitted. Reset node is referenced to +2V5 only. |
| W-03 | R84 = 100k too weak for two MIC5219 EN inputs. | R84 = 10k: PG_Core ≥ 3.75 V (verify/V7.md). |
| W-09 | ~{RST_FPGA} idles above input limits. | R76 no longer connects +5V-derived PG_Core to the reset net. |
| W-10 | POR disabled and nothing guaranteed an RST_N rising edge after the supplies are stable. | R78 fitted (10k since 20:51) to +2V5 with C4 100 nF → τ ≈ 1 ms (≈0.8 ms with the internal pull-ups) = the RC that DS1001 p.138 requires when POR is unused; reset button (R1 100 Ω since 22:11) pulls RST_N to ≈0.2 V. |
| E-05 | TXB0108 rail order (VCCA ≤ VCCB) violated for class C. | U6 replaced by U8 SN74LVC2T45 (any VCCA/VCCB 1.65–5.5 V) and U15 SN74LVC2G07. |
| E-06 | Open-drain card I/O through the TXB0108, no pull-up. | U15 open-drain TX + RX buffers, R66 10k to card VCC. |
| W-19 | R66/R47 "ToDo". | R66 = 10k (card pull-up), R47 = 10k to +2V5. |
| C-26 | AS0/AS1 straight from the FPGA to J1. | R86/R76 1 kΩ series resistors. Residual: bank EA is 2.5 V (VIN max 2.9 V); a 5 V source on J1.6/7 would push ≤ 2.5 mA into the clamp — only an issue if a card drives C4/C8. |
| N-22 | Level-shifter inputs floating before configuration. | R87 100k pull-down on iso_rst, R88 100k pull-down on iso_IO_tx (I/O held low while the FPGA is unconfigured — consistent with deactivation; card VCC is off then). |
| C-17 | +2V5 setpoint undefined. | R67/R68 = 10k/10k → 2.484 V. |
| W-08 | TXB0108 OE tied high while VCCB switches. | Part removed. |
| N-10 | TXB0108 unused channels. | Part removed. |
| C-11 (part) | SPI_FWD exposed on J4. | J4.23 now GND, U1.R4 no-connect. |
| C-12 (part) | EA_B8 single-pin label. | Removed; U1.G15 no-connect. |
