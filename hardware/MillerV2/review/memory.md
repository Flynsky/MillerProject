# Review memory: MillerV2

Notes Claude keeps between review runs (what the design is, what was already verified), so a re-run does not start from zero. Written by claudeDRC; safe to edit or delete.

## Schematic

# MillerV2 schematic review memory (updated 2026-12-14, review 6)

## PCB

# MillerV2 PCB review notes (2026-12-14, 6th run)

## BOM

## BOM (review 1, 2026-12-14)

### Fields in use
- LCSC (187 parts, JLC assembly planned), DigiPartNumber (197, DigiKey = single-source plan, commit "added digikey to BOM").
- Leftover: Fieldname 1/2/3 (45, Olimex placeholders), Value 2M (C37, U5), LCSC Part (U15 duplicate), Note=PB-Free (U1/U10/U11), Mouser/Manufacturer (IC1 only, SnapEDA).

### Decoded / verified
- 100n: DigiKey CL05B104KP… = 10 V X7R 0402; LCSC C1525 = Samsung 16 V X7R. OK on +5V/ISO.
- Resistors: DigiKey P…LCT/P…JCT = Panasonic ERJ-2RKF (1%) / ERJ-2GE (0 Ω, 1 Ω) 0402. Several numbers lack 3-digit format (P10KLCT, P5.1KLCT, P33LCT, P1.5KLCT, P22KLCT): open check.
- RP2040 C2040 / 2648-SC0914(13) OK. U1 DigiKey 4158-CCGM1A2-BGA324 OK, no LCSC (consign).
- J2/J5 DigiKey USB4216-03-A OK; LCSC C37616412 = USB4215 (REPORT.md E-12, still open).
- L3 C435392 DFE252012F-1R0M 3.3/4.7 A OK (REPORT C-15). D2 C84354 B5819W SOD-123 OK.
- DNP set consistent with schematic memory (R36, R41–R44, R77, R64, R10, R17/R19, R40, C73, C79; R12/MH excluded).

### Open BOM findings (this run)
- CRIT: 490-5858-1-ND on both C6/C7 (18p) and C70/C71/C77 (22u).
- CRIT: U14 DigiKey = TLV62585PDRLR (wrong part); LCSC C5820994 unverified as TPS62A02ADRLR.
- CRIT (likely): J2/J5 LCSC USB4215.
- Substitutions: U2/U5 ZD25WQ16C → MX25R1635FM2IH2 (boot2/QE/LP-mode check); U10/U11 LY68S3200SLT → IS66WVS4M8ALL-104NLI; CFG_SET1 KingTek → CUI DS05-127-2-04BK-SMT (pads).
- Cap ratings: 2u2 C107369/587-6016, 4u7 C368809/311-1734 on +5V (C33,C64,C75,C78,C91,C92) and ISO (C38,C63) unknown, want ≥10 V.
- MIC5219 C145689 / 576-1282-1-ND must be adjustable YM5.
- LCSC missing: IC1, U2, U5, U10, U11, C82, J1, J4; malformed: Y1 text, CFG_FAIL1/FPGA_RST2 MPN+C917184, buttons leading space, CR1 trailing space.
- J1 S5557-ND / J4 S5685-ND unverified; buttons LCSC G-Switch C778166 on Würth footprint (C-29).
- U5/C37 DNP mismatch on PCB = P14.

### Re-check recipe
- bom_digest "Same part number, different value" section: the 490-5858 conflict should disappear.
- Grep netlist for DigiPartNumber of U14 and LCSC of J2/J5/Y1/C82.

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
