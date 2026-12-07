# U1_power — CCGM1A1 (U1) power / GND / analog / SerDes / reset pins

## 1. Header
- **Part:** U1, Cologne Chip GateMate **CCGM1A1**, FBGA-324 (15×15 mm, 0.8 mm, 18×18). Symbol `OLIMEX_IC:CCGM1A1(FBGA-324)`, footprint `New_Libary:BGA-324_15x15mm_Layout18x18_P0.8mm_improvedUrsprung` (324 pads, all present, PCB pad net = schematic net for all 324 pins per pins/U1.md). No MPN in BOM.
- **Variant assumed:** CCGM1A1 is the fitted die (symbol + DESIGN_INTENT). A2 compatibility checked against DS1001 Table 5.4 + CCGM1A2 CSV; A4 only against Olimex EVB annotations (no A4 datasheet → UNVERIFIED).
- **Datasheets read:** `datasheets/GateMate_DS1001.pdf` (DS1001, "November 2026" edition, 201 p.): §2.10 Power Supply p131; GPIO bank note p29; PLL p102–103; SerDes PLL reg p58; §3.2 POR/Reset p136–139; Tab 4.1 abs-max p157; Tab 4.2 operation range p158; Fig 4.2/4.3 p160; Tab 4.3/4.4 SerDes p159; Tab 4.5 GPIO p161; Tab 4.7 PLL p162; Tab 4.8 reset p163; Fig 5.3/5.4 + A1/A2 rules p168–169; Tab 5.2 p170; Tab 5.3 (A1 pin list) p171–181; Tab 5.4 (A2) p182–192.
  `datasheets/TPS62A02A.pdf` (SLUSEG9E, Jun 2024): §6.3 ROC p4; §6.5 VFB/soft-start p5; §8.2.2.1–8.2.2.3 p12–13, Tab 8-2/8-3.
  `datasheets/MIC5219.pdf` p17 (Vref 1.242 V), p13 (EN). `datasheets/RP2040.pdf` p589 (FT pins), p591 Tab 640 (RUN), p592 (VPIN), p593 (RPU 50–80 kΩ).
  `/home/fynn/projects/MillerProject/references/gatemate_pin_list/gatemate-ccgm1a1-pinlist.csv` and `…ccgm1a2-pinlist.csv` (2024-05-13).
  Olimex GateMateA1-EVB Rev C schematic (reference only, not a spec).
- **Ball-map cross-check (scripted, all 324 balls):** symbol pin name = DS1001 Tab 5.3 = CCGM1A1 CSV for every ball (only cosmetic `NC` vs `N.C.` at N16). A1 vs A2 (Tab 5.4 / CSV) differ only at U11/U13/V11/V12/V13 (SerDes renamed SER0_*), U14/U16/V14/V16 (GND → SER1_RX_P/TX_P/RX_N/TX_N) and V15 (POR_ADJ → SER1_RTERM). All power balls (78) and the other 70 GND balls are identical on A1/A2. Counts match Tab 5.2 p170: 78 power, 74 GND (A1).

### VDD_CORE divider (U14 TPS62A02A, VFB = 0.600 V typ, 0.591–0.609 V, SLUSEG9E §6.5 p5; Vout = VFB·(1+R1/R2), Eq. 2 p12)
R53 = 1 k top; bottom = R54 2 k ‖ R61 3.01 k ‖ R64 6.04 k **(R64 is DNP)**. **rails.md / CHECKPOINT value 1.199 V is wrong — it counts the DNP R64.** Tolerance range assumes ±1 % resistors (BOM gives no tolerance → assumption):

| Fitted bottom resistors | R2 | Vout nom | Vout range | DS1001 mode (Tab 4.2 p158) |
|---|---|---|---|---|
| R54 | 2000 Ω | 0.900 V | 0.881–0.920 V | low power 0.85–0.95 ✓ |
| R54+R64 | 1502.5 Ω | 0.999 V | 0.977–1.023 V | economy 0.95–1.05 ✓ |
| **R54+R61 (as built)** | 1201.6 Ω | **1.099 V** | **1.073–1.126 V** | **speed 1.05–1.15 ✓** |
| R54+R61+R64 | 1002.2 Ω | 1.199 V | 1.169–1.229 V | none – > 1.15 V op max, can exceed 1.20 V abs max (Tab 4.1 p157) ✗ |

## 2. Pin table (in-scope pins)
GND group — **70 balls on net `GND`, all OK** (DS Tab 5.3 type Ground; Tab 5.2 p170 "all ground pins must be connected"): A1, A7, A10, A13, A18, B16, C1, E5, E7, E9, E11, E13, E18, F1, F6, F8, F10, F12, F14, G5, G7, G9, G11, G13, H6, H8, H10, H12, H14, H18, J1, J5, J7, J9, J11, J13, K6, K8, K10, K12, K14, L5, L7, L9, L11, L13, L18, M1, M6, M8, M10, M12, M16, N7, N9, N12, N17, P4, P7, P9, R12, R16, T4, T11, T17, U15, V1, V6, V9, V18.

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| A2 | VDD_WC | `+1V8` | CHECK | Bank WC on +1V8; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +1V8 is actually 1.8 V – divider values ToDo (U1_power-2). Devices: PSRAM U10/U11 (VCC +1V8, LY68S3200) – level match OK at nominal |
| A5 | VDD_NA | `+2V5` | CHECK | Bank NA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| A16 | VDD_EB | `+2V5` | CHECK | Bank EB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: J4 user header (J4.1 = +2V5) – level match OK at nominal |
| B7 | VDD_NA | `+2V5` | CHECK | Bank NA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| B10 | VDD_NB | `+2V5` | CHECK | Bank NB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| B13 | VDD_NB | `+2V5` | CHECK | Bank NB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| B18 | VDD_EB | `+2V5` | CHECK | Bank EB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: J4 user header (J4.1 = +2V5) – level match OK at nominal |
| C2 | VDD_WC | `+1V8` | CHECK | Bank WC on +1V8; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +1V8 is actually 1.8 V – divider values ToDo (U1_power-2). Devices: PSRAM U10/U11 (VCC +1V8, LY68S3200) – level match OK at nominal |
| D5 | VDD_WC | `+1V8` | CHECK | Bank WC on +1V8; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +1V8 is actually 1.8 V – divider values ToDo (U1_power-2). Devices: PSRAM U10/U11 (VCC +1V8, LY68S3200) – level match OK at nominal |
| E6 | VDD_NA | `+2V5` | CHECK | Bank NA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| E8 | VDD_NA | `+2V5` | CHECK | Bank NA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| E10 | VDD_NB | `+2V5` | CHECK | Bank NB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| E12 | VDD_NB | `+2V5` | CHECK | Bank NB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| E14 | VDD_EB | `+2V5` | CHECK | Bank EB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: J4 user header (J4.1 = +2V5) – level match OK at nominal |
| E17 | VDD_EB | `+2V5` | CHECK | Bank EB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: J4 user header (J4.1 = +2V5) – level match OK at nominal |
| F2 | VDD_WC | `+1V8` | CHECK | Bank WC on +1V8; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +1V8 is actually 1.8 V – divider values ToDo (U1_power-2). Devices: PSRAM U10/U11 (VCC +1V8, LY68S3200) – level match OK at nominal |
| F5 | VDD_WC | `+1V8` | CHECK | Bank WC on +1V8; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +1V8 is actually 1.8 V – divider values ToDo (U1_power-2). Devices: PSRAM U10/U11 (VCC +1V8, LY68S3200) – level match OK at nominal |
| F7 | VDD_NA | `+2V5` | CHECK | Bank NA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| F9 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| F11 | VDD_NB | `+2V5` | CHECK | Bank NB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: no I/O used (bank unused, powered per DS p29 note) – level match OK at nominal |
| F13 | VDD_EB | `+2V5` | CHECK | Bank EB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: J4 user header (J4.1 = +2V5) – level match OK at nominal |
| G6 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| G8 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| G10 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| G12 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| G14 | VDD_EA | `+2V5` | CHECK | Bank EA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TXB0108 U6 A-side (VCCA=+2V5), U3 ON, U4 EN, R32 – level match OK at nominal |
| H5 | VDD_WB | `+2V5` | CHECK | Bank WB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TUSB1106 IC1 VCC(I/O) = +2V5 via R55 0R – level match OK at nominal |
| H7 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| H9 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| H11 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| H13 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| H17 | VDD_EA | `+2V5` | CHECK | Bank EA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TXB0108 U6 A-side (VCCA=+2V5), U3 ON, U4 EN, R32 – level match OK at nominal |
| J2 | VDD_WB | `+2V5` | CHECK | Bank WB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TUSB1106 IC1 VCC(I/O) = +2V5 via R55 0R – level match OK at nominal |
| J6 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| J8 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| J10 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| J12 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| J14 | VDD_EA | `+2V5` | CHECK | Bank EA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TXB0108 U6 A-side (VCCA=+2V5), U3 ON, U4 EN, R32 – level match OK at nominal |
| K5 | VDD_WB | `+2V5` | CHECK | Bank WB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TUSB1106 IC1 VCC(I/O) = +2V5 via R55 0R – level match OK at nominal |
| K7 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| K9 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| K11 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| K13 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| L6 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| L8 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| L10 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| L12 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| L14 | VDD_EA | `+2V5` | CHECK | Bank EA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TXB0108 U6 A-side (VCCA=+2V5), U3 ON, U4 EN, R32 – level match OK at nominal |
| L17 | VDD_EA | `+2V5` | CHECK | Bank EA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TXB0108 U6 A-side (VCCA=+2V5), U3 ON, U4 EN, R32 – level match OK at nominal |
| M2 | VDD_WB | `+2V5` | CHECK | Bank WB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TUSB1106 IC1 VCC(I/O) = +2V5 via R55 0R – level match OK at nominal |
| M5 | VDD_WB | `+2V5` | CHECK | Bank WB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: TUSB1106 IC1 VCC(I/O) = +2V5 via R55 0R – level match OK at nominal |
| M7 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| M9 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| M11 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| M13 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| N5 | VDD_WA | `+2V5` | CHECK | Bank WA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: config bank: RP2040 JTAG (IOVDD +2V5), CFG_SET1 pulls to +2V5, U5 flash (DNP, VCC +2V5) – level match OK at nominal |
| N6 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| N8 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| N10 | VDD | `VDD_CORE` | OK | Core supply. U14 divider with fitted parts → 1.099 V nom (1.073–1.126 V) = speed mode 1.05–1.15 V (DS1001 p158 Tab 4.2); see U1_power-3/-4 |
| N11 | VDD_SB | `+2V5` | CHECK | Bank SB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO, LEDs, CLK inputs – level match OK at nominal |
| N13 | VDD_SB | `+2V5` | CHECK | Bank SB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO, LEDs, CLK inputs – level match OK at nominal |
| N18 | VDD_SB | `Net-(R16-Pad1)` | CHECK | VDD_SB via R16 0R (fitted) to +2V5; R17 200R (DNP) to GND. Correct for A1/A2 (DS p177/p188: VDD_SB on both). A4 option (Olimex EVB note: ball = SER_RTERM3 in A4) UNVERIFIED; rail voltage undefined (U1_power-2); see U1_power-9 |
| P3 | VDD_WA | `+2V5` | CHECK | Bank WA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: config bank: RP2040 JTAG (IOVDD +2V5), CFG_SET1 pulls to +2V5, U5 flash (DNP, VCC +2V5) – level match OK at nominal |
| P5 | VDD_WA | `+2V5` | CHECK | Bank WA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: config bank: RP2040 JTAG (IOVDD +2V5), CFG_SET1 pulls to +2V5, U5 flash (DNP, VCC +2V5) – level match OK at nominal |
| P6 | VDD_SA | `+2V5` | CHECK | Bank SA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO (IOVDD +2V5), J3 (VTref +2V5) – level match OK at nominal |
| P8 | VDD_SA | `+2V5` | CHECK | Bank SA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO (IOVDD +2V5), J3 (VTref +2V5) – level match OK at nominal |
| P10 | VDD_SA | `+2V5` | CHECK | Bank SA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO (IOVDD +2V5), J3 (VTref +2V5) – level match OK at nominal |
| P16 | VDD_PLL | `/Power/VDD_PLL` | OK | VDD_CORE → R39 1Ω → C47 4.7µF (RC fc≈34 kHz) = 'noise filter' (p131). Same range as VDD (Tab 4.7 p162 speed 1.05–1.15 V); drop ≈ 4×3 mW/1.1 V≈11 mA·1Ω≈11 mV → ≥1.06 V OK |
| R15 | VDD_SB | `+2V5` | CHECK | Bank SB on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO, LEDs, CLK inputs – level match OK at nominal |
| T1 | VDD_WA | `+2V5` | CHECK | Bank WA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: config bank: RP2040 JTAG (IOVDD +2V5), CFG_SET1 pulls to +2V5, U5 flash (DNP, VCC +2V5) – level match OK at nominal |
| T14 | VDD_CLK | `+2V5` | CHECK | +2V5: within 1.62–2.75 V POR range (Tab 4.8 p163) and 1.1–2.7 V (p131) at nominal; rail value ToDo (U1_power-2). Supplies RST_N/SER_CLK/POR_ADJ inputs (p131) |
| T16 | VDD_SER_PLL | `/Power/VDD_SER_PLL` | CHECK | VDD_CORE → R81 1Ω → C48 4.7µF; 1.07–1.13 V vs 1.00–1.15 V (Tab 4.2) OK, vs 1.10 V max Tab 4.3 marginal (U1_power-6) |
| T18 | VDD_SB | `Net-(R18-Pad1)` | CHECK | VDD_SB via R16 0R (fitted) to +2V5; R17 200R (DNP) to GND. Correct for A1/A2 (DS p177/p188: VDD_SB on both). A4 option (Olimex EVB note: ball = SER_RTERM2 in A4) UNVERIFIED; rail voltage undefined (U1_power-2); see U1_power-9 |
| U3 | VDD_WA | `+2V5` | CHECK | Bank WA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: config bank: RP2040 JTAG (IOVDD +2V5), CFG_SET1 pulls to +2V5, U5 flash (DNP, VCC +2V5) – level match OK at nominal |
| U6 | VDD_SA | `+2V5` | CHECK | Bank SA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO (IOVDD +2V5), J3 (VTref +2V5) – level match OK at nominal |
| U9 | VDD_SA | `+2V5` | CHECK | Bank SA on +2V5; within 1.1–2.7 V (DS p131, Tab 4.5 p161) only if +2V5 is actually 2.5 V – divider values ToDo (U1_power-2). Devices: RP2040 U7 GPIO (IOVDD +2V5), J3 (VTref +2V5) – level match OK at nominal |
| U12 | VDD_SER | `/Power/VDD_SER` | CHECK | VDD_CORE → R82 1Ω → C49+C72 (2×4.7µF). Drop ≤48 mA·1Ω (Tab 4.4 p159) → 1.02–1.126 V: OK vs Tab 4.2 (1.00–1.15 V) but max exceeds Tab 4.3 (1.10 V) at no-load high corner – DS inconsistent (U1_power-6). Also tied to N16 via R40 (DNP) |
| V17 | VDD_SER | `/Power/VDD_SER` | CHECK | VDD_CORE → R82 1Ω → C49+C72 (2×4.7µF). Drop ≤48 mA·1Ω (Tab 4.4 p159) → 1.02–1.126 V: OK vs Tab 4.2 (1.00–1.15 V) but max exceeds Tab 4.3 (1.10 V) at no-load high corner – DS inconsistent (U1_power-6). Also tied to N16 via R40 (DNP) |
| U14 | GND (A2: SER1_RX_P) | `Net-(R41-Pad2)` → R41 0R **DNP** → GND | ERROR | A1: internally GND, may be open (p168 Case 1b) but Tab 5.2 p170 requires all 74 GND connected; A2: SER1_RX_P, must be open if SER1 unused (p168 Case 2b). Needs variant BOM (U1_power-1) |
| U16 | GND (A2: SER1_TX_P) | `Net-(R42-Pad2)` → R42 0R **DNP** → GND | ERROR | **A1: "It is very important to connect pin U16 to ground" – NOT internally grounded** (p168 Case 1a, Fig 5.4 "A1: U16 must be connected to GND"). Floats in current BOM (U1_power-1) |
| V14 | GND (A2: SER1_RX_N) | `Net-(R43-Pad2)` → R43 0R **DNP** → GND | ERROR | As U14 (p168 Case 1b / 2b; Tab 5.2) (U1_power-1) |
| V16 | GND (A2: SER1_TX_N) | `Net-(R44-Pad2)` → R44 0R **DNP** → GND | ERROR | A1: internally GND, "can be connected to ground or left open" (p168 Case 1a) but Tab 5.2 all-GND rule; A2: SER1_TX_N, leave open (Case 2a) (U1_power-1) |
| N16 | NC (N.C.) | `Net-(U1G-NC)` → R40 0R **DNP** → VDD_SER | OK | "Not connected. This pin must be left open" (Tab 5.3 p177, both CSVs) – open with R40 DNP. R40 is the A4 option (Olimex note "N16 is VDD_SER in A4", UNVERIFIED). Never fit for A1/A2 (U1_power-9) |
| V15 | POR_ADJ (A2: SER1_RTERM) | `Net-(U1H-POR_ADJ)` → R77 200Ω **DNP** → GND | OK | A1: leave open for VDD_CLK 1.8–2.7 V (p137, p168 Case 1c) – open. R77 = R3b position; R3b ≤ 100 kΩ ⇒ permanent reset when POR is enabled (p137). A2: SER1_RTERM, open if SER1 unused (Case 2c), 200 Ω if used (p169 c). Variant note U1_power-10 |
| T15 | RST_N | `~{RST_FPGA}` | WARNING | Active-low, Schmitt, internal pull-up (p136, CSV). Net: R76 10k → PG_Core (R84 100k → +5V, TPS62A02A PG open-drain), C4 100n → GND, button FPGA_RST1 via R1 1k, LED FPGA_RST2+R45 2k from +2V5, R78 10k→+2V5 DNP, RP2040 RUN (U7.26) via R10 100Ω, J4.25. POR disabled (POR_EN open) ⇒ RST_N must provide rising edge after supplies stable (§3.2.3 p138) – satisfied (calc U1_power-5), but idle level ≈3.0 V > VDD_CLK+0.4 V (U1_power-5); RP2040 shares net (U1_power-8) |
| U1 | POR_EN/IO_WA_A3 (context row; ball owned by WA-bank review) | `unconnected-(…PadU1)` | OK | Open ⇒ internal pull-down ⇒ "Reset state depends only on the RST_N signal" (p136, p138 §3.2.3). Consistent with RST_N RC/PG circuit |
| T12 | SER_CLK | `SER_CLK_P` → J4.18 | CHECK | Ref-clock input (VDD_CLK domain, p131), LVDS or single-ended (p102); 100–125 MHz, ≤1 ps jitter (Tab 4.3 p159). Only goes to header J4; R12 (100Ω diff.) DNP – internal termination available (PLL_REF_RTERM, p58). Floats when nothing is plugged; DS gives no rule for unused SER_CLK (U1_power-11) |
| T13 | SER_CLK_N | `SER_CLK_N` → J4.16 | CHECK | As T12; input "disabled" after reset (CSV) |
| U11 | SER_RX_P | `SER_RX_P` → J4.26 | CHECK | Direct to 2.54 mm header, no AC coupling; DS p169 a): "Typically, AC coupling … is required"; RX "disabled" after reset (CSV) so unused/open is harmless (U1_power-11) |
| V11 | SER_RX_N | `SER_RX_N` → J4.24 | CHECK | As U11 |
| U13 | SER_TX_P | `SER_TX_P` → J4.20 | CHECK | TX high-Z after reset (CSV); no AC-coupling caps (p169 a); 5 Gbit/s over pin header – SI not plausible beyond low rates (U1_power-11) |
| V13 | SER_TX_N | `SER_TX_N` → J4.22 | CHECK | As U13 |
| V12 | SER_RTERM | `Net-(U1A-SER_RTERM)` → R20 200 → GND | CHECK | Calibration reference RTERM,REF = 198–202 Ω (Tab 4.3 p159) ⇒ 200 Ω **±1 %** required (also Fig 5.4 "200R"). R20 value 200 OK, tolerance/MPN not in BOM (U1_power-12) |

## 3. Findings

**U1_power-1 — ERROR — U1.U16 (and U14, V14, V16) — nets `Net-(R41..R44-Pad2)`**
- Problem: with the fitted CCGM1A1 die, ball U16 floats. The current BOM is neither a valid A1 build nor a deliberately documented A2 build.
- Evidence (design): U1.U14→R41, U1.U16→R42, U1.V14→R43, U1.V16→R44. All four are 0 Ω to GND, and all four are DNP (netlist and bom.csv line 132 for R42). ERC flags "Pin GND not connected to ground net" for these four balls (erc.md l.331–334).
- Evidence (spec):
  - DS1001 p168 Fig 5.4: "A1: U16 must be connected to GND".
  - DS1001 p168 Case 1a: "It is very important to connect pin U16 to ground instead! Only pin V16 is internally connected to ground".
  - DS1001 p170 Tab 5.2: A1 has 74 ground pins, "All … ground pins must be connected". 74 = 70 on GND + these 4.
  - For A2 these balls are SER1_RX_P/TX_P/RX_N/TX_N and "should be left open" when SER1 is unused (p168 Case 2a/b).
- Fix: create explicit assembly variants.
  - A1 BOM: fit R41, R42, R43, R44 = 0 Ω. R42 is mandatory.
  - A2 BOM: all four DNP.
  - Add a schematic text note on the variants.

**U1_power-2 — ERROR — all VDD_xx banks + VDD_CLK (+2V5), VDD_WC (+1V8)**
- Problem: the FPGA I/O and clock supply voltages are undefined. The feedback resistors of both LDOs have the value "ToDo": U12 (+2V5) R67/R68 and U9 (+1V8) R57/R58.
- Consequence: VDDIO 1.1–2.7 V (DS p131, Tab 4.5 p161) and the 2.75 V absolute maximum (Tab 4.1 p157) cannot be verified, and the board cannot be built as drawn.
- Evidence (design): `q.py val R57 R58 R67 R68` → value `ToDo`. These rails feed 41 FPGA balls on +2V5 (incl. VDD_CLK T14) and 5 VDD_WC balls on +1V8.
- Evidence (spec): MIC5219 Vout = 1.242 V·(1+R1/R2) (MIC5219.pdf p17).
- Fix:
  - +2V5: R67 = 10.2 kΩ, R68 = 10.0 kΩ → 2.509 V.
  - +1V8: R57 = 4.53 kΩ, R58 = 10.0 kΩ → 1.805 V.
  - Use 1 % parts. Final values are for the U9/U12 review, within the MIC5219 resistor guidance.

**U1_power-3 — WARNING — VDD (28 balls), net `VDD_CORE`, divider option R64**
- Problem: fitting R64 together with R54+R61 gives 1.169–1.229 V. That is above the 1.15 V speed-mode maximum (Tab 4.2 p158) and can exceed the 1.20 V absolute maximum for VDD, VDD_PLL, VDD_SER and VDD_SER_PLL (Tab 4.1 p157).
- The as-built configuration (R64 DNP) is correct: 1.073–1.126 V, speed mode (calculation in §1).
- Note: rails.md and CHECKPOINT state 1.199 V. That is wrong because it includes the DNP R64.
- Evidence (design): R53 = 1 k; R54 = 2 k; R61 = 3.01 k; R64 = 6.04 k DNP (all on Net-(U14-FB)).
- Evidence (spec): TPS62A02A VFB 591–609 mV (SLUSEG9E §6.5 p5), Eq. 2 p12.
- Fix: add a schematic note that R61 and R64 are mutually exclusive.
  - 0.9 V = R54 only.
  - 1.0 V = R54 + R64.
  - 1.1 V = R54 + R61.
  - Never fit all three.

**U1_power-4 — WARNING — net `VDD_CORE` decoupling vs U14 (cross-ref U14 review)**
- Problem: the capacitance directly on VDD_CORE is 17×4.7 µF + 1×22 µF = 101.9 µF nominal (≈85 µF after DC-bias derating). TPS62A02A "is designed to operate with an output capacitor of 10 µF to 47 µF".
- Evidence (design): C40–C61 (17×4u7 0402) and C71 22u 0805, all in sheet /Power/. C47, C48, C49 and C72 sit behind 1 Ω resistors and are excluded from the total.
- Evidence (spec): SLUSEG9E §8.2.2.3 p13; Tab 8-3 p12 (for 0.6–1.2 V: 22 µF or 2×22 µF); §6.3 p4 COUT nom 44 µF for VOUT < 1.2 V.
- Fix: verify loop stability by bench step-load test or TI simulation, or reduce the bulk directly on VDD_CORE toward ≤ 47 µF effective and keep the small 0402 parts at the BGA.

**U1_power-5 — WARNING — U1.T15 RST_N, net `~{RST_FPGA}` (also RP2040 U7.26 RUN)**
- Problem 1, idle level too high: when PG is released, R84 (100 k to +5V) and R76 (10 k) pull the reset node above the VDD_CLK rail.
  - Thevenin estimate:
    - 5 V via 110 k;
    - FPGA internal pull-up ≈50 k (Tab 4.5 p161, a GPIO value applied to RST_N because it is in the VDD_CLK domain, p131);
    - RP2040 RUN pull-up 50–80 k to IOVDD = +2V5 (RP2040.pdf p593).
  - Result: V(RST) ≈ 2.96–3.05 V.
  - Limits exceeded:
    - VIN max = VDDIO + 0.4 = 2.9 V (DS Tab 4.5 p161).
    - RP2040 VPIN max = IOVDD + 0.5 = 3.0 V (RP2040.pdf p592): at or above the limit.
  - The LED FPGA_RST2 is reverse-biased by about 0.5 V, which is harmless.
- Problem 2, back-powering at power-up: PG_Core also enables U12, so at the moment PG releases, +2V5 is still 0 V. RST then back-feeds about 45 µA from +5V into VDD_CLK and RP2040 IOVDD through the input clamps.
- Sequencing (§3.2.3 p138 requires a rising edge after stable supply):
  - After PG release, C4 (100 n) charges through 110 k toward 5 V and reaches VIH ≈ 0.61–0.67 × 2.5 V ≈ 1.6 V after ≈ 110 k·100 n·ln(5/3.4) ≈ 4 ms.
  - The +2V5 LDO start-up time is not specified in MIC5219.pdf (no CBYP on the ADJ version, p13) → UNVERIFIED. It is probably much shorter, so the edge is probably adequate.
- Evidence (design): R84 100k (+5V ↔ PG_Core); R76 10k (PG_Core ↔ ~{RST_FPGA}); R85 0R ↔ U14.PG; C4 100n; R10 100Ω ↔ U7.26 RUN; R78 10k → +2V5 DNP.
- Fix:
  - Replace R76 with a small Schottky (e.g. BAT54, anode on RST, cathode on PG_Core), so PG can only pull RST low.
  - Fit R78 (10 k → +2V5) as the pull-up.
  - The low level is then ≈ Vf ≈ 0.3 V, which is below VIL 0.31·VDD_CLK ≈ 0.78 V (Tab 4.5).

**U1_power-6 — CHECK — U12/V17 VDD_SER (`/Power/VDD_SER`), T16 VDD_SER_PLL**
- Problem: DS1001 is self-inconsistent on the SerDes supply maximum.
  - Tab 4.2 p158 gives 1.00–1.15 V; the CSV gives "1.0 V to 1.1 V ±50 mV". As built (1.02–1.126 V incl. a 48 mA·1 Ω drop, Tab 4.4 p159) this is OK.
  - Tab 4.3 p159 gives max 1.10 V, which the high corner (1.126 V at no load) exceeds.
- Mode dependency: if the core divider is set to economy (1.0 V) or low power (0.9 V), VDD_SER and VDD_SER_PLL fall below 1.00 V and SerDes is out of spec. The Olimex EVB notes "SerDes is not working when VDD_CORE = 0.9 V".
- Evidence (design): R82 1Ω VDD_CORE → VDD_SER (C49, C72 4.7 µF); R81 1Ω → VDD_SER_PLL (C48 4.7 µF).
- Fix: document "SerDes only in speed mode". Optionally ask Cologne Chip which maximum is valid.

**U1_power-7 — CHECK — VDD_CORE operating mode**
- DESIGN_INTENT says the "normal" mode is assumed and mentions 1.0/1.1/1.2 V. DS1001 defines only low power (0.9 V), economy (1.0 V) and speed (1.1 V) (p131, Tab 4.2 p158). There is no "normal" mode, and 1.2 V is not a valid mode (see -3).
- The as-built value is 1.1 V (speed). The designer should confirm this.

**U1_power-8 — CHECK — net `~{RST_FPGA}` includes RP2040 RUN (U7.26) via R10**
- Consequences of sharing the net:
  - The FPGA reset button, J4.25 and the PG_Core sequencing also reset the RP2040 (the JTAG programmer and USB CDC).
  - The RP2040 cannot actively reset the FPGA, because RUN is input-only (RP2040.pdf p591 Tab 640).
- Is this intended? If the goal is "RP2040 can reset the FPGA", connect a free RP2040 GPIO (open-drain behaviour) instead.

**U1_power-9 — CHECK — N18/T18 VDD_SB (R16–R19), N16 NC (R40): A4 option**
- Topology:
  - N18 and T18 go via R16/R18 (0 Ω, fitted) to +2V5.
  - Alternatively, R17/R19 (200 Ω, DNP) go to GND.
  - N16 can be connected via R40 (DNP) to VDD_SER.
- For A1 and A2 the as-built state is correct: DS Tab 5.3/5.4 give VDD_SB at N18/T18 on both dies, and N16 "must be left open".
- The Olimex EVB (reference, not a spec) states that in A4, N18 = SER_RTERM3, T18 = SER_RTERM2 and N16 = VDD_SER. The swap (R16/R18 DNP, R17/R19 + R40 fitted) is therefore plausible, but there is no A4 datasheet → UNVERIFIED.
- Olimex also notes that A4 turns IO_SB_A0–B3 balls (U17, U18, R17, R18, P17, P18, M17, M18) into SER2/3 lanes. These balls are unconnected here, so that is OK.
- Requirements and risks:
  - R17/R19 must be 200 Ω ±1 % (RTERM,REF, Tab 4.3 p159).
  - Never fit R16+R17 (or R18+R19) together: that puts 2.5 V across 200 Ω = 12.5 mA into the RTERM pin.
  - Never fit R40 with an A1/A2 die.

**U1_power-10 — NOTE — V15 POR_ADJ / R77**
- R77 (200 Ω to GND, DNP) is the A2 SER1_RTERM option (p169 c). With A1 it is the R3b position: R3b ≤ 100 kΩ gives a permanent reset (p137). That only matters if the POR is ever enabled (POR_EN tied to VDD_WA); with POR_EN open the POR does not control reset (p136).
- Fix: list R77 in the variant table as "A2 + SER1 used only".

**U1_power-11 — CHECK — SerDes lane and SER_CLK on J4 (U11, V11, U13, V13, T12, T13)**
- The TX and RX pairs are wired DC-coupled straight to a 2.54 mm socket, whereas "Typically, AC coupling C1 and C2 is required" (p169 a). The DS specifies up to 5 Gbit/s (Tab 4.3); the header limits usable rates.
- SER_CLK_P/N are on the header with R12 DNP. The internal reference termination (PLL_REF_RTERM, p58) is available.
- Unused/floating: TX outputs are high-Z and RX inputs disabled after reset (CSV), so they are harmless. DS1001 gives no rule for a floating SER_CLK.
- Fix: confirm intent and rate. Add 100 nF AC-coupling footprints on TX (and on RX if the far end needs them).

**U1_power-12 — CHECK — V12 SER_RTERM, R20**
- The value of 200 is correct. Tolerance must be ±1 % (RTERM,REF 198–202 Ω, Tab 4.3 p159).
- The BOM has no tolerance or MPN. Fix: specify 200 Ω 1 % (0.1 % preferred).

**U1_power-13 — NOTE — decoupling (all rails)**
- DS1001 gives no count or value requirement for decoupling. The only guidance is that core/PLL/SerDes supplies "should be connected to noise filters" (p131). The counts are therefore not checkable against a spec.
- As built (sheetpath attribution from the netlist):

| Rail | FPGA balls | Capacitors | Notes |
|---|---|---|---|
| +2V5 | 41 | /FpgaIOs/: 5×4.7 µF + 5×100 nF; /FpgaMisc/: 1×4.7 µF + 4×100 nF (+1 DNP) | Fewer than one cap per ball group |
| +1V8 | 5 (VDD_WC) | C34 100 nF, C35 4.7 µF on /FpgaIOs/ | Plus C68, C69 and C70 elsewhere |
| VDD_PLL | 1 | C47 (behind R39 1 Ω) | RC low-pass ≈34 kHz |
| VDD_SER_PLL | 1 | C48 (behind R81 1 Ω) | RC low-pass ≈34 kHz |
| VDD_SER | 2 | C49 + C72 (behind R82 1 Ω) | RC low-pass ≈17 kHz |

- The RC low-passes against the 2.4 MHz buck give roughly 30–40 dB attenuation, which satisfies "noise filter".
- The Olimex EVB (reference only) uses noticeably more 100 nF / 1 nF capacitors per rail group.
- Capacitor voltage rating and dielectric are not given in the BOM → UNVERIFIED.
- Suggestion: add 100 nF at each VDDIO ball group (one per bank side), and specify X5R/X7R ≥ 6.3 V.

**U1_power-14 — CHECK — core current capability (cross-ref U14)**
- L3 = DFE252012F-1R0M, which TI lists as the inductor for the 1 A TPS62A01 option (SLUSEG9E Tab 8-2 p12: "DFE252012F-1R0M (1A) / XGL3520-102MEC (2A)").
- CCGM1A1 core power reaches about 2 W at 1.1 V (≈1.8 A) under full LFSR stress (DS Fig 4.2 p160). Leakage alone is 170 mA at 85 °C in speed mode (Tab 4.2).
- For a RISC-V SoC this is probably well below that load, but the designer should confirm the expected core current against the L3 rating.

## 4. Open questions for designer
1. Which die is fitted for the first build (A1 assumed)? Please provide an explicit variant BOM for R16–R19, R40–R44 and R77. -1 requires R41–R44 fitted for A1.
2. What voltages are intended for +2V5 and +1V8? Please give the R57/R58/R67/R68 values (-2).
3. Is the intended core mode speed (1.1 V, as built)? Is the 1.2 V combination (R64 + R61) meant to exist at all (-3, -7)?
4. Should the RP2040 RUN pin really share the FPGA reset net? Should the RP2040 be able to reset the FPGA (-8)?
5. Is the SerDes lane on J4 meant to be used? At what rate, and with what far-end device and coupling (-11)?
6. What is the expected maximum core current (design utilisation and clock) relative to the 1 A inductor and the 47 µF COUT limit (-4, -14)?
7. Is there an A4 pin list from Cologne Chip, needed to confirm the R16–R19/R40 swap (-9)?
