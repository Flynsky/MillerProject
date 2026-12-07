# leds_buttons — LEDs, push buttons, CFG DIP switch (Phase 1 review)

## 1. Header

| Ref | Value / symbol | Footprint | Exact variant assumed | Datasheet |
|---|---|---|---|---|
| CFG_DONE1 | GREEN, Device:LED_Small | LED_SMD:LED_0402_1005Metric | generic 0402 green LED, no MPN | none – UNVERIFIED |
| CFG_FAIL1 | RED, Device:LED_Small | LED_0402_1005Metric | generic 0402 red, no MPN | none – UNVERIFIED |
| FPGA_LED1 | GREEN | LED_0402_1005Metric | generic 0402 green, no MPN | none – UNVERIFIED |
| FPGA_RST2 | RED | LED_0402_1005Metric | generic 0402 red, no MPN | none – UNVERIFIED |
| JTAG_LED1 | YELLOW | LED_0402_1005Metric | generic 0402 yellow, no MPN | none – UNVERIFIED |
| PWR_LED1, PWR_LED2 | GREEN | LED_0402_1005Metric | generic 0402 green, no MPN | none – UNVERIFIED |
| FPGA_BUT1, FPGA_RST1, RP-BOOT1 | 434133025816 (Switch:SW_Push) | Button_Switch_SMD:SW_Push_1P1T_NO_Vertical_Wuerth_434133025816 | Würth 434133025816 | **not available – mechanical pinout UNVERIFIED** |
| CFG_SET1 | DSHP04TS-S (OLIMEX_Buttons:DSHP04TS-S) | Button_Switch_SMD:SW_DIP_SPSTx04_Slide_KingTek_DSHP04TS_W7.62mm_P1.27mm | KingTek DSHP04TS-S 4-pos SPST slide | **not available – pinout UNVERIFIED** |

Associated parts evaluated (values from `q.py ref`): R45/R46/R51/R52/R60/R65/R83 = 2k (0402), R49 = 1.5k, Q1 = MMBT2222A, R11 = 10k, R13 = 33 Ω, C19 = 100 nF, R1 = 1k, R10 = 100 Ω, R76 = 10k, R78 = 10k **DNP**, R84 = 100k, R85 = 0 Ω, C4 = 100 nF, R14 = 10k, R15 = 1k, R72–R75 = 10k.

Primary sources read:
- `datasheets/GateMate_DS1001.pdf` (DS1001, November 2026): p.136 §3.2.1 (RST_N), p.138–139 §3.2.3 / Fig 3.5, p.140 §3.3.1 Table 3.1 (CFG_MD), p.141 Table 3.2 (configuration signal bank), p.143 Table 3.3 (CFG_DONE/CFG_FAILED_N), p.144 (CFG_FAILED_N pull-up, Fig 3.9), p.148 §3.4.4 (JTAG configuration), p.157 Table 4.1 (abs max), p.161 Table 4.5 (GPIO DC).
- `datasheets/RP2040.pdf` (RP2040 datasheet): p.14 §1.4.2 (RUN), p.165 (RUN reset), p.589 Table 635 (pin types / FT), Table 639/640 (RUN pin 26, pull-up), p.590 Table 643 (abs max VPIN), p.591–592 Table 646 (IO DC @ IOVDD = 2.5 V).
- `datasheets/RP2040_hw_design.pdf` p.10 (QSPI_SS / BOOTSEL: 1 kΩ series to button, optional 10 kΩ pull-up).
- `datasheets/MMBT2222A.pdf` (Diodes DS30041 Rev.18-2): p.1 pinout figure (no pin numbers shown), p.4 ON characteristics (hFE, VCE(sat)).
- KiCad 10 stock footprints `/usr/share/kicad/footprints/LED_SMD.pretty/LED_0402_1005Metric.kicad_mod`, `Button_Switch_SMD.pretty/SW_Push_1P1T_NO_Vertical_Wuerth_434133025816.kicad_mod`, `Button_Switch_SMD.pretty/SW_DIP_SPSTx04_Slide_KingTek_DSHP04TS_W7.62mm_P1.27mm.kicad_mod`, and the footprints embedded in `MillerV2.kicad_pcb` (pad numbers, coordinates and nets extracted with a script; read-only).
- Reference only: Olimex GateMateA1-EVB Rev C schematic (rendered crops of FPGA reset / CFG / PGM-DBG blocks).

Global assumptions:
- **+2V5 nominal value is ASSUMED 2.5 V** — its divider R67/R68 is "ToDo" (rails.md), so every LED current below on +2V5 is conditional on the final rail value.
- **LED Vf ASSUMED** (no MPN/datasheet): red 1.8–2.2 V, yellow 1.9–2.2 V, green 2.0–3.0 V (2.0–2.2 V for GaP/AlInGaP "yellow-green" ~570 nm parts; 2.7–3.2 V for InGaN "true green" ~525 nm parts). +5V ASSUMED 4.75–5.25 V (USB VBUS).
- LED polarity convention: Device:LED_Small pin 1 = K, pin 2 = A (pins/*.md "Name" column). KiCad footprint LED_0402_1005Metric: pad 1 at x = −0.485 mm, pad 2 at x = +0.485 mm; silkscreen dot `fp_circle` at x = −1.04 mm and F.Fab cathode bar lines at x = −0.4/−0.3 mm → **pad 1 = cathode**. PCB embedded footprints have identical pad coordinates. → symbol K(1) = footprint pad 1 = cathode for all seven LEDs: **polarity mapping OK** (physical LED cathode-mark orientation still to be checked against the chosen MPN — UNVERIFIED).

## 2. Pin tables

### 2.1 LEDs

| Ref.Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| CFG_DONE1.1 | K | Net-(CFG_DONE1-K) → R52[2k] → GND | OK | Cathode to GND via 2k: active-high indicator. Footprint pad 1 = cathode (see header). |
| CFG_DONE1.2 | A | CFG_DONE (U1.V3) | WARNING | V3 = CFG_DONE, output, internal pull-down, push-pull 12 mA (DS1001 p.141 Table 3.2). High level = VDD_WA = +2V5 (U1.N5/P3/P5/T1/U3 on +2V5). I = (2.5 − Vf)/2k = 0.25 mA @ Vf 2.0 V; **0 mA for Vf ≥ 2.5 V (InGaN green) → may never light** (finding LB-1). After config, if the config bank is switched to user mode the pin becomes IO_WA_B2 and the LED shows user logic (Table 3.3 note **, p.143). |
| CFG_FAIL1.1 | K | Net-(CFG_FAIL1-K) → R51[2k] → /CFG_FAILED (U1.V2) | CHECK | V2 = CFG_FAILED_N, I/O, internal pull-up, open-drain, 12 mA (Table 3.2 p.141). LED lights when pin pulls low (active-low, correct for "_N"). I = (2.5 − Vf)/2k = 0.15–0.35 mA (red). DS1001 p.144: "CFG_FAILED_N requires a pull-up resistor" — only the LED+2k path to +2V5 exists, which is not a DC pull-up (no conduction below Vf); level is held only by the internal ~50 kΩ RPU (Table 4.5 p.161). Same topology as Olimex EVB (R17 2.2k + LED). LB-6. |
| CFG_FAIL1.2 | A | +2V5 | OK | Anode on rail = VDD_WA; no reverse stress. |
| FPGA_LED1.1 | K | Net-(FPGA_LED1-K) → R46[2k] → FPGA_LED (U1.P15, IO_SB_B6) | WARNING | Active-low (FPGA drives P15 low to light). Bank SB VDDIO = +2V5 (U1.N11/N13/R15). I = (2.5 − VOL − Vf)/2k ≈ 0–0.25 mA for green Vf 2.0–3.0 V → **may never light** (LB-1). When P15 is high or Hi-Z, LED has ≤ 0 V across it — off, no back-current. |
| FPGA_LED1.2 | A | +2V5 | OK | — |
| FPGA_RST2.1 | K | Net-(FPGA_RST2-K) → R45[2k] → ~{RST_FPGA} | CHECK | Lights only while ~{RST_FPGA} is low with +2V5 present: i.e. while FPGA_RST1 is pressed (path +2V5 → LED → R45 2k → R1 1k → button → GND): I = (2.5 − 1.8…2.2)/3k = 0.1–0.23 mA — very dim. During power-up reset (PG_Core low) +2V5 is itself off (U12.EN = PG_Core), so the LED **cannot** indicate power-on reset. When ~{RST_FPGA} is above 2.5 V (see LB-2) LED is reverse-biased by up to ≈ 0.4–2.5 V; LED VR UNVERIFIED (no datasheet; typical 5 V). |
| FPGA_RST2.2 | A | +2V5 | OK | — |
| JTAG_LED1.1 | K | Net-(JTAG_LED1-K) → R60[2k] → GND | OK | Active-high. |
| JTAG_LED1.2 | A | JTAG_LED = U1.R14 (IO_SB_B5) **and** U7.37 (RP2040 GPIO25) | CHECK | Two push-pull outputs on one net, no series resistor (LB-4). Both on +2V5 (VDD_SB, IOVDD). I = (2.5 − 1.9…2.2)/2k = 0.15–0.3 mA (yellow) — dim; RP2040 VOH min 1.78 V at rated IOH (Table 646 p.592), at 0.3 mA VOH ≈ IOVDD. |
| PWR_LED1.1 | K | Net-(PWR_LED1-K) → R65[2k] → GND | OK | Always-on 5 V indicator. I = (4.75…5.25 − 3.0…2.0)/2k = 0.9–1.6 mA. |
| PWR_LED1.2 | A | +5V | OK | — |
| PWR_LED2.1 | K | Net-(PWR_LED2-K) → R83[2k] → Q1.3 (C) | OK | Q1 low-side switch, E = GND (Q1.2), B via R49 1.5k from +2V5 → "+2V5 present" indicator. IB = (2.5 − 0.7)/1.5k ≈ 1.2 mA; IC ≈ (5 − Vf − VCE(sat))/2k ≈ 0.9–1.5 mA → forced β ≈ 1.3 ≪ hFE min 50 @ 1 mA (MMBT2222A.pdf p.4 ON characteristics) → saturated; VCE(sat) ≤ 0.3 V even at 150 mA/15 mA (p.4). Q1 SOT-23 pin numbering: datasheet p.1 pinout figure shows B/E/C but no pin numbers → defer to Q1 review (KiCad convention 1=B, 2=E, 3=C matches netlist usage). |
| PWR_LED2.2 | A | +5V | OK | — |

### 2.2 Push buttons (Würth 434133025816; symbol Switch:SW_Push, 2 pins; footprint 4 pads numbered 1,1,2,2)

Footprint check (stock lib and PCB): pads "1" at (±2.075, −1.075), pads "2" at (−2.075, +1.075) and (+2.05, +1.075). Both pads of each number carry the same net on the PCB for all three switches (script extraction of MillerV2.kicad_pcb). Symbol pins 1/2 ↔ pad numbers 1/2 consistent. Whether the part internally connects pads pairwise as (1,1)/(2,2) and is NO between "1" and "2" is **UNVERIFIED – datasheet needed** (footprint descr points to https://katalog.we-online.com/em/datasheet/434133025816.pdf, not in datasheets/). Note pad 2 right x = 2.05 vs 2.075 elsewhere (0.025 mm asymmetry inherited from the KiCad lib; harmless, layout).

| Ref.Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| FPGA_BUT1.1 | 1 | GND | OK | — |
| FPGA_BUT1.2 | 2 | Net-(C19-Pad1): R11[10k] → +2V5, C19[100n] → GND, R13[33Ω] → FPGA_BUT (U1.P13, IO_SB_B7) | OK / NOTE | Active-low user button. Pull-up 10k to +2V5 = VDD_SB (bank voltage matches). Idle level 2.5 V ≥ VIH max 0.67·VDDIO (Table 4.5 p.161); pressed 0 V. RC debounce τ = 10k·100n = 1 ms on release; press discharges C19 directly through the contact (no series R; 100 nF·2.5 V, negligible). Release edge is slow (1 ms) → enable Schmitt trigger on P13 in the .ccf (Table 4.5: VHYST 0.26–0.33·VDDIO only with Schmitt enabled) — LB-8. Pull-up current when pressed 0.25 mA. |
| FPGA_RST1.1 | 1 | Net-(FPGA_RST1-Pad1) → R1[1k] → ~{RST_FPGA} | WARNING | Active-low reset of U1.T15 RST_N (Schmitt, internal pull-up, active low – DS1001 p.136). Pressed: node ≈ 0 V via 1k (other sources ≥ 10k) → OK as reset. But the same net also drives **RP2040 RUN** (U7.26 via R10 100 Ω), J4.25, and is pulled up to **+5 V** via R76 10k + R84 100k (PG_Core) → LB-2, LB-3. Debounce: C4 100n; press τ = 1k·100n = 0.1 ms; release via 110k/50k-internal ≈ 3 ms. |
| FPGA_RST1.2 | 2 | GND | OK | — |
| RP-BOOT1.1 | 1 | GND | OK | — |
| RP-BOOT1.2 | 2 | Net-(R15-Pad2) → R15[1k] → /DirtyJtag/CSn (U7.56 ~QSPI_SS, U2.1 flash CS#, R14 10k → +2V5) | OK / CHECK | Matches RP2040 hardware design guide p.10: 1 kΩ series so QSPI_SS can over-drive the button, optional 10 kΩ pull-up to flash supply. Pressed: CSn = 2.5·1k/(10k+1k) = 0.23 V (lower with internal pull-up in parallel) < VIL max 0.7 V @ IOVDD 2.5 V (RP2040.pdf p.592 Table 646) → BOOTSEL detected. RP2040 driving CSn high while pressed: 2.5 V/1k = 2.5 mA, OK. BOOTSEL is sampled at boot only; the only reset source for the RP2040 besides power cycling is FPGA_RST1 (shared RUN, LB-3) → CHECK procedure. |

### 2.3 CFG_SET1 (DSHP04TS-S)

Footprint (stock lib and PCB): pads 1–4 at x = −3.81 mm (y = −1.905 … +1.905), pads 5–8 at x = +3.81 mm (y = +1.905 … −1.905), i.e. pad 1 opposite pad 8, 2↔7, 3↔6, 4↔5 — standard DIP numbering. Symbol: SW1 = pins 1/8, SW2 = 2/7, SW3 = 3/6, SW4 = 4/5 → symbol pairs match footprint opposite pads. Footprint carries a fab/silk "on" text; which slide direction is ON on the real part is **UNVERIFIED – datasheet needed** (KingTek datasheet not in datasheets/). Symbol library OLIMEX_Buttons is not in the project sym-lib-table (erc.md line 89) — symbol cannot be re-verified from library.

Each switch: closed → CFG_MDx = +2V5 (= VDD_WA); open → 10k pull-down to GND → 0. Per DS1001 p.140 the pins "must always be connected to either GND or VDD_WA" — satisfied (10k to GND / switch to VDD_WA). Current per closed switch 0.25 mA. CFG_MD[3:0] captured at rising edge of RST_N (p.140).

| Ref.Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| CFG_SET1.1 | SW1_A | +2V5 | OK | VDD_WA rail (U1.N5 etc. on +2V5). |
| CFG_SET1.2 | SW2_A | +2V5 | OK | — |
| CFG_SET1.3 | SW3_A | +2V5 | OK | — |
| CFG_SET1.4 | SW4_A | +2V5 | OK | — |
| CFG_SET1.5 | SW4_B | /FpgaMisc/CFG_MD0 (U1.R5 CFG_MD0/IO_WA_A0, R75 10k → GND) | OK | R5 = CFG_MD0 (DS1001 p.141 Table 3.2). SW4 ON → MD0 = 1. |
| CFG_SET1.6 | SW3_B | /FpgaMisc/CFG_MD1 (U1.T5, R74 10k → GND) | OK | T5 = CFG_MD1 (Table 3.2). SW3 ON → MD1 = 1. |
| CFG_SET1.7 | SW2_B | /FpgaMisc/CFG_MD2 (U1.U4, R73 10k → GND) | OK | U4 = CFG_MD2 (Table 3.2). SW2 ON → MD2 = 1. |
| CFG_SET1.8 | SW1_B | /FpgaMisc/CFG_MD3 (U1.V4, R72 10k → GND) | CHECK | V4 = CFG_MD3 (Table 3.2). SW1 ON → MD3 = 1. Switch numbering is reversed vs bit numbering (SW1 = MD3 … SW4 = MD0) — same as Olimex EVB; silkscreen/docs must state it. Default/all-OFF = 0000 = SPI active (LB-5). |

Resulting modes (DS1001 Table 3.1 p.140; SW1..SW4 = MD3..MD0):

| SW1 SW2 SW3 SW4 | CFG_MD[3:0] | Mode |
|---|---|---|
| off off off off | 0000 | SPI active, CPOL0/CPHA0 — reads external flash U5, which is **DNP** |
| off off x x | 00xx | SPI active (CPOL/CPHA per MD1:0) |
| off ON x x | 01xx | SPI passive (CPOL/CPHA per MD1:0) |
| ON ON off off | 1100 | JTAG (recommended for JTAG configuration, p.148 §3.4.4) |
| any other | 1xxx ≠ 1100 | **not allowed** – "may lead to malfunction" (Table 3.1 footnote) |

## 3. Findings

**LB-1 — WARNING — CFG_DONE1.2 / FPGA_LED1.1 (also CFG_FAIL1, FPGA_RST2, JTAG_LED1 brightness) — nets CFG_DONE, Net-(FPGA_LED1-K)**
- Problem: Green LEDs on a 2.5 V source with 2 kΩ: if the fitted green LED is an InGaN type (Vf ≈ 2.7–3.2 V ASSUMED) they never light; with a GaP/AlInGaP yellow-green (Vf ≈ 2.0–2.2 V ASSUMED) current is only 0.15–0.25 mA. Red/yellow LEDs on +2V5 get 0.1–0.35 mA; PWR_LED1/2 on +5V get 0.9–1.6 mA → 5–10× brightness mismatch on the board.
- Evidence-design: CFG_DONE1.2 = CFG_DONE (U1.V3, VOH = VDD_WA = +2V5), CFG_DONE1.1 → R52 2k → GND; FPGA_LED1.2 = +2V5, .1 → R46 2k → U1.P15; R67/R68 (+2V5 divider) = ToDo.
- Evidence-spec: I = (V_src − Vf)/R: (2.5 − 2.0)/2000 = 0.25 mA; (2.5 − 2.7)/2000 < 0 → off. VDDIO ≤ 2.7 V max (DS1001 p.161 Table 4.5) so the FPGA cannot drive these LEDs from a higher voltage. LED Vf UNVERIFIED (no MPN).
- Fix: Choose LED MPNs with Vf(max) ≤ ~2.1 V at ≤ 1 mA (e.g. yellow-green AlInGaP/GaP for "green", high-efficiency red/yellow) and specify them in the BOM; reduce R45/R46/R51/R52/R60 to ~470–680 Ω for ≈ 0.5–1 mA, or drive green/indicator LEDs from +5V/+3V3 via a transistor like PWR_LED2. Raise PWR_LED R65/R83 (e.g. 4.7k) if matching brightness is wanted.

**LB-2 — WARNING — FPGA_RST1 / FPGA_RST2 / U1.T15 RST_N / U7.26 RUN — net ~{RST_FPGA}**
- Problem: The reset node is pulled toward +5 V (R76 10k → PG_Core, PG_Core pulled to +5V by R84 100k; U14 PG is open-drain via R85 0 Ω). Its only receivers are the GateMate RST_N (VDD_CLK = +2V5) and RP2040 RUN (IOVDD = +2V5). Steady-state the node rises above the 2.5 V rails until clamped by ESD structures → exceeds GateMate input range and RP2040 abs-max. The 10k pull-up to +2V5 (R78) is DNP; the Olimex reference uses R8 10k → +2V5.
- Evidence-design: R76.1 = ~{RST_FPGA}, R76.2 = PG_Core; R84[100k] +5V → PG_Core; R78[10k DNP] ~{RST_FPGA} → +2V5; R10[100] ~{RST_FPGA} → U7.26 RUN; U1.T14 VDD_CLK = +2V5.
- Evidence-spec: GateMate VIN max = VDDIO + 0.4 V = 2.9 V (DS1001 p.161 Table 4.5; RST_N supplied by VDD_CLK per DS1001 p.131 power-pin description); RP2040 VPIN max = IOVDD + 0.5 V = 3.0 V (RP2040.pdf p.590 Table 643). RUN is an FT pin (p.589 Table 635: "very little current flows into the pin whilst it is below 3.63 V and IOVDD is 0 V"), i.e. no guaranteed clamp to IOVDD. Open-circuit source 5 V/110 kΩ → node > 3.0 V unless clamped; injected current ≤ (5 − 2.9)/110k ≈ 19 µA.
- Fix: Fit R78 (10k → +2V5) and make PG_Core only able to pull reset low: replace R76 with a Schottky (anode at ~{RST_FPGA}, cathode at PG_Core) or an open-drain buffer/FET; alternatively pull PG_Core up to a ≤ 2.5 V-compatible rail that is present before the LDOs (note U12.EN = PG_Core, so +2V5 itself cannot be used). Cross-reference: power/reset review.

**LB-3 — WARNING — RP2040 RUN (U7.26) tied to FPGA reset; GPIO20 "JTAG_RST" left unconnected — nets /DirtyJtag/RP_RST, ~{RST_FPGA}, JTAG_RST**
- Problem: FPGA_RST1 resets the RP2040 as well (drops DirtyJTAG USB enumeration), and the RP2040 firmware cannot reset the FPGA (RUN is input-only). In the Olimex reference, RP2040 GPIO20 "JTAG_RST" drives FPGA_RESET_IN via 100 Ω (R20) and RP2040 RUN has its own button RP-RST1, with the RUN↔FPGA_RESET_IN link (R52 100R) **NA**. In MillerV2, GPIO20 net JTAG_RST is single-pin (ERC: "Label connected to only one pin: JTAG_RST", erc.md line 305) and R10 100 Ω (fitted, not DNP) joins RUN to the FPGA reset — looks like the wrong RP2040 pin was wired.
- Evidence-design: R10.1 = /DirtyJtag/RP_RST = U7.26 (RUN); R10.2 = ~{RST_FPGA}; U7.31 (GPIO20) = JTAG_RST, no other pins; no RP2040 reset button exists.
- Evidence-spec: RUN = "Global asynchronous reset pin. Reset when driven low" (RP2040.pdf p.14 §1.4.2; p.165); pin 26 = RUN, Digital In (FT), pull-up (Table 640, p.589); Olimex GateMateA1-EVB Rev C PGM/DBG block (reference).
- Fix: CHECK intent. If not intended: connect R10 between GPIO20 (JTAG_RST) and ~{RST_FPGA}, pull RUN up to IOVDD (internal pull-up exists; add RC/10k as in hw guide) and optionally add an RP2040 reset button (needed to enter BOOTSEL without unplugging).

**LB-4 — CHECK — JTAG_LED1.2 — net JTAG_LED (U1.R14 + U7.37 GPIO25)**
- Problem: Two push-pull drivers (FPGA bank SB pin and RP2040 GPIO25) share the LED net with no series resistor. If the bitstream configures R14 as output while DirtyJTAG firmware drives GPIO25 (Pico default LED pin), opposite levels short +2V5 to GND through two output stages (up to tens of mA).
- Evidence-design: NET JTAG_LED = JTAG_LED1.2, U1.R14 (IO_SB_B5), U7.37 (GPIO25). Same topology as Olimex ("GPIO25\JTAG_LED").
- Evidence-spec: GPIO25 reset state pull-down (RP2040.pdf p.589 GPIO table); RP2040 drive 2–12 mA settable (Table 646 p.592); FPGA GPIO direction set by user design (DS1001 Table 4.5).
- Fix: Confirm R14 is only an input in all FPGA designs (.ccf) or add a ~1k series resistor on the FPGA branch.

**LB-5 — CHECK — CFG_SET1 (all) — nets /FpgaMisc/CFG_MD[3:0]**
- Problem: Default/all-off = 0000 = SPI active mode, but the FPGA config flash U5 is DNP (DESIGN_INTENT) → after every reset the FPGA attempts SPI active config, fails (CFG_FAILED_N low → CFG_FAIL1 on). For RP2040/JTAG configuration DS1001 recommends 0xC = SW1 ON, SW2 ON, SW3 OFF, SW4 OFF; for SPI passive 01xx = SW2 ON. Switch 1 = MD3 (reversed numbering); invalid codes (1xxx ≠ 1100) are selectable.
- Evidence-design: CFG_SET1.1–4 = +2V5; .8/.7/.6/.5 = CFG_MD3/2/1/0; R72–R75 10k → GND.
- Evidence-spec: DS1001 p.140 Table 3.1 and footnote; p.148 §3.4.4 "JTAG configuration works independently of CFG_MD … pins should be set to 0xC".
- Fix: Document default switch position (1100 for DirtyJTAG) and the SW↔MD mapping on silkscreen; consider sw/pull-up defaults that give 1100 without user action.

**LB-6 — CHECK — CFG_FAIL1 / U1.V2 — net /CFG_FAILED**
- Problem: DS1001 states CFG_FAILED_N requires a pull-up resistor; the design has only the LED + 2k to +2V5 (no DC pull-up until the LED conducts) and relies on the internal ~50 kΩ RPU. Matches Olimex EVB, so likely acceptable for a single FPGA, but not per datasheet text. Also net named `/CFG_FAILED` in schematic vs `{slash}CFG_FAILED` on PCB (pcb_parity.md lines 32–33) — update PCB from schematic.
- Evidence-design: NET /CFG_FAILED = U1.V2, R51.1 only.
- Evidence-spec: DS1001 p.144 ("CFG_FAILED_N requires a pull-up resistor"); p.141 Table 3.2 (internal pull-up, open drain); p.161 Table 4.5 RPU 50 kΩ typ.
- Fix: Optional 10k from /CFG_FAILED to +2V5 (or confirm internal pull-up suffices). If the RP2040 should read status, route CFG_DONE/CFG_FAILED_N to it.

**LB-7 — NOTE — FPGA_RST2 cannot show power-on reset; very dim on button press**
- Evidence-design: FPGA_RST2 anode = +2V5, and U12.EN = PG_Core — while PG_Core holds reset low, +2V5 is off. On button press current path is 3 kΩ (R45 + R1): 0.1–0.23 mA (red, ASSUMED Vf).
- Fix: If a reset indicator is wanted, drive it from +5V via a transistor, or remove it.

**LB-8 — NOTE — FPGA_BUT1 slow edge into P13**
- Evidence-design: R11 10k / C19 100n → τ = 1 ms, R13 33 Ω to U1.P13.
- Evidence-spec: Without Schmitt trigger VHYST = 0 (DS1001 p.161 Table 4.5) → slow edge can chatter.
- Fix: Enable Schmitt trigger for FPGA_BUT in the .ccf (or debounce in logic).

**LB-9 — NOTE — CFG_MD balls are dual-use IO_WA**
- Evidence: R5/T5/U4/V4 = CFG_MDx/IO_WA_xx (pins/U1.md); if a user design drives them as outputs, a closed switch shorts the output to +2V5. Same for V3/V2 (CFG_DONE/CFG_FAILED_N may become user I/O, p.143 note **). Keep the config bank out of user mode or leave these pins as inputs.

**LB-10 — CHECK — Part data missing**
- No MPN/datasheet for any LED, for Würth 434133025816, or for DSHP04TS-S (pins/*.md "MPN:" empty, not in datasheets/). Button pad pairing/NO contact and DIP ON-direction are UNVERIFIED; LED Vf/VR and cathode-mark orientation UNVERIFIED. Fix: add MPNs and datasheets; re-check.

## 4. Open questions for the designer
1. Which exact LED part numbers (especially "GREEN": InGaN or yellow-green)? What brightness is required? (LB-1)
2. Is it intended that the FPGA reset button also resets the RP2040 (RUN via R10), and that RP2040 GPIO20 "JTAG_RST" is unconnected? Should the RP2040 be able to reset the FPGA? (LB-3)
3. Why is R78 (10k → +2V5) DNP and the reset pulled via R76 to PG_Core (5 V)? (LB-2)
4. Intended default CFG_SET1 position (1100 JTAG / 01xx SPI passive)? Will it be printed on silkscreen? (LB-5)
5. Is FPGA pin R14 ever an output in your designs, given GPIO25 shares the net? (LB-4)
6. Final +2V5 value (R67/R68 "ToDo") — all LED currents on +2V5 assume 2.5 V.
7. Should RP-BOOT1 entry work without power cycling (needs an RP2040 reset, today only via FPGA_RST1)?
