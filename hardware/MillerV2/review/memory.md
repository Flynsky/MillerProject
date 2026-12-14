# Review memory: MillerV2

Notes Claude keeps between review runs (what the design is, what was already verified), so a re-run does not start from zero. Written by claudeDRC; safe to edit or delete.

## Schematic

# MillerV2 schematic review memory (updated 2026-12-14, review 6)

## Design
- GateMate U1 (value CCGM1A2, symbol CCGM1A1, BGA-324) on an Ibex smart-card board. Sheets: / (TUSB1106 IC1 + J2 USB-C, ISO7816 block, LEDs, J4 2x15), /Debugger/ (RP2040 U7 DirtyJtag, U2 flash, Y1, J5 USB-C via D2 B5819W to +5V, J3 Ibex JTAG), /FpgaIOs/, /FpgaMisc/ (U5 config flash, PSRAM U10/U11 on +1V8, CR1 10 MHz, CFG DIP, reset), /Power/.
- Power: U14 TPS62A02 → VDD_CORE 1.10 V (R53 1k / R54 2k ∥ R61 3.01k; R64 DNP). MIC5219 adjustable from +5V: U9 +1V8 (R57 22k/R58 10k), U12 +2V5 (10k/10k), U13 +3V3 (R70 6.04k/R71 10k, EN R69 10k). U9/U12 EN = PG_Core (R84 **10k** to +5V, R85 0R from U14 PG, C73 DNP). VDD_PLL/SER/SER_PLL via R39/R81/R82 1 Ω.
- MIC5219 Eq. 4-14 (DS20006021A p.17, review/datasheets/MIC5219.pdf): Vout = 1.242·(R2/R1+1), R1 = OUT→ADJ, reference relative to OUT. All dividers are VERIFIED correct (1.807 / 2.484 / 3.298 V; ISO 3.03 V with isoV2 Hi-Z, 1.80 V with isoV2 low). Do not re-flag them.
- ISO: U3 TPS22919 (Class A 5 V, ON=isoV0, R29 pull-down) + U4 MIC5219 (ON=isoV1, R26 pull-down; FB R34 22k/R35 31.6k/R32 14.3k to isoV2) → net ISO. U8 LVC2T45 (VCCA +2V5, VCCB ISO, DIR fixed A→B) for RST/CLK, R87 pull-down on iso_rst. U15 LVC2G07 on +1V8 for I/O, R66 10k to ISO, R47 pull-up rx, R88 pull-down tx. J1 2x4, AUX pins via R86/R76 1k.
- USB PHY: IC1 VCC(5.0)+VREG = +3V3 (bypass mode OK), VCC_IO +2V5, R37/R38 33 Ω, R33 1.5k on D+ (R36 DNP), CC 5.1k on J2 and J5.
- Reset: RST_N = ~{RST_FPGA}: R78 10k to +2V5, C4 100n to GND, FPGA_RST1 via R1 100 Ω, FPGA_RST2 LED via R45, J4.25. POR_EN is open (V1 had it jumpered on). R10 DNP.
- J3 FTSH footprint uses DIP/CCW pad numbering that matches the symbol; mapped to the Samtec odd/even numbering it is the standard ARM 10-pin JTAG pinout. VERIFIED OK, do not flag.
- Datasheets live in hardware/MillerV2/review/datasheets/ (GateMate DS1001, MIC5219, TUSB1106, RP2040, TPS22919, LVC2T45/2G07, ZD25WQ16C …). Older per-part analyses are in review/components/*.md; some predate the current design (old R76→PG_Core and "ToDo" values), so do not copy those findings.

## Verified OK
- Bank voltages: WC +1V8 (PSRAM); WA/WB/SA/SB/EA/EB/NA/NB +2V5; VDD_CLK +2V5; VDD_SB N18/T18 via R16/R18 0Ω.
- CFG_MD pull-downs + DIP to +2V5; JTAG pull-ups/downs R21/R22/R23; SER_RTERM R20 200 Ω (V1: 200R 1%).
- RP2040: 6 IOVDD pins with 7×100n, DVDD C15/C81, QSPI CS pull-up + BOOT button, RUN R31 pull-up.
- CR1 pinout (E/D, GND, OUT, VDD); Y1 Crystal_GND24 pin 1/3 crystal.
- LED currents except JTAG_LED3 (S10); PWR_LED2 via Q1 OK.
- +1V8 and +2V5 have 22 µF (C70, C77); ISO does not (new note).

## Open findings (ids)
S5, S7, S15 (should_fix); S4, S6, S8, S9, S10, S11, S12, S13, S17, S18, S19, S20, plus new notes on POR_EN and on ISO output capacitance.
ERC baseline: 280 lib_symbol_issues, 12 power_pin_not_driven, 8 similar_labels, 8 footprint_link, 8 isolated_pin_label, 6 off-grid, 6+1 pin_to_pin, 4 ground_pin_not_ground, 1 unconnected wire, 1 lib_symbol_mismatch. If the counts change, look at what changed.

## Open questions
- Real +2V5 load current (S15); A1 vs A2 toolchain (S4); isoV2 HDL drive mode (S20); J1 cable pinout (S12).

## PCB

# MillerV2 PCB review notes (2026-12-14, 6th run)

## Design
- GateMate FPGA (U1 BGA-324 0.8 mm, at 124.25/98.35), RP2040 DirtyJtag debugger (U7, Y1, J5 USB-C), TUSB1106 USB PHY (IC1, J2 USB-C), ISO7816 block (J1, U3/U4/U8/U15 area near 130-145/120-133), buck U14 TPS62A02 -> VDD_CORE (L3, C91/C92), config flashes U2 (RP2040) and U5 (FPGA).
- 4-layer: F, In1 (+5V/GND), In2 (+2V5, VDD_CORE strip), B. Mounting holes MH1-4 (M3 pad via).

## DRC state (unchanged in runs 5 and 6)
- 0 unconnected, no shorts or clearance errors. 1 connection_width (+2V5 In2 neck at 64.5/73.1, uuid 80f3bd12...).
- 210 parity: 199 DigiPartNumber (noise), 8 J2/J5 A9/B9/A12/B12 merged pads (noise), 3 U5/C37 DNP/value (real, P14).

## Open findings (all still present 2026-12-14)
- P14 U5/C37 DNP + U5 value "NA" only on the PCB (should_fix, sure)
- P2 all 557 vias 0.45/0.25; Board Setup min hole 0.25, annular 0.075 (should_fix, check)
- P3 U1 value CCGM1A2 vs A1 toolchain (should_fix, check)
- P5, P7, P8 (stackup 17 µm inner), P9 (203 refs hidden, silk checks ignored, no fiducials), P10/P15 Y1, P11 J1 overhang, P12 power, P13 MH1 y 132.207 vs MH4 131.8

## Quick re-check recipe
- Vias: grep "^\t\t(drill 0.25)" count vs "(via" count in .kicad_pcb.
- positions.csv: U1 value, U5 value, MH y coordinates.
- .kicad_pro: silk_* / missing_courtyard severities, min_through_hole_diameter.
- 19 footprints have dnp attr on the PCB; only U5/C37 mismatch the schematic.

## Usability

# MillerV2 usability review memory (2026-12-14, run 3)

## Design improvements

- GateMate CCGM1A2 FPGA U1 (BGA-324, 0.8 mm) at (124.25, 98.35) on top. 28 0402 decaps underneath on the bottom (C8, C24–C35, C40–C62, C66, C67, C74); 14 use the LovelyLittleLibary C_0402_1005Metric_tiny footprint (pads 0.5×0.5, probably for via clearance).
- RP2040 DirtyJtag U7 (88.55, 116.35): Y1 crystal, U2 ZD25WQ16C flash on +2V5, J5 USB-C (VBUS via D2 to +5V), RP-BOOT1. SWCLK/SWDIO unconnected. R10 DNP. J3 FTSH JTAG header.
- TUSB1106 IC1 (85.78, 93.675), J2 USB-C (VBUS = +5V directly, designer accepted), R37/R38 33R, R33 1.5k on D+, R36 DNP.
- ISO7816: J1 2x4 THT right-angle header (bottom edge). U3 TPS22919 (class A, 5 V) + U4 MIC5219 adjustable (3.0/1.8 V via isoV2) → ISO net. U8 SN74LVC2T45 (RST/CLK), U15 SN74LVC2G07 on +1V8 (I/O). R76/R86 1k to J1.
- Power: U14 TPS62A02 (EN=+5V) → VDD_CORE (FB R53 1k / R54 2k, + R61/R64 select), L3, C71. VDD_PLL/SER/SER_PLL via R39/R81/R82 1 Ω + 4u7. MIC5219 adjustable: U9 +1V8 (R57 22k/R58 10k), U12 +2V5, U13 +3V3 (R70 6.04k/R71 10k), all from +5V. U9/U12 EN = PG_Core.
- CR1 10 MHz oscillator on CLK0 (R5 100). PSRAMs U10/U11 on +1V8. U5 FPGA flash DNP (value "NA", +2V5, same footprint as U2). J4 2x15 SMD socket.
- Board outline 70.5–157.6 × 75.6–136.5 mm. MH1–4 on GND. Vias 0.45/0.25 mm. Only the AISLER .kicad_dru is present.
