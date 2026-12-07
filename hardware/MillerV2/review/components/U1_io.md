# U1_io — CCGM1A1 user I/O banks WB, WC, EA, EB, NA, NB

## 1. Header

- **Part:** U1, Cologne Chip GateMate CCGM1A1, FBGA-324 (symbol `OLIMEX_IC:CCGM1A1(FBGA-324)`, footprint `New_Libary:BGA-324_15x15mm_Layout18x18_P0.8mm_improvedUrsprung`). Exact variant assumed: CCGM1A1. CCGM1A2 is covered only by the bank-pairing note (U1_io-10). A4: **UNVERIFIED – datasheet needed** (not in DS1001).
- **Scope:** all 108 IO_WB_*, IO_WC_*, IO_EA_*, IO_EB_*, IO_NA_*, IO_NB_* balls, plus the VDD_xx supply of these banks, checked only for rail and voltage. Bank decoupling belongs to the U1 power review: DS1001 gives no per-bank decoupling requirement (searched "decoupl", "capacitor").
- **Primary sources read:**
  - `datasheets/GateMate_DS1001.pdf` (DS1001, November 2026 rev.): p28 §2.x GPIO features + LVCMOS/JESD8-7 statement; p29 Fig 2.6 + "unused GPIO banks should still be supplied" note; p30 Fig 2.7/2.8 (bank map A1/A2); p131 §2.10 Power Supply (GPIO bank 1.1–2.7 V); p157 Table 4.1 abs-max (VDDIO 2.75 V); p161 Table 4.5 GPIO single-ended characteristics (VIN, VIH/VIL, RPU/RPD 50 kΩ); p162 Table 4.6 LVDS; p165 Table 5.1 (A2 bank allocation); p170 Table 5.2 pin types; p171–181 Table 5.3 CCGM1A1 pin list + reset-category legend (p181: "1: Pin disabled, high-z").
  - `references/gatemate_pin_list/gatemate-ccgm1a1-pinlist.csv` (Papilio 2024-05-13). All 108 in-scope balls checked by script: ball ↔ name matches exactly, and every in-scope pin has "Input characteristic = disabled, Output = high-z, Reset category 1". (CSV/symbol mismatches exist only on WA/SB/N16, which are out of scope and come from 2nd-function suffixes.) Also checked `gatemate-ccgm1a2-pinlist.csv`: same names on the in-scope balls.
  - `datasheets/TUSB1106.pdf` (TI SCAS818E, Sept 2010): p3–4 Table 1 Terminal Functions (PW), p7 Abs-max + Recommended Operating Conditions, p9 Static Electrical Characteristics – Digital Pins.
  - `datasheets/LY68S3200SLT.pdf` (Lyontek Rev 1.2, printed page numbers): p1 (pdf p2) pin configuration + pin description, p2 power-up initialization, p3 DC characteristics.
  - `datasheets/TXB0108.pdf` (TI SCES643L, Feb 2026): p3 pull-up notes B–E, p4 Table 4-1 Pin Functions, p5 §5.3 ROC + notes 1–2, p7 §5.6 Electrical Characteristics.
  - `datasheets/MIC5219.pdf` (DS20006021A): p7 Electrical Characteristics, Enable input.
  - `datasheets/TPS22919.pdf` (SLVSEN5B): p4 §6.3 ROC (ON VIH/VIL).
  - Constraint file `software/usb_phy_test/usb_phy_test.ccf`.
- **Netlist:** `scripts/q.py` (ground truth). I grepped `.kicad_sch` once, only to see which sheets carry the single-pin global labels (FpgaIOs.kicad_sch vs MillerV2.kicad_sch).
- **PCB parity:** all 108 in-scope pads exist, and every PCB pad net equals its schematic net (script check against pins/U1.md).

### Bank supplies (context)

| Bank | VDD balls | Net | Loads on bank | Verdict |
|---|---|---|---|---|
| WB | H5, J2, K5, M2, M5 | +2V5 | IC1 TUSB1106; its VCC(I/O) (pin 9) is fed from +2V5 via R55 = 0 Ω (fitted), and R56 = 0 Ω to +1V8 is **DNP** → VCC(I/O) = 2.5 V | OK: same rail as the FPGA bank. TUSB VCC(I/O) range is 1.65–3.6 V and must be ≤ Vreg(3.3) (SCAS818E p4, p7). +3V3 comes up from +5V via R69 before PG_Core enables +2V5, so the ordering looks fine; that check belongs to the IC1 review. |
| WC | A2, C2, D5, F2, F5 | +1V8 | U10/U11 LY68S3200 (VCC 1.65–1.95 V, abs-max 2.3 V; p3, p1) | OK if +1V8 is really 1.8 V. U9 divider R57/R58 = ToDo (U1_io-3 cross-ref) |
| EA | G14, H17, J14, L14, L17 | +2V5 | U6 TXB0108 VCCA (+2V5), U3 ON, U4 EN, U4 FB via R32 | See U1_io-4/5/7 |
| EB | A16, B18, E14, E17, F13 | +2V5 | J4 header | See U1_io-8 |
| NA | A5, B7, E6, E8, F7 | +2V5 | none (all IO NC) | OK: DS1001 p29 says unused banks must still be powered, and they are |
| NB | B10, B13, E10, E12, F11 | +2V5 | none (all IO NC) | OK, same reason as NA |

+2V5 is set by U12 with divider R67/R68 = ToDo, so its value is undefined in the design. It must end up ≤ 2.7 V (DS1001 p161 Table 4.5 operating range; 2.75 V abs-max p157). Cross-ref to the U12/rails review.

### CCF cross-check (`usb_phy_test.ccf` vs netlist)

| CCF signal | CCF Loc | Ball (CSV) | Netlist net at ball | IC1 pin (SCAS818E PW) | Match |
|---|---|---|---|---|---|
| usb_softcon | IO_WB_A5 | K1 | TranFTCO_N | 2 SOFTCON (I) | ✓ |
| usb_oe_n | IO_WB_B4 | K4 | Tran~{OE} | 3 OE_N (I) | ✓ |
| usb_rcv | IO_WB_A4 | K3 | TranRCV | 4 RCV (O) | ✓ |
| usb_vp | IO_WB_A6 | J3 | TranVP | 5 VP (O) | ✓ |
| usb_vm | IO_WB_B6 | J4 | TranVM | 6 VM (O) | ✓ |
| usb_susp | IO_WB_A7 | H1 | TranSUSPDN | 7 SUSPND (I) | ✓ |
| usb_speed | IO_WB_A2 | L3 | TranSpeed | 10 SPEED (I) | ✓ |
| usb_vpo | IO_WB_B2 | L4 | TranVPO | 13 VPO (I) | ✓ |
| usb_vmo | IO_WB_A3 | L1 | TranVMO | 14 VMO (I) | ✓ |

All 9 TUSB1106 logic pins match the CCF: the ball names, the ball comments, and the in/out directions (Pin_in for TUSB outputs, Pin_out for TUSB inputs). No other CCF in the repo constrains these banks (only `blinking-led-bit-source/top.ccf` exists).

## 2. Pin table (108 in-scope balls; order: bank, pair index, A/B)

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| N1 | IO_WB_A0 | `SUSPEND` | CHECK | single-pin global label; duplicates TranSUSPDN function → leftover of earlier TUSB hookup (U1_io-2) |
| N2 | IO_WB_B0 | `RCV` | CHECK | single-pin global label; duplicates TranRCV → leftover (U1_io-2) |
| M3 | IO_WB_A1 | `VGA_HSync` | CHECK | single-pin global label, no other connection; Olimex/V1 VGA leftover (U1_io-2) |
| M4 | IO_WB_B1 | `VGA_VSync` | CHECK | single-pin global label, leftover (U1_io-2) |
| L3 | IO_WB_A2 | `TranSpeed` | NOTE | → IC1.10 SPEED (input; CCF `usb_speed` IO_WB_A2 ✓). Floats pre-config (U1_io-1) |
| L4 | IO_WB_B2 | `TranVPO` | NOTE | → IC1.13 VPO (input, Schmitt; CCF `usb_vpo` IO_WB_B2 ✓). Floats pre-config (U1_io-1) |
| L1 | IO_WB_A3 | `TranVMO` | NOTE | → IC1.14 VMO (input, Schmitt; CCF `usb_vmo` IO_WB_A3 ✓). Floats pre-config (U1_io-1) |
| L2 | IO_WB_B3 | `unconnected-(U1F-IO_WB_B3-PadL2)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| K3 | IO_WB_A4 | `TranRCV` | OK | ← IC1.4 RCV (TUSB output, 4 mA push-pull; CCF `usb_rcv` IO_WB_A4 ✓). TUSB VOH≥1.9 V/VOL≤0.4 V @2 mA (SCAS818E p9) vs FPGA VIH≤0.67·2.5=1.68 V / VIL≥0.31·2.5=0.78 V (DS1001 p161 T4.5) OK |
| K4 | IO_WB_B4 | `Tran~{OE}` | WARNING | → IC1.3 OE_N (input, CCF `usb_oe_n` IO_WB_B4 ✓). Floats while FPGA unconfigured → transmitter may enable (U1_io-1) |
| K1 | IO_WB_A5 | `TranFTCO_N` | WARNING | → IC1.2 SOFTCON (TUSB input, CCF `usb_softcon` IO_WB_A5 ✓). 2.5 V↔VCC(I/O)=2.5 V levels OK. Floats while FPGA unconfigured → spurious USB attach (U1_io-1). Net name ≠ pin name (U1_io-11) |
| K2 | IO_WB_B5 | `unconnected-(U1F-IO_WB_B5-PadK2)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| J3 | IO_WB_A6 | `TranVP` | OK | ← IC1.5 VP (output; CCF `usb_vp` IO_WB_A6 ✓). Levels as RCV OK |
| J4 | IO_WB_B6 | `TranVM` | OK | ← IC1.6 VM (output; CCF `usb_vm` IO_WB_B6 ✓). Levels as RCV OK |
| H1 | IO_WB_A7 | `TranSUSPDN` | NOTE | → IC1.7 SUSPND (input; CCF `usb_susp` IO_WB_A7 ✓). Floats pre-config (U1_io-1) |
| H2 | IO_WB_B7 | `unconnected-(U1F-IO_WB_B7-PadH2)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| H3 | IO_WB_A8 | `unconnected-(U1F-IO_WB_A8-PadH3)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| H4 | IO_WB_B8 | `unconnected-(U1F-IO_WB_B8-PadH4)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| G1 | IO_WC_A0 | `unconnected-(U1F-IO_WC_A0-PadG1)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| G2 | IO_WC_B0 | `unconnected-(U1F-IO_WC_B0-PadG2)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| G3 | IO_WC_A1 | `unconnected-(U1F-IO_WC_A1-PadG3)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| G4 | IO_WC_B1 | `unconnected-(U1F-IO_WC_B1-PadG4)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| F3 | IO_WC_A2 | `unconnected-(U1F-IO_WC_A2-PadF3)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| F4 | IO_WC_B2 | `unconnected-(U1F-IO_WC_B2-PadF4)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| E1 | IO_WC_A3 | `unconnected-(U1F-IO_WC_A3-PadE1)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| E2 | IO_WC_B3 | `unconnected-(U1F-IO_WC_B3-PadE2)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| E3 | IO_WC_A4 | `PSRAM_CS#` | OK | → U10.1 + U11.1 CE# (LY68S3200 p1 pin cfg); R48 10k pull-up to +1V8 keeps CE# high during power-up/FPGA unconfigured (LY68S3200 p2 "CE# should remain HIGH") OK |
| E4 | IO_WC_B4 | `PSRAM_SCLK` | NOTE | → R62 33R → U10.6 SCLK, R63 33R → U11.6 SCLK. No pull-down: floats pre-config; LY68S3200 p2 asks SCLK LOW during 150 µs init (U1_io-3) |
| D1 | IO_WC_A5 | `PSRAM_DATA0` | OK | ↔ U10.5 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| D2 | IO_WC_B5 | `PSRAM_DATA1` | OK | ↔ U10.2 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| D3 | IO_WC_A6 | `PSRAM_DATA2` | OK | ↔ U10.3 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| D4 | IO_WC_B6 | `PSRAM_DATA3` | OK | ↔ U10.7 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| C3 | IO_WC_A7 | `PSRAM_DATA4` | OK | ↔ U11.5 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| C4 | IO_WC_B7 | `PSRAM_DATA5` | OK | ↔ U11.2 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| B1 | IO_WC_A8 | `PSRAM_DATA6` | OK | ↔ U11.3 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| B2 | IO_WC_B8 | `PSRAM_DATA7` | OK | ↔ U11.7 (LY68S3200 SIO pin per p1 pin cfg: pin5=SIO0, 2=SIO1, 3=SIO2, 7=SIO3 ✓). VDD_WC=+1V8 = PSRAM VCC (no back-power). PSRAM VOH≥0.8·VCC, VOL≤0.2·VCC (p3) vs FPGA VIH≤0.67·VDDIO / VIL≥0.31·VDDIO OK; PSRAM VIH=VCC−0.4 vs FPGA VOH (unspecified, U1_io-3) |
| M15 | IO_EA_A0 | `unconnected-(U1D-IO_EA_A0-PadM15)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| M14 | IO_EA_B0 | `unconnected-(U1D-IO_EA_B0-PadM14)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| L16 | IO_EA_A1 | `unconnected-(U1D-IO_EA_A1-PadL16)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| L15 | IO_EA_B1 | `unconnected-(U1D-IO_EA_B1-PadL15)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| K18 | IO_EA_A2 | `unconnected-(U1D-IO_EA_A2-PadK18)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| K17 | IO_EA_B2 | `unconnected-(U1D-IO_EA_B2-PadK17)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| K16 | IO_EA_A3 | `unconnected-(U1D-IO_EA_A3-PadK16)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| K15 | IO_EA_B3 | `unconnected-(U1D-IO_EA_B3-PadK15)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| J18 | IO_EA_A4 | `iso_rst` | CHECK | ↔ U6.1 A1 (TXB0108 A-port, VCCA=+2V5 = VDD_EA ✓; SCES643L p4 T4-1). A-side levels: TXB VIH 0.65·VCCA=1.63 V; TXB VOHA≥VCCA−0.4=2.1 V vs FPGA VIH≤1.68 V OK (SCES643L p5 §5.3, p7 §5.6). VCCA≤VCCB violated if ISO=1.8 V (U1_io-4); no FPGA pull/keeper <50k (U1_io-4) |
| J17 | IO_EA_B4 | `iso_clk` | CHECK | ↔ U6.3 A2 (TXB0108 A-port, VCCA=+2V5 = VDD_EA ✓; SCES643L p4 T4-1). A-side levels: TXB VIH 0.65·VCCA=1.63 V; TXB VOHA≥VCCA−0.4=2.1 V vs FPGA VIH≤1.68 V OK (SCES643L p5 §5.3, p7 §5.6). VCCA≤VCCB violated if ISO=1.8 V (U1_io-4); no FPGA pull/keeper <50k (U1_io-4) |
| J16 | IO_EA_A5 | `iso_IO` | CHECK | ↔ U6.4 A3 (TXB0108 A-port, VCCA=+2V5 = VDD_EA ✓; SCES643L p4 T4-1). A-side levels: TXB VIH 0.65·VCCA=1.63 V; TXB VOHA≥VCCA−0.4=2.1 V vs FPGA VIH≤1.68 V OK (SCES643L p5 §5.3, p7 §5.6). VCCA≤VCCB violated if ISO=1.8 V (U1_io-4); no FPGA pull/keeper <50k (U1_io-4) |
| J15 | IO_EA_B5 | `iso_ASO` | CHECK | ↔ U6.5 A4 (TXB0108 A-port, VCCA=+2V5 = VDD_EA ✓; SCES643L p4 T4-1). A-side levels: TXB VIH 0.65·VCCA=1.63 V; TXB VOHA≥VCCA−0.4=2.1 V vs FPGA VIH≤1.68 V OK (SCES643L p5 §5.3, p7 §5.6). VCCA≤VCCB violated if ISO=1.8 V (U1_io-4); no FPGA pull/keeper <50k (U1_io-4) |
| H16 | IO_EA_A6 | `iso_AS1` | CHECK | ↔ U6.6 A5 (TXB0108 A-port, VCCA=+2V5 = VDD_EA ✓; SCES643L p4 T4-1). A-side levels: TXB VIH 0.65·VCCA=1.63 V; TXB VOHA≥VCCA−0.4=2.1 V vs FPGA VIH≤1.68 V OK (SCES643L p5 §5.3, p7 §5.6). VCCA≤VCCB violated if ISO=1.8 V (U1_io-4); no FPGA pull/keeper <50k (U1_io-4) |
| H15 | IO_EA_B6 | `iso_AS2` | CHECK | ↔ U6.7 A6 (TXB0108 A-port, VCCA=+2V5 = VDD_EA ✓; SCES643L p4 T4-1). A-side levels: TXB VIH 0.65·VCCA=1.63 V; TXB VOHA≥VCCA−0.4=2.1 V vs FPGA VIH≤1.68 V OK (SCES643L p5 §5.3, p7 §5.6). VCCA≤VCCB violated if ISO=1.8 V (U1_io-4); no FPGA pull/keeper <50k (U1_io-4) |
| G18 | IO_EA_A7 | `isoV2` | CHECK | → R32[ToDo] → U4 FB node /FB_I. GPIO used as tri-state FB trim; R32/R34/R35 = ToDo → ISO voltages undefined (U1_io-7) |
| G17 | IO_EA_B7 | `isoV1` | CHECK | → U4.3 EN (MIC5219, VENH≥2.0 V, IENH≤25 µA, DS20006021A p7) + R26 10k to GND. Margin only 0.5 V at 2.5 V with ~0.27 mA load; FPGA VOH unspecified (U1_io-5); exclusion with isoV0 (U1_io-6) |
| G16 | IO_EA_A8 | `isoV0` | CHECK | → U3.3 ON (TPS22919, VIH≥1 V, SLVSEN5B p4 §6.3) + R29 10k to GND (default off ✓). 2.5 V drive OK. Mutual exclusion with isoV1 is firmware-only (U1_io-6) |
| G15 | IO_EA_B8 | `EA_B8` | NOTE | single-pin global label, no load (U1_io-2) |
| F18 | IO_EB_A0 | `Extern0` | CHECK | → J4.14 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| F17 | IO_EB_B0 | `Extern1` | CHECK | → J4.12 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| F16 | IO_EB_A1 | `Extern2` | CHECK | global label not placed at J4 (J4 has no free pin) → dangling (U1_io-2) |
| F15 | IO_EB_B1 | `Extern3` | CHECK | → J4.17 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| D18 | IO_EB_A2 | `Extern4` | CHECK | → J4.10 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| D17 | IO_EB_B2 | `Extern5` | CHECK | → J4.9 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| E16 | IO_EB_A3 | `Extern6` | CHECK | → J4.15 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| E15 | IO_EB_B3 | `Extern7` | CHECK | → J4.21 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| C18 | IO_EB_A4 | `Extern8` | CHECK | → J4.8 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| C17 | IO_EB_B4 | `Extern9` | CHECK | → J4.7 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| B17 | IO_EB_A5 | `Extern10` | CHECK | → J4.6 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| A17 | IO_EB_B5 | `Extern11` | CHECK | → J4.5 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| D16 | IO_EB_A6 | `Extern12` | CHECK | → J4.19 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| C16 | IO_EB_B6 | `Extern13` | CHECK | → J4.13 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| D15 | IO_EB_A7 | `Extern14` | CHECK | global label not placed at J4 → dangling (U1_io-2) |
| C15 | IO_EB_B7 | `Extern15` | CHECK | → J4.11 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| B15 | IO_EB_A8 | `Extern16` | CHECK | → J4.4 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| A15 | IO_EB_B8 | `Extern17` | CHECK | → J4.3 header, EB bank 2.5 V. External level ≤ VDDIO+0.4 = 2.9 V (DS1001 p161 T4.5) — mating side unknown (U1_io-8) |
| A3 | IO_NA_A0 | `unconnected-(U1C-IO_NA_A0-PadA3)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B3 | IO_NA_B0 | `unconnected-(U1C-IO_NA_B0-PadB3)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A4 | IO_NA_A1 | `unconnected-(U1C-IO_NA_A1-PadA4)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B4 | IO_NA_B1 | `unconnected-(U1C-IO_NA_B1-PadB4)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B5 | IO_NA_A2 | `unconnected-(U1C-IO_NA_A2-PadB5)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C5 | IO_NA_B2 | `unconnected-(U1C-IO_NA_B2-PadC5)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C6 | IO_NA_A3 | `unconnected-(U1C-IO_NA_A3-PadC6)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D6 | IO_NA_B3 | `unconnected-(U1C-IO_NA_B3-PadD6)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A6 | IO_NA_A4 | `unconnected-(U1C-IO_NA_A4-PadA6)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B6 | IO_NA_B4 | `unconnected-(U1C-IO_NA_B4-PadB6)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C7 | IO_NA_A5 | `unconnected-(U1C-IO_NA_A5-PadC7)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D7 | IO_NA_B5 | `unconnected-(U1C-IO_NA_B5-PadD7)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C8 | IO_NA_A6 | `unconnected-(U1C-IO_NA_A6-PadC8)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D8 | IO_NA_B6 | `unconnected-(U1C-IO_NA_B6-PadD8)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A8 | IO_NA_A7 | `unconnected-(U1C-IO_NA_A7-PadA8)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B8 | IO_NA_B7 | `unconnected-(U1C-IO_NA_B7-PadB8)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C9 | IO_NA_A8 | `unconnected-(U1C-IO_NA_A8-PadC9)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D9 | IO_NA_B8 | `unconnected-(U1C-IO_NA_B8-PadD9)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B9 | IO_NB_A0 | `unconnected-(U1C-IO_NB_A0-PadB9)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A9 | IO_NB_B0 | `unconnected-(U1C-IO_NB_B0-PadA9)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D10 | IO_NB_A1 | `unconnected-(U1C-IO_NB_A1-PadD10)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C10 | IO_NB_B1 | `unconnected-(U1C-IO_NB_B1-PadC10)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B11 | IO_NB_A2 | `unconnected-(U1C-IO_NB_A2-PadB11)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A11 | IO_NB_B2 | `unconnected-(U1C-IO_NB_B2-PadA11)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D11 | IO_NB_A3 | `unconnected-(U1C-IO_NB_A3-PadD11)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C11 | IO_NB_B3 | `unconnected-(U1C-IO_NB_B3-PadC11)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B12 | IO_NB_A4 | `unconnected-(U1C-IO_NB_A4-PadB12)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A12 | IO_NB_B4 | `unconnected-(U1C-IO_NB_B4-PadA12)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D12 | IO_NB_A5 | `unconnected-(U1C-IO_NB_A5-PadD12)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C12 | IO_NB_B5 | `unconnected-(U1C-IO_NB_B5-PadC12)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D13 | IO_NB_A6 | `unconnected-(U1C-IO_NB_A6-PadD13)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C13 | IO_NB_B6 | `unconnected-(U1C-IO_NB_B6-PadC13)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| B14 | IO_NB_A7 | `unconnected-(U1C-IO_NB_A7-PadB14)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| A14 | IO_NB_B7 | `unconnected-(U1C-IO_NB_B7-PadA14)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| D14 | IO_NB_A8 | `unconnected-(U1C-IO_NB_A8-PadD14)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |
| C14 | IO_NB_B8 | `unconnected-(U1C-IO_NB_B8-PadC14)` | OK | NC, unused. Ball/name match pin list CSV & DS1001 T5.3. Reset cat.1 = disabled/high-Z (DS1001 p181); bank still powered as required (DS1001 p29 note) |

## 3. Findings

### U1_io-1 — WARNING — TUSB1106 control inputs float while the FPGA is unconfigured
- **Ref.Pin / Net:** U1.K4 `Tran~{OE}` → IC1.3; U1.K1 `TranFTCO_N` → IC1.2 (SOFTCON). Same issue, lower impact: U1.H1 `TranSUSPDN` → IC1.7, U1.L3 `TranSpeed` → IC1.10, U1.L4 `TranVPO` → IC1.13, U1.L1 `TranVMO` → IC1.14.
- **Problem:** The GateMate WB GPIOs are disabled and high-Z during reset and stay that way until a bitstream configures them. The RP2040 loads that bitstream over JTAG, so the unconfigured period can last indefinitely (no bitstream, failed config, reconfiguration). In that state every TUSB1106 CMOS input floats, because these nets have no external pull resistor. A floating OE_N can turn on the D+/D− driver with random VPO/VMO data. A floating SOFTCON can connect Vpu(3.3) to the 1.5 kΩ R36, so the host sees a spurious attach. Floating CMOS inputs also draw cross-conduction current.
- **Evidence (design):** q.py: `Tran~{OE}` = {U1.K4, IC1.3}; `TranFTCO_N` = {U1.K1, IC1.2}; `TranSUSPDN` = {U1.H1, IC1.7}. No resistors on any of them. IC1.1 `/VPU(3.3)` → R36 1.5k (R33 1.5k DNP).
- **Evidence (spec):** DS1001 p171–181 Table 5.3 and the pin-list CSV give reset category 1 for these balls, meaning "Pin disabled, high-z" (legend p181). The CSV also lists "Input characteristic disabled / Output high-z". DS1001 p161 Table 4.5 shows the internal RPU/RPD (50 kΩ), but they are configuration-controlled. SCAS818E p3 Table 1: OE_N "Enables the transceiver to transmit data on the USB bus", input "push pull, CMOS". p4: SOFTCON HIGH puts 3.3 V on Vpu(3.3).
- **Fix:** Add external defaults at IC1, referenced to VCC(I/O) = +2V5:
  - `Tran~{OE}`: 10k–47k pull-up (driver off).
  - `TranFTCO_N` (SOFTCON): 10k–47k pull-down (no attach).
  - Optional: `TranSUSPDN` pull-up, which suspends the PHY so RCV is held LOW (p3).

### U1_io-2 — CHECK — Single-pin global labels on FPGA balls (leftovers or missing connections)
- **Ref.Pin / Net:** U1.M3 `VGA_HSync`, U1.M4 `VGA_VSync`, U1.N1 `SUSPEND`, U1.N2 `RCV` (all WB); U1.G15 `EA_B8` (EA); U1.F16 `Extern2`, U1.D15 `Extern14` (EB).
- **Problem:** Each of these nets has exactly one pin, the FPGA ball (q.py `net`), and no load anywhere. Analysis of each:
  - `VGA_HSync`/`VGA_VSync`: leftovers from the V1/Olimex VGA port, which no longer exists.
  - `SUSPEND`/`RCV`: same function as the real `TranSUSPDN`/`TranRCV` nets, which are wired to IC1. These are leftovers from an earlier TUSB hookup. The CCF does not use N1/N2.
  - `EA_B8`: the only EA ball that is labelled but otherwise unused.
  - `Extern2`/`Extern14`: global labels exist only on sheet FpgaIOs (grep of .kicad_sch). Every other Extern0–17 also has a label on MillerV2.kicad_sch at J4. J4 (2×15) has all 30 pins assigned (q.py `ref J4`), so these two did not fit.
  - Electrically harmless: the balls are high-Z unless the bitstream drives them.
- **Evidence (design):** q.py `net 'RCV|SUSPEND|VGA|EA_B8|Extern2$|Extern14'` shows 1 pin each. Also listed in CHECKPOINT single-pin list.
- **Evidence (spec):** n/a. This is about design intent. The pins are reset category 1, high-Z (DS1001 p181).
- **Fix:** Delete the labels so the balls become explicit NC and the ERC is clean. If Extern2/14 are wanted, J4 needs 2 more pins, or route them to test pads.

### U1_io-3 — NOTE — PSRAM interface: power-up state and FPGA VOH margin
- **Ref.Pin / Net:** U1.E4 `PSRAM_SCLK` (→ R62/R63 33 Ω → U10.6/U11.6); U1.D1–D4, C3, C4, B1, B2 `PSRAM_DATA0..7`.
- **Problem:**
  - (a) LY68S3200 wants SCLK LOW and SIO[3:0] LOW from power ramp until 150 µs after VCC is stable. The FPGA balls are high-Z at that time and these nets have no pull-down, so they float. CE# is correctly held high by R48.
  - (b) The PSRAM VIH is VCC−0.4 V (1.4 V at 1.8 V). DS1001 gives no VOH/VOL for the GPIO drivers, so the FPGA → PSRAM high level is **UNVERIFIED – datasheet needed**. DS1001 p28 only claims LVCMOS/JESD8-7 compliance. In practice the load is a CMOS input on the same rail, so the risk is low.
- **Evidence (design):** q.py: `PSRAM_SCLK` = {U1.E4, R62.2, R63.2}; `PSRAM_DATAx` are point-to-point with no resistors; R48 10k from +1V8 to `PSRAM_CS#`.
- **Evidence (spec):** LY68S3200 Rev1.2:
  - p2: "SCLK should remain LOW, CE# should remain HIGH … SI/SO/SIO[3:0] should remain LOW".
  - p3 DC table: VIH = VCC−0.4 min, VIL = 0.4 max; VOH ≥ 0.8·VCC, VOL ≤ 0.2·VCC.
  - DS1001 p161 Table 4.5: VIH ≤ 0.67·VDDIO, VIL ≥ 0.31·VDDIO, so PSRAM → FPGA levels are OK.
- **Fix:** Optional 10k–100k pull-down on `PSRAM_SCLK` (FPGA side of R62/R63). Confirm FPGA VOH with Cologne Chip, or test it on the bench.
- Pin mapping verified against the LY68S3200 p1 pin configuration image (1 CE#, 2 SO/SIO1, 3 SIO2, 5 SI/SIO0, 6 SCLK, 7 SIO3, 8 VCC). U10 carries nibble DATA0–3 and U11 carries DATA4–7, with a shared CE#. That is a valid ganged 8-bit QPI arrangement.

### U1_io-4 — CHECK — EA bank 2.5 V vs TXB0108 rule "VCCA ≤ VCCB" at ISO class C (1.8 V)
- **Ref.Pin / Net:** U1.J18 `iso_rst`, J17 `iso_clk`, J16 `iso_IO`, J15 `iso_ASO`, H16 `iso_AS1`, H15 `iso_AS2` → U6.1/3/4/5/6/7 (A1–A6). U6.2 VCCA = +2V5; U6.19 VCCB = `ISO`.
- **Problem:** The FPGA side of the level shifter has to run at VDD_EA = 2.5 V because VCCA is tied to +2V5. DESIGN_INTENT (ASSUMED) says the card supply ISO can be 5 V, 3 V or 1.8 V. At ISO = 1.8 V the translator runs with VCCA (2.5 V) > VCCB (1.8 V), which is outside the TXB0108 operating conditions. If class C is really intended, this becomes an ERROR.

  There is a second constraint. TXB0108 says any pull resistor on its I/Os must be ≥ 50 kΩ. The FPGA internal RPU/RPD is 50 kΩ typical, with no minimum given. So in the CCF, leave pull-ups and keepers off on the iso_* balls, or accept the reduced VOH/VOL.
- **Evidence (design):** q.py `ref U6`: pins 2, 8, 9, 10 on +2V5 (A7/A8 and OE tied high); pin 19 on `ISO` (U3.6 / U4.5).
- **Evidence (spec):**
  - SCES643L p4 Table 4-1: "VCCA ≤ VCCB".
  - p5 §5.3 note 2: "VCCA must be less than or equal to VCCB".
  - p3 notes C/D: "resistor value must be over 50 kΩ".
  - DS1001 p161 Table 4.5: RPU/RPD 50 kΩ typ.
  - Level check at 2.5 V is OK: TXB VIH(A) = 0.65·VCCA = 1.63 V and VOHA ≥ VCCA−0.4 = 2.1 V (p5, p7), against FPGA VIH ≤ 1.68 V.
- **Fix:** If 1.8 V cards are required, either:
  - run VCCA (and therefore the iso_* pins) from a 1.8 V bank, which means moving them to WC or giving EA +1V8, keeping in mind U1_io-5; or
  - drop class C.

  Also confirm the CCF pull settings for the iso_* balls.

### U1_io-5 — CHECK — isoV1 drives MIC5219 EN (VENH ≥ 2.0 V) from a 2.5 V bank with a 10 kΩ pull-down
- **Ref.Pin / Net:** U1.G17 `isoV1` → U4.3 EN, R26 10k to GND.
- **Problem:** The high level must be ≥ 2.0 V while the pin sources about 2.5 V/10k + 25 µA ≈ 0.28 mA. With VDD_EA at 2.5 V nominal the margin is 0.5 V, before any rail tolerance (R67/R68 are ToDo). The FPGA VOH under load is not specified. This also blocks moving EA to 1.8 V as a fix for U1_io-4: 1.8 V < 2.0 V means the regulator could never be enabled.
- **Evidence (design):** q.py `ref R26 U4`.
- **Evidence (spec):** MIC5219 DS20006021A p7: Enable logic-high ≥ 2.0 V; IENH 2–20 µA (25 µA over temperature). DS1001 has no VOH spec. **UNVERIFIED**.
- **Fix:** Keep isoV1 on a 2.5 V bank. Optionally raise R26 to 47k–100k to cut the load. Confirm the +2V5 setpoint.

### U1_io-6 — CHECK — isoV0 and isoV1 can enable both ISO sources at once
- **Ref.Pin / Net:** U1.G16 `isoV0` → U3.3 ON (TPS22919, switches +5V to ISO); U1.G17 `isoV1` → U4.3 EN (MIC5219 LDO output to ISO).
- **Problem:** Both outputs connect directly to `ISO`. If firmware or the bitstream drives both high, the 5 V load switch backfeeds the LDO output. Nothing in hardware prevents it. The power-on default is safe: R29 and R26 are 10k pull-downs, so both sources are off while the FPGA is high-Z.
- **Evidence (design):** q.py `net` shows U3.6 = U4.5 = `ISO`. Each EN pin has a 10k pull-down to GND.
- **Evidence (spec):** TPS22919 SLVSEN5B p4 §6.3: ON VIH ≥ 1 V, so it is driven correctly by 2.5 V. The backfeed behaviour of the MIC5219 output is outside this component's scope and belongs to the U3/U4 review.
- **Fix:** Interlock in RTL. Optionally add a hardware interlock, for example by deriving U4 EN from isoV1 AND NOT isoV0. Designer to confirm intent.

### U1_io-7 — CHECK — isoV2 trims the U4 feedback divider via R32, but all values are ToDo
- **Ref.Pin / Net:** U1.G18 `isoV2` → R32[ToDo] → `/FB_I` (U4.4, R34[ToDo] to ISO, R35[ToDo] to GND).
- **Problem:** The GPIO has three possible states, and each gives a different ISO voltage:
  - high-Z: R34/R35 only;
  - driven LOW: R32 in parallel with R35, so ISO goes up;
  - driven HIGH at 2.5 V: current injected into the FB node, so ISO goes down.

  None of these voltages can be computed because all three resistors are ToDo. The default after reset is high-Z, so the ISO voltage at first enable is whatever R34/R35 give. Interaction with U1_io-4: one of the three states is probably the 1.8 V class C.
- **Evidence (design):** q.py `ref R32 R34 R35`.
- **Evidence (spec):** The MIC5219 Vref/ADJ calculation belongs to the U4 review. Here: DS1001 p161 Table 4.5 gives VIN −0.4…VDDIO+0.4, and the FB node at about 1.24 V is within it, so the pin is OK.
- **Fix:** Define R32, R34 and R35. Document which isoV2 state gives which class.

### U1_io-8 — CHECK — J4 Extern I/O are 2.5 V LVCMOS with no protection
- **Ref.Pin / Net:** EB bank: U1.F18/F17/F15/D18/D17/E16/E15/C18/C17/B17/A17/D16/C16/C15/B15/A15 `Extern0,1,3–13,15–17` → J4 pins 14/12/17/10/9/15/21/8/7/6/5/19/13/11/4/3.
- **Problem:** The header connects bare FPGA balls. Inputs must stay ≤ VDDIO+0.4 = 2.9 V. A 3.3 V or 5 V peripheral would exceed that and damage the balls. J4 also exposes +2V5 (pin 1) and +1V8 (pin 2), which suggests 2.5 V peripherals, but the mating side is UNKNOWN (DESIGN_INTENT).
- **Evidence (design):** q.py `ref J4`. There are no series resistors and no ESD parts.
- **Evidence (spec):** DS1001 p161 Table 4.5: VIN max = VDDIO + 0.4 V. p157 Table 4.1: VDDIO abs-max 2.75 V.
- **Fix:** Document "2.5 V only" on the silkscreen or in docs. Optionally add series resistors or ESD protection if the header is user-facing.

### U1_io-9 — NOTE — Differential pairs on J4 are split or not adjacent
- **Ref.Pin / Net:** EB pair n = IO_EB_An/Bn. Naming is Extern(2n) = An and Extern(2n+1) = Bn.
- **Problem:** Pairs 2, 4, 5 and 8 land on adjacent J4 pins (10/9, 8/7, 6/5, 4/3). Pairs 0 (14/12), 3 (15/21) and 6 (19/13) are not adjacent. Pairs 1 and 7 are broken, because Extern2 and Extern14 are not on J4. If LVDS on J4 is wanted, only 4 pairs are usable. DS1001 p170 Table 5.2 says each A/B pair can be configured as a differential pair, and p162 Table 4.6 gives the LVDS figures.
- **Fix:** Only if differential use is intended: reassign J4 pins so that each An/Bn pair sits on adjacent pins.

### U1_io-10 — NOTE — CCGM1A2 bank pairing affects WB/NA
- **Problem:** On CCGM1A2, the WB balls connect to die 1A.EA and die 1B.WB together, and the NA balls connect to both dies' NA. Only one die may drive each ball (DS1001 p30 Fig 2.8, p165 Table 5.1). On A2, the EA/EB balls (iso_*, Extern) come from die 1B, while WC (PSRAM) comes from die 1A, so the ISO and Extern logic sit on a different die from the PSRAM. That only matters if the board is meant to accept A2 dies (ASSUMED in DESIGN_INTENT). It has no hardware impact, but the CCF/RTL must use the right die. A4: UNVERIFIED.

### U1_io-11 — NOTE — Net names do not match pin function
- `TranFTCO_N` is the TUSB1106 SOFTCON input (IC1.2, SCAS818E p4). It is active-HIGH, not "_N".
- `iso_ASO` (letter O) on the A side becomes `/ISO_AS0` (zero) on the B side.

Connectivity is correct in both cases. Rename for readability.

## 4. Open questions for designer
1. Should the board support ISO 7816 class C (1.8 V)? If yes, U1_io-4 is an ERROR and the EA/TXB voltage scheme needs redesign. Keep U1_io-5 in mind when choosing the fix.
2. Are `VGA_HSync`, `VGA_VSync`, `SUSPEND`, `RCV`, `EA_B8` deliberate spares or leftovers? Should `Extern2`/`Extern14` reach J4?
3. What is the J4 mating side, and what are its voltages? Is LVDS on J4 needed?
4. What are the intended values for R32/R34/R35 and the isoV2 state ↔ ISO voltage table?
5. What are the +2V5 (R67/R68) and +1V8 (R57/R58) divider values? Both rails are ToDo. The WB/EA/EB/NA/NB banks need +2V5 ≤ 2.7 V. The WC bank and PSRAM need +1V8 in 1.65–1.95 V.
6. Will the board ever sit with the FPGA unconfigured while USB J2 is plugged in? That decides how urgent U1_io-1 is.
7. Is the A2/A4 die compatibility goal still valid? (U1_io-10)
