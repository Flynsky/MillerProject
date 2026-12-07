# U1_config — U1 CCGM1A1, banks WA / SA / SB (configuration, JTAG, SPI config, clocks, reset)

## 1. Header

- Part: U1 = Cologne Chip GateMate CCGM1A1, FBGA-324 (symbol `OLIMEX_IC:CCGM1A1(FBGA-324)`, footprint `New_Libary:BGA-324_15x15mm_Layout18x18_P0.8mm_improvedUrsprung`). No MPN field. Assumed variant: CCGM1A1 (single die). The scope covers A1 only. A2/A4 die compatibility is not checked here.
- Scope: every ball of GPIO banks WA, SA and SB plus their VDD_xx supply balls, plus RST_N (T15) and VDD_CLK (T14) because they set config/reset behaviour. Other banks and the core/PLL/SerDes supplies belong to other reviews.
- Primary sources read:
  - `datasheets/GateMate_DS1001.pdf` (DS1001, "Datasheet November 2026", 201 pp). Page numbers are the printed page numbers, which match the PDF page numbers:
    - p.131 §2.10 Power Supply (VDD_CLK supplies RST_N).
    - p.136–139 §3.2.1–3.2.3: POR, Fig 3.2/3.4/3.5, POR_EN.
    - p.140 §3.3.1 Table 3.1 Configuration mode setup.
    - p.141 §3.3.2 Table 3.2 Configuration signal bank.
    - p.142–144 §3.3.3: Fig 3.6/3.7/3.8, Table 3.3 CFG_DONE/CFG_FAILED_N, Fig 3.9.
    - p.148 §3.4.4 JTAG configuration.
    - p.149–150 §3.4.5 JTAG-SPI access.
    - p.102–103, 113 clock inputs CLK0..3.
    - p.157 Table 4.1 Absolute maximum ratings.
    - p.161 Table 4.5 GPIO single-ended characteristics.
    - p.163 Table 4.8 Reset characteristics.
  - Pin list `references/gatemate_pin_list/gatemate-ccgm1a1-pinlist.csv` (Papilio, last change 2024-04-16): ball, name, bank, reset state.
  - `datasheets/RP2040.pdf` (RP2040 datasheet). PDF p.14 §1.4.3 GPIO function table. PDF p.589–593 §5.5: Table 636 GPIO pins, Table 640 RUN, Table 643 abs max, Table 646 IO characteristics, and the FT pin-type note on p.589.
  - `datasheets/ECS-TXO-3225MV.pdf` p.1 electrical table and p.2 pin connections / frequency code.
  - `datasheets/MIC5219.pdf` (DS20006021A) p.7 Electrical Characteristics, ENABLE input.
  - Reference: Olimex GateMateA1-EVB Rev C schematic (not a datasheet; used only for comparison).
  - Project text: `software/LAB_GUIDE.md` and `software/jtag_programmer/README.txt` (for intent only).
- Connectivity source: `scripts/q.py`, which reads `netlist.xml`. The only exception is the label-text check for /CFG_FAILED, where I grepped `.kicad_sch` for the global-label text. That grep is stated in §3.
- Footprint/pad parity: `pins/U1.md` shows "PCB pad = y" for every in-scope ball, and the PCB net equals the schematic net in every case. The only differences are the `{slash}` escapes, see U1_config-7. The BGA land pattern itself is out of scope (layout).
- Symbol pin names were compared ball by ball against the pin-list CSV for all 54 WA/SA/SB I/O balls and 15 bank-supply balls. Every name and bank matches.

## 2. Full pin table

Abbreviations:
- "PL" = pin-list CSV.
- "T3.2" = DS1001 p.141 Table 3.2.
- "T4.5" = DS1001 p.161 Table 4.5.
- Bank VDD for WA, SA and SB is +2V5 (see the supply rows). +2V5 is in the 1.1–2.7 V operating range of T4.5 and below the 2.75 V absolute maximum of DS1001 p.157 Table 4.1, provided the U12 divider R67/R68 (currently "ToDo") actually sets 2.5 V. That condition is cross-referenced to the rails review.
- RP2040 IOVDD = +2V5 (U7 pins 1/10/22/33/42/49), so every U1↔U7 link is on the same rail.
- RP2040 VOH ≥ 1.78 V @2.5 V (RP2040.pdf Table 646) is above the GateMate VIH maximum of 0.67·2.5 = 1.675 V (Schmitt) or 1.275 V (non-Schmitt) in T4.5.
- RP2040 VIH(min) is 1.7 V. DS1001 gives no GPIO VOH figure, so the GateMate→RP2040 direction is "UNVERIFIED – datasheet needed (VOH)". That applies to every FPGA-output row marked (†).

### Bank WA (configuration bank)

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| R5 | CFG_MD0/IO_WA_A0 | /FpgaMisc/CFG_MD0 | CHECK | R75 10k to GND, CFG_SET1.5 (DIP, other side +2V5). Defined 0 or 1 at all times, as DS1001 p.140 requires ("must always be connected to either GND or VDD_WA"). For the default mode see U1_config-3. |
| T5 | CFG_MD1/IO_WA_B0 | /FpgaMisc/CFG_MD1 | CHECK | R74 10k to GND, CFG_SET1.6 to +2V5. Same as above. |
| U4 | CFG_MD2/IO_WA_A1 | /FpgaMisc/CFG_MD2 | CHECK | R73 10k to GND, CFG_SET1.7 to +2V5. Same as above. |
| V4 | CFG_MD3/IO_WA_B1 | /FpgaMisc/CFG_MD3 | CHECK | R72 10k to GND, CFG_SET1.8 to +2V5. Same as above. |
| U1 | POR_EN/IO_WA_A3 | unconnected | WARNING | Left open, so the internal pull-down disables the POR (DS1001 p.136, PL "pull-down"). Reset then depends only on RST_N (U1_config-2). The Olimex reference had jumper POR_EN1, closed (POR enabled). |
| V2 | IO_WA_A2/~CFG_FAILED | /CFG_FAILED (PCB `{slash}CFG_FAILED`) | NOTE | Open-drain with internal pull-up (T3.2). The pin sinks through R51 2k into the cathode of CFG_FAIL1 (red LED), whose anode is on +2V5. Polarity is correct: the LED lights on failure. Net-name escape only, see U1_config-6/-7. |
| V3 | IO_WA_B2/CFG_DONE | CFG_DONE | NOTE | Push-pull output with pull-down, low in reset (T3.2). It drives the anode of CFG_DONE1 (green), whose cathode goes through R52 2k to GND. Polarity is correct. LED current is about 0.25 mA if Vf ≈ 2.0 V (LED datasheet missing, Vf UNVERIFIED). Nothing reads the status (U1_config-6). |
| N3 | IO_WA_A8/~SPI_CS | /FpgaMisc/FPGA_SPI_CSN | CHECK | Goes only to U5.1. U5 is DNP. Internal pull-up (T3.2). No other SPI master exists (U1_config-4). |
| N4 | IO_WA_B8/SPI_CLK | /FpgaMisc/FPGA_SPI_CLK | CHECK | Goes to U5.6 (DNP) and R24 10k pull-up to +2V5 (DNP). Same as above. |
| P2 | IO_WA_B7/SPI_D0 | /FpgaMisc/FPGA_SPI_D0 | CHECK | Goes to U5.5 (DNP) only. |
| P1 | IO_WA_A7/SPI_D1 | /FpgaMisc/FPGA_SPI_D1 | CHECK | Goes to U5.2 (DNP) only. It is an input with no pull (T3.2 category 4), so it floats while U5 is DNP and an SPI mode is selected. Harmless. |
| R2 | IO_WA_B6/SPI_D2 | /FpgaMisc/FPGA_SPI_D2 | NOTE | Goes to U5.3 (WP/IO2) and R28 10k pull-up (DNP). If U5 is ever fitted, R28 is needed (DS1001 p.142 Fig 3.6/3.7) (U1_config-5). |
| R1 | IO_WA_A6/SPI_D3 | /FpgaMisc/FPGA_SPI_D3 | NOTE | Goes to U5.7 (HOLD/RESET/IO3) and R27 10k pull-up (DNP). Same as above. |
| R4 | IO_WA_B5/SPI_FWD | FPGA_SPI_FWD | NOTE | Goes to J4.23 only. Driven low with 12 mA from reset (T3.2 category 2). An external driver on J4.23 would contend (U1_config-10). |
| R3 | JTAG_TCK/IO_WA_A5 | JTAG_TCK | OK | Connects to U7.29 (GPIO18), with R23 10k pull-down. Same rail. Matches Olimex GPIO18\JTAG_TCK. |
| T3 | JTAG_TMS/IO_WA_B4 | JTAG_TMS | OK | Connects to U7.30 (GPIO19), with R21 10k pull-up to +2V5. Same rail. |
| T2 | JTAG_TDI/IO_WA_A4 | JTAG_TDI | OK | Connects to U7.27 (GPIO16), with R22 10k pull-up to +2V5. Same rail. |
| U2 | JTAG_TDO/IO_WA_B3 | JTAG_TDO | OK (†) | Connects to U7.28 (GPIO17, input). Driven low from reset (T3.2). No pull needed. |
| N5, P3, P5, T1, U3 | VDD_WA | +2V5 | CHECK | All 5 balls are on +2V5. Range is OK per T4.5. The +2V5 value depends on R67/R68 "ToDo" (rails). Decoupling is in the power review's scope. |

### Bank SA

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| U5 | IO_SA_A0 | IBEX_~{TMS} | CHECK | Connects to U7.2 (GPIO0), J3.10, and R30 10k pull-up to +2V5. The bus is shared by the RP2040 and the J3 header (U1_config-8). |
| V5 | IO_SA_B0 | IBEX_~{TCK} | CHECK | Connects to U7.3 (GPIO1) and J3.9. No pull resistor. Same as above. |
| R6 | IO_SA_A1 | IBEX_~{TDO} | CHECK (†) | Connects to U7.4 (GPIO2) and J3.8. Same as above. |
| T6 | IO_SA_B1 | IBEX_~{TDI} | CHECK | Connects to U7.5 (GPIO3) and J3.7. Same as above. |
| R7 | IO_SA_A2 | IBEX_~{RESET} | CHECK | Connects to U7.6 (GPIO4), J3.6, and R25 10k pull-up. Same as above. |
| T7 | IO_SA_B2 | GPIO5 | OK | U7.7 GPIO5. Same rail. |
| U7 | IO_SA_A3 | GPIO6 | OK | U7.8. |
| V7 | IO_SA_B3 | GPIO7 | OK | U7.9. |
| R8 | IO_SA_A4 | GPIO8 | OK | U7.11. |
| T8 | IO_SA_B4 | GPIO9 | OK | U7.12. |
| U8 | IO_SA_A5 | GPIO10 | OK | U7.13. |
| V8 | IO_SA_B5 | GPIO11 | OK | U7.14. |
| R9 | IO_SA_A6 | DBG-UART_TX | CHECK | Connects to U7.15 = GPIO12, which is UART0 **TX** (RP2040.pdf p.14). LAB_GUIDE says R9 is the FPGA TX, so this is TX↔TX unless the firmware uses PIO (U1_config-9). Identical to Olimex. |
| T9 | IO_SA_B6 | DBG-UART_RX | CHECK | Connects to U7.16 = GPIO13, which is UART0 RX. Same as above. |
| R10 | IO_SA_A7 | GPIO14 | OK | U7.17. |
| T10 | IO_SA_B7 | GPIO15 | OK | U7.18. |
| U10 | IO_SA_A8 | GPIO28 | OK | U7.40 (GPIO28/ADC2, a standard non-FT pin on the same rail). |
| V10 | IO_SA_B8 | GPIO29 | OK | U7.41 (GPIO29/ADC3). |
| P6, P8, P10, U6, U9 | VDD_SA | +2V5 | CHECK | All 5 balls are on +2V5. The value depends on R67/R68 "ToDo". |

### Bank SB (clock inputs)

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| N14 | CLK0/IO_SB_A8 | CLK0 | NOTE | Source is CR1 (ECS-TXO-3225MV-100, i.e. 10.000 MHz per ECS p.2), CR1.3 through R5 100R. The same net also goes to J4.27 through R50 100R (U1_config-10). Levels pass: CR1 VDD = +2V5 (pin 4), VOH ≥ 0.9·VDD = 2.25 V > 1.675 V and VOL ≤ 0.25 V < 0.775 V (ECS p.1, T4.5). CR1 pin 1 (OE) is tied to +2V5, which is "High = active" (ECS p.2). |
| P12 | CLK1/IO_SB_A7 | CLK1 | OK | U7.35 = GPIO23, matching Olimex GPIO23\CLK1. Same rail. |
| P14 | CLK2/IO_SB_A6 | CLK2 | OK | U7.36 = GPIO24. Same rail. |
| R13 | CLK3/IO_SB_A5 | CLK3 | NOTE | Fed from J4.28 through R59 100R. An external clock must stay ≤ VDDIO+0.4 = 2.9 V (T4.5 VIN). |
| N15 | IO_SB_B8 | GPIN1 | OK | U7.34 = GPIO22. |
| P11 | IO_SB_A4 | GPIO27 | OK | U7.39. |
| R11 | IO_SB_B4 | GPIO26 | OK | U7.38. |
| R14 | IO_SB_B5 | JTAG_LED | NOTE | U7.37 (GPIO25) drives JTAG_LED1 anode, cathode through R60 2k to GND. The FPGA ball is on the same net, so the FPGA design must leave R14 as an input or unused (U1_config-11). |
| P13 | IO_SB_B7 | FPGA_BUT | OK | R13 33R to a node with R11 10k pull-up to +2V5, C19 100n to GND and FPGA_BUT1 to GND. Active-low, debounced. |
| P15 | IO_SB_B6 | FPGA_LED | OK | R46 2k to FPGA_LED1 cathode, anode on +2V5. Active-low LED. |
| M17 | IO_SB_A3 | unconnected | OK | Unused GPIO, high-z in reset (PL "disabled/high-z", category 1). Leaving it NC is allowed. |
| M18 | IO_SB_B3 | unconnected | OK | Same as above. |
| P17 | IO_SB_A2 | unconnected | OK | Same as above. |
| P18 | IO_SB_B2 | unconnected | OK | Same as above. |
| R17 | IO_SB_A1 | unconnected | OK | Same as above. |
| R18 | IO_SB_B1 | unconnected | OK | Same as above. |
| U17 | IO_SB_A0 | unconnected | OK | Same as above. |
| U18 | IO_SB_B0 | unconnected | OK | Same as above. |
| N11, N13, R15 | VDD_SB | +2V5 | CHECK | Direct to +2V5. The value depends on R67/R68 "ToDo". |
| N18 | VDD_SB | Net-(R16-Pad1) | OK | Through R16 0R to +2V5. R17 200R to GND is DNP, so the ball is on +2V5 (die-variant option). The ERC "power pin not driven" message is cosmetic because of the series resistor. |
| T18 | VDD_SB | Net-(R18-Pad1) | OK | Through R18 0R to +2V5. R19 200R is DNP. Same as above. |

### Related config/reset pins

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| T15 | RST_N | ~{RST_FPGA} | WARNING | Several things share this net: C4 100n to GND; R1 1k to the FPGA_RST1 button; R10 100R to U7.26 (RP2040 **RUN**); R45 2k to the FPGA_RST2 LED, anode on +2V5; R76 10k to **PG_Core**; R78 10k to +2V5 (DNP); and J4.25. The problems are described in U1_config-1/-2/-12. |
| T14 | VDD_CLK | +2V5 | OK | 2.5 V ±10 % is allowed (DS1001 p.163 Table 4.8). VDD_CLK supplies RST_N (p.131). |

## 3. Findings

### U1_config-1 — WARNING — U1.T15 / R76: FPGA reset net is resistively tied to the LDO enable net PG_Core

- Problem: ~{RST_FPGA} and PG_Core (the EN of the +2V5 LDO U12 and the +1V8 LDO U9) are joined only by R76 10k. Anything that pulls the reset low also pulls the LDO enables toward ground. This includes the FPGA_RST1 button and an external J4.25 driver. The LDO response is then undefined: they may shut down, glitch or stay on. This would turn off the FPGA I/O banks, VDD_CLK, RP2040 IOVDD, CR1 and more.
- Evidence (design):
  - The ~{RST_FPGA} node: U1.T15, C4 100n, R1 1k to FPGA_RST1 (to GND), R10 100R to U7.26, R45 2k to FPGA_RST2 (anode on +2V5), R76 10k, R78 10k (DNP), J4.25.
  - PG_Core: R76.2, R84 100k to +5V, R85 0R to U14.PG, C73 (DNP), U12.EN, U9.EN.
- Evidence (spec): MIC5219.pdf p.7 ENABLE input:
  - VENL ≤ 0.4 V means off.
  - VENH ≥ 2.0 V means on.
  - IENH is 2–20 µA (25 µA max) per device.
- Calculation, button pressed: R1 1k sinks the node. Current flows into the node from:
  - LED path (2.5 − Vf(≈1.7) − Vn)/2k
  - FPGA plus RUN internal pull-ups, about 0.1 mA
  - PG_Core through R76
  
  With PG_Core = (5·10k + Vn·100k)/110k, the node settles at Vn ≈ 0.36 V and PG_Core ≈ 0.78 V. That is between 0.4 V and 2.0 V, where the LDO state is not guaranteed.
- Calculation, steady state, not pressed: PG_Core = 5 V − 100k·(2·IENH + I_R76). With the node near 2.5 V, PG_Core works out to about 2.3–2.7 V. That is only just above VENH(min) 2.0 V. R84 100k is weak for two EN loads; cross-reference to the power review.
- Start-up dependency: PG_Core can only reach 2.0 V if the reset node can rise above about 1.7 V while +2V5 is still 0 V.
  - The RP2040 RUN pin is FT and draws "very little current" when IOVDD = 0 (RP2040.pdf p.589).
  - Whether U1.T15 has a clamp to VDD_CLK is not stated in DS1001. It is only implied by VIN ≤ VDDIO+0.4 in T4.5.
  - If that clamp holds the node at about 0.5 V, PG_Core sits near 0.9 V, which is again in the undefined EN region. Start-up is therefore UNVERIFIED.
- Fix:
  - Decouple the two nets. Replace R76 with a Schottky diode, anode on ~{RST_FPGA} and cathode on PG_Core. A low PG then still forces reset, but a pressed reset can no longer pull PG_Core down.
  - Populate R78 (10k to +2V5) as the RST_N pull-up.
  - Consider lowering R84 (for example to 10–22k) so the two MIC5219 EN inputs are guaranteed ≥ 2 V.

### U1_config-2 — WARNING — U1.U1 POR_EN left open, so the power-on reset is disabled and no clean RST_N edge is guaranteed after the supplies are stable

- Evidence (design): U1.U1 net is `unconnected-(U1B-POR_EN/IO_WA_A3-PadU1)`. RST_N rises through R84 + R76 into C4, about 11 ms time constant. That time constant is set by the same PG_Core that enables +2V5 (VDD_CLK, VDD_WA).
- Evidence (spec): DS1001 p.136: "POR_EN has an internal pull-down … 0: Reset state depends only on the RST_N signal". DS1001 p.138 §3.2.3, without POR: "Pin RST_N must be connected to a logic or RC circuit to ensure a rising edge after stable power supply".
- Calculation: the LDOs enable when PG_Core ≥ 2.0 V. At that moment the C4 node is already at about (2.0 − 0.45)/0.909 ≈ 1.7 V. That is about the RST_N Schmitt VIH (0.61–0.67·VDD_CLK, T4.5). So RST_N is already high, or crosses high, while VDD_CLK is still ramping from 0. There is no rising edge after VDD_CLK is stable.
- Fix: tie POR_EN to VDD_WA (+2V5), directly or through 0R or a jumper, as DS1001 p.137 Fig 3.4 shows ("POR_EN has to be connected to VDD_WA"). Olimex Rev C has jumper POR_EN1, closed. The POR then holds reset until VDD and VDD_CLK are stable (p.136 "No restrictions concerning order of voltage switch-on"), and RST_N stays as an extra manual reset. Note that DESIGN_INTENT's "leftover unused FPGA pins NC" does not cover this ball, because it is a configuration function pin.

### U1_config-3 — CHECK — CFG_MD[3:0] default and DIP settings

- Evidence (design): each CFG_MDx has a 10k pull-down (R72–R75 to GND) and a DIP switch to +2V5 (CFG_SET1 pins 1–4 are all +2V5; pins 5/6/7/8 are MD0/MD1/MD2/MD3). Switch ON means 1. The 10k pull-down against a switch closure to +2V5 gives a clean 0 V / 2.5 V level.
- Evidence (spec): DS1001 p.140 Table 3.1. The mode is sampled on the rising edge of the reset signal.

| DIP ON (MD3..MD0) | Mode |
|---|---|
| 0000 (all OFF, the board default) | SPI Active, CPOL0/CPHA0. Reads flash U5, which is **DNP**. Configuration fails, the CFG_FAILED LED lights, and the FPGA keeps retrying. |
| 0001–0011 | SPI Active, other CPOL/CPHA. Also no flash fitted. |
| 0100–0111 | SPI Passive. No on-board SPI master (U1_config-4). |
| 1100 (MD3 = MD2 = ON) | JTAG. This is the mode the RP2040/DirtyJTAG workflow needs. |
| 1000–1011, 1101–1111 | Not allowed: "may not be selected and lead to a malfunction" (Table 3.1 footnote). That is 7 of the 16 switch positions. |

- DS1001 p.148 §3.4.4: JTAG configuration "works independently of the configuration mode pins … however, in order to avoid conflicts, the pins should be set to 0xC". So JTAG loading will probably work at the all-OFF default too. But the default also makes the FPGA try SPI active mode against an empty footprint, and it lights the red LED until JTAG loads a bitstream.
- Questions: which DIP position is the intended shipping default? Is the switch-number to MDx mapping printed on the silkscreen? For a DSHP04TS the pin-n ↔ pin-(9−n) pairing (switch 1 = MD3?) is UNVERIFIED because there is no DIP datasheet in datasheets/.

### U1_config-4 — CHECK — FPGA SPI config bus has no master or slave fitted; SPI passive mode is unusable

- Evidence (design):
  - FPGA_SPI_CSN, CLK, D0, D1, D2 and D3 connect only to U1 and to U5 (value "NA", **DNP**; the "Value 2M" field says ZD25WQ16CSIGT).
  - The pull-ups R24, R27 and R28 are all DNP.
  - No RP2040 GPIO is on these nets. U2 is the RP2040's own QSPI boot flash and is not connected to them.
- Evidence (spec): DS1001 p.140 §3.3.1. Passive mode needs an external processor acting as the SPI master.
- Consequence: as built, the board can only be configured over JTAG from U7, through the RP2040 GPIO16–19 pins. Writing a flash through JTAG-SPI bypass (DS1001 p.148–150) needs U5 fitted. FPGA JTAG is not routed to J3 or J4, so there is no external FPGA-JTAG access if the RP2040 is unusable.
- Question: is a JTAG-only design intended, matching DESIGN_INTENT (ASSUMED)?

### U1_config-5 — NOTE — If U5 is ever fitted, the SPI pull-up population is incomplete

- Evidence: R27 (D3/IO3) and R28 (D2/IO2) are 10k to +2V5 but DNP. CS has no external pull-up; R24 is on CLK instead.
- Spec: DS1001 p.142 Fig 3.6/3.7 shows 10k pull-ups to VDD_WA on CS, IO3 (Reset/HOLD) and IO2 (WP) for single/dual mode. SPI_CS_N has an internal pull-up (T3.2).
- Fix: in the "flash fitted" assembly variant, populate R27 and R28. Optionally add a CS pull-up so the flash stays deselected while U1 is unpowered.

### U1_config-6 — NOTE — CFG_DONE / CFG_FAILED_N: indication only, and the pull-up relies on the internal one

- Evidence: V2 goes through R51 2k to the CFG_FAIL1 cathode (anode +2V5). V3 drives the CFG_DONE1 anode, with the cathode through R52 2k to GND. Neither signal goes to the RP2040 or a header.
- Spec: DS1001 p.144 says "CFG_FAILED_N requires a pull-up resistor". T3.2 lists an internal pull-up. The LED + 2k path only pulls V2 up to 2.5 V − Vf, so it is not a real pull-up. That is acceptable for a single FPGA.
- Also, Table 3.3 footnote: CFG_DONE may not be readable once the WA bank is switched to user I/O.
- Suggestion: optionally route CFG_DONE to a spare RP2040 GPIO so the programmer firmware can see configuration status. LED current is about 0.25–0.4 mA; LED Vf is UNVERIFIED (no LED datasheet).

### U1_config-7 — NOTE — /CFG_FAILED vs {slash}CFG_FAILED is not a schematic/PCB desync

- Evidence: I grepped the `.kicad_sch` files for label text, which the brief allows.
  - The global label text is `"{slash}CFG_FAILED"` (MillerV2.kicad_sch line 12973, FpgaMisc.kicad_sch line 16798). KiCad stores a literal "/" in label text as `{slash}`.
  - netlist.xml (net code 5) un-escapes the name to `/CFG_FAILED` and lists exactly U1.V2 and R51.1.
  - The PCB keeps the escaped name `{slash}CFG_FAILED` on the same two pads (U1 V2, R51 pad 1).
  - The same escaping appears on the U1.U1 pad (`POR_EN{slash}IO_WA_A3`).
- Conclusion: connectivity is identical on both sides. The difference is only how the name is rendered, so pcb_parity.md's flag is a false positive.
- Suggestion: rename the label to `~{CFG_FAILED}` or `CFG_FAILED_N`. A leading "/" looks like a hierarchical sheet path in the netlist and BOM tools.

### U1_config-8 — CHECK — The IBEX (soft-core) JTAG bus is shared by the RP2040 and J3, and its naming and pinout are questionable

- Evidence:
  - IBEX_~{TMS}/~{TCK}/~{TDO}/~{TDI}/~{RESET} connect to U1 U5/V5/R6/T6/R7, to U7 GPIO0–GPIO4, and to J3 pins 10/9/8/7/6.
  - J3.1 is +2V5, J3.2 and J3.3 are GND, J3.4 and J3.5 are NC.
  - Pull-ups exist only on TMS (R30) and RESET (R25).
- Issues:
  1. If an external probe on J3 drives the bus while the RP2040 firmware also drives GPIO0–4, the outputs contend. The firmware must keep GPIO0–4 high-z, or series resistors are needed.
  2. The overbar (~{}) in the TCK/TMS/TDI/TDO net names suggests active-low signals, which JTAG signals are not. This is a naming issue only.
  3. J3 does not follow the ARM 10-pin Cortex debug layout that DESIGN_INTENT assumes. That layout has TMS on 2, TCK on 4, TDO on 6, TDI on 8 and nRESET on 10, but no ARM connector spec is in datasheets/, so this is UNVERIFIED. Cross-reference to the J3 review.
- Question: which external probe and pinout are intended for J3? Does the RP2040 firmware touch GPIO0–4?

### U1_config-9 — CHECK — UART direction between the FPGA (R9/T9) and the RP2040 (GPIO12/13)

- Evidence: R9 (net DBG-UART_TX) goes to U7.15 = GPIO12. T9 (DBG-UART_RX) goes to U7.16 = GPIO13.
- Spec: RP2040.pdf p.14 GPIO function table. GPIO12's UART function is UART0 **TX** and GPIO13's is UART0 RX. A hardware UART cannot swap them.
- Intent: LAB_GUIDE.md §3 says "T9 (FPGA RX), R9 (FPGA TX)". If the firmware uses the hardware UART0 on GPIO12/13, the two TX pins are connected together.
- Mitigation: the wiring is identical to Olimex Rev C (`GPIO12\DBG-UART_TX` = R9) and reportedly works on V1, so the firmware probably uses PIO or a matching configuration.
- Question: confirm the UART pin assignment in the pico-dirtyJtag binary that is used.

### U1_config-10 — NOTE — Clock and config pins exposed on J4 without protection

- CLK0: CR1 (through R5 100R) and J4.27 (through R50 100R) both feed N14. CR1's OE is hard-wired high, so any external clock on J4.27 fights CR1 through 200 Ω. The open J4 trace is also an unterminated stub on the 10 MHz clock.
- SPI_FWD (R4) on J4.23 is driven low from reset (T3.2). ~{RST_FPGA} on J4.25 has the PG_Core interaction described in U1_config-1.
- All J4 signals must stay ≤ 2.9 V (T4.5).
- Suggestion: make R50 DNP by default, and document the J4 voltage limit.
- Also, CR1's symbol is named "Oscillator-100MHZ_TXC-7W", but the -100 suffix means 10.000 MHz (ECS p.2). Confirm 10 MHz is the intended frequency.

### U1_config-11 — NOTE — JTAG_LED, CLK1, CLK2 and GPIN1 can be driven by both U1 and U7

- Evidence: R14, P12, P14 and N15 are each on the same net as RP2040 GPIO25/23/24/22.
- This is the same arrangement as Olimex. The FPGA constraint file must keep these balls as inputs (in particular R14, which the DirtyJTAG firmware drives as its activity LED).

### U1_config-12 — CHECK — The RP2040 RUN pin is hard-wired to the FPGA reset, and the RP2040 cannot reset the FPGA

- Evidence:
  - U7.26 (RUN, "Digital In (FT)", input only; RP2040.pdf Table 640) connects to ~{RST_FPGA} through R10 100R.
  - U7.31 (GPIO20, net JTAG_RST) and U7.32 (GPIO21, JTAG_TRST) are single-pin labels with no other connection (erc.md "Label connected to only one pin").
  - Olimex Rev C instead wires `GPIO20\JTAG_RST` to FPGA_RESET_IN and has a separate RP-RST1 button, which `software/jtag_programmer/README.txt` refers to.
- Consequences:
  - FPGA_RST1, PG_Core low or J4.25 low each also reset the RP2040. USB re-enumerates and the CDC UART drops.
  - The RP2040 can never reset or reconfigure the FPGA through RST_N, for example to re-sample CFG_MD or to restart SPI configuration.
  - The README's UF2 recovery steps ("press RP-RST1") map onto FPGA_RST1 here.
- Question: is the shared reset intentional? If not:
  - Connect GPIO20 to ~{RST_FPGA} through a series resistor or diode (open-drain use).
  - Give the RP2040 RUN pin its own pull-up and button.

## 4. Open questions for designer

1. What is the intended CFG_SET1 default: 0xC (JTAG) or 0x0? Is the switch↔MDx mapping silkscreened? (U1_config-3)
2. Is configuration intended to be JTAG-only, with U5 permanently DNP and no SPI master on the FPGA_SPI bus? If U5 will be fitted, populate R27/R28. (-4, -5)
3. Can POR_EN be tied to VDD_WA? (-2)
4. Is it intended that the reset button / PG / J4.25 also drive the MIC5219 EN pins and the RP2040 RUN? (-1, -12)
5. Does the RP2040 firmware use the hardware UART0 on GPIO12/13 (TX↔TX) or PIO? (-9)
6. What is the J3 pinout target and probe, and does the RP2040 firmware drive GPIO0–4? (-8)
7. Cross-reference to the rails review: the U12 R67/R68 values ("ToDo") set the voltage of all three banks plus VDD_CLK. The result must stay within 1.1–2.7 V (DS1001 p.161 T4.5), and 2.5 V ±10 % for VDD_CLK (p.163 T4.8).
