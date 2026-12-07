# Connectors review: J1, J2, J3, J4, J5

## 1. Header

| Ref | Value / symbol | Footprint | Exact variant assumed | Datasheet |
|---|---|---|---|---|
| J2, J5 | USB421603A / `Connector:USB_C_Receptacle_USB2.0_14P` | `LovelyLittleLibary:USB421603A` (library outside the repo, so the footprint was checked from the copy embedded in the .kicad_pcb) | GCT **USB4216-03-A**: USB-C receptacle for USB 2.0, SMT, top mount, horizontal, **16 pin** (12 signal + 4 shell), 3 µ" Au, T&R | `datasheets/USB4216-03-A_GCT.pdf`, drawing rev **A2** (28/07/25), sheet 1/2: pin/signal table, "Recommended PCB Layout", Electrical specs, ordering grid. Sheet 2 (packaging) skimmed. |
| J3 | JTAG FTSH / `Connector_Generic:Conn_02x05_Counter_Clockwise` | `LovelyLittleLibary:FTSH10501LDVK` (embedded copy; 3D model `FTSH-105-01-L-DV-K.stp`) | Samtec **FTSH-105-01-L-DV-K**: 1.27 mm, 5 pins/row, lead style -01, 10 µ" Au, -DV double-row vertical SMT, -K keying shroud | `datasheets/FTSH-105-01-L-DV-K.pdf` (Samtec catalog page F-226, 1 page): ordering options, -DV tail drawing. **The page has no pin numbering and no recommended land pattern.** |
| J1 | `Conn_02x04_Counter_Clockwise` | `Connector_PinHeader_2.54mm:PinHeader_2x04_P2.54mm_Horizontal` | Generic 2x4 2.54 mm right-angle header, no MPN | No datasheet (generic). The ISO 7816 contact assignment is not in `datasheets/`, so it is UNVERIFIED. |
| J4 | `Conn_02x15_Odd_Even` | `Connector_PinSocket_2.54mm:PinSocket_2x15_P2.54mm_Vertical_SMD` | Generic 2x15 2.54 mm SMD female socket, no MPN | No datasheet (generic). |

Supporting sources:
- `TUSB1106.pdf` p.3 (Fig., note A) and p.4 (pin table: SPEED, D+, D−, Vpu(3.3)).
- `TXB0108.pdf` p.15 §7.1 and p.17 §7.3.5.
- `RP2040.pdf` p.13 (QFN-56 pinout figure), p.13 USB_DM/DP row ("27 Ω series termination").
- `RP2040_hw_design.pdf` p.12.
- `GateMate_DS1001.pdf` p.168–169 (Fig. 5.4, SerDes notes).
- GateMate pin list `gatemate-ccgm1a1-pinlist.csv`.

Netlist is from `scripts/q.py`. PCB pads were extracted directly from `MillerV2.kicad_pcb` (footprint-local coordinates).

Not in the repo, so marked UNVERIFIED where relied upon:
- USB 2.0 spec
- USB Type-C spec
- ARM 10-pin Cortex debug pinout (as given in the task brief)
- ISO 7816-2/-3

---

## 2. J2 / J5: USB4216-03-A

### 2a. Footprint vs datasheet (USB4216-03-A_GCT.pdf sheet 1, "Recommended PCB Layout", as viewed from the component side)

Datasheet signal-pad row, left to right: **A1/B12, A4/B9, B8, A5, B7, A6, A7, B6, A8, B5, B4/A9, B1/A12** (12 pads). There are 4 shell tabs and 2× Ø0.65 NPTH.

| Item | Datasheet | Footprint (J2 and J5 identical) | Result |
|---|---|---|---|
| Signal pad order | as above | A1 −3.2, A4 −2.4, B8 −1.75, A5 −1.25, B7 −0.75, A6 −0.25, A7 0.25, B6 0.75, A8 1.25, B5 1.75, B4 2.4, B1 3.2 | match |
| Outer GND span | 6.40 | 3.2−(−3.2) = 6.40 | match |
| VBUS span | 4.80 | 2.4−(−2.4) = 4.80 | match |
| Fine pitch | 7× 0.50 (B8…B5) | −1.75…1.75 = 3.50 = 7×0.50 | match |
| Pad widths | 4× 0.60, 8× 0.30 | A1/A4/B4/B1 0.6; others 0.3 | match |
| Pad length | 1.15 | 1.15 | match |
| Locating holes | 2× Ø0.65, 6.00 apart | NPTH Ø0.65 at x=±3 | match |
| Shell tab rows | 3.925 apart; tab heights 2× 1.25 (front), 2× 1.50 (rear) | y −2.688 / +1.237 (Δ 3.925); sizes 1.25×1.55 and 1.5×1.55 | match |
| Shell tabs | 4×, 1.55, 10.19 c-c | 4 pads at x=±5.095 (10.19 c-c), 1.55 wide | match (geometry). **Pad number "0", no net**: see USB-1 |

The datasheet pin table (sheet 1) lists 16 contacts: A1, A4, A5, A6, A7, A8, A9, A12, B1, B4, B5, B6, B7, B8, B9, B12, plus SHELL = **GND**.

On this part, A1+B12, A4+B9, B4+A9 and B1+A12 share one land each. So the symbol pins A9/B9/A12/B12 having no pad is correct: the merged land carries them, and in the netlist they are on the same net as their partner. Only SH is genuinely lost (shell → GND).

Ratings (sheet 1, Electrical): VBUS 5.00 A collectively, GND 6.25 A, A5/B5 1.25 A, other pins 0.25 A, 48 V DC.

### 2b. Pin table, J2 (TUSB1106 device port)

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| A1 (+B12) | GND | GND | OK | Pad A1 on GND. GCT sheet 1 pin table: A1/B12 = GND, shared land. |
| A12 (+B1) | GND | GND | NOTE | No own pad. Shares land "B1/A12" (GCT layout). Pad B1 = GND, so the connection is realised. Parity warning only (USB-4). |
| B1 | GND | GND | OK | as above |
| B12 | GND | GND | NOTE | No own pad. Shares land A1/B12. OK electrically (USB-4). |
| A4 (+B9) | VBUS | +5V | WARNING | Connected correctly. But +5V carries 40.9 µF and J2 VBUS is not isolated from the J5/D2 supply path (USB-2, USB-3). |
| A9 | VBUS | +5V | NOTE | No own pad. Merged into the "B4/A9" land (USB-4). |
| B9 | VBUS | +5V | NOTE | No own pad. Merged into the "A4/B9" land (USB-4). |
| B4 | VBUS | +5V | OK | as A4 |
| A5 | CC1 | Net-(J2-CC1) → R8 5.1k → GND | OK | Separate Rd per CC pin. UFP Rd 5.1 kΩ (Type-C spec, UNVERIFIED locally). |
| B5 | CC2 | Net-(J2-CC2) → R80 5.1k → GND | OK | as above |
| A6 | D+ | Net-(J2-D+-PadA6): R38 33 Ω → IC1.12 (D+), R33 1.5k **DNP** → /VPU(3.3) | CHECK | Joined to B6 (OK). No FS pull-up fitted (USB-5). |
| B6 | D+ | Net-(J2-D+-PadA6) | CHECK | Joined to A6 (OK). See USB-5. |
| A7 | D− | Net-(J2-D--PadA7): R37 33 Ω → IC1.11 (D−), **R36 1.5k fitted** → /VPU(3.3) | CHECK | Joined to B7 (OK). The D− pull-up makes the port enumerate as **low-speed** (USB-5). |
| B7 | D− | Net-(J2-D--PadA7) | CHECK | Joined to A7 (OK). See USB-5. |
| A8 | SBU1 | pad, no symbol pin, no net | OK | Unused in USB 2.0. The pad exists per the GCT layout. |
| B8 | SBU2 | pad, no symbol pin, no net | OK | same |
| SH | SHIELD | GND (symbol) / **no net on PCB** (pads "0") | WARNING | USB-1 |

### 2c. Pin table, J5 (RP2040 DirtyJTAG port)

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| A1 | GND | GND | OK | GCT pin table, land A1/B12 |
| B1 | GND | GND | OK | GCT pin table, land B1/A12 |
| A12 | GND | GND | NOTE | No own pad. Merged into land B1/A12 (USB-4). |
| B12 | GND | GND | NOTE | No own pad. Merged into land A1/B12 (USB-4). |
| A4 | VBUS | Net-(D2-A) → D2 SS12 → +5V | WARNING | The OR-ing diode blocks back-feed into J5. 40.9 µF sits behind D2 (USB-2). |
| B4 | VBUS | Net-(D2-A) | WARNING | same as A4 |
| A9 | VBUS | Net-(D2-A) | NOTE | No own pad. Merged into land B4/A9 (USB-4). |
| B9 | VBUS | Net-(D2-A) | NOTE | No own pad. Merged into land A4/B9 (USB-4). |
| A5 | CC1 | R3 5.1k → GND | OK | Rd per CC |
| B5 | CC2 | R79 5.1k → GND | OK | Rd per CC |
| A6 | D+ | joined to B6; R7 33 Ω → U7.47 (RP2040 USB_DP) | NOTE | RP2040 needs 27 Ω series (USB-6) |
| B6 | D+ | joined to A6 | NOTE | same |
| A7 | D− | joined to B7; R6 33 Ω → U7.46 (USB_DM) | NOTE | same |
| B7 | D− | joined to A7 | NOTE | same |
| A8 | SBU1 | pad, no symbol pin, no net | OK | unused |
| B8 | SBU2 | pad, no symbol pin, no net | OK | unused |
| SH | SHIELD | GND (symbol) / no net on PCB | WARNING | USB-1 |

No VBUS TVS or data-line ESD protection exists on either port. `parts.md` has no ESD/TVS parts. See USB-7.

---

## 3. J3: FTSH-105-01-L-DV-K, JTAG

### 3a. Physical mapping (computed from PCB pad coordinates, footprint-local)

The footprint is itself **numbered counter-clockwise**: pads 1–5 along y=0 at x=−2.54…+2.54, and pads 6–10 back along y=−4.07 at x=+2.54…−2.54. Symbol (CCW) and footprint (CCW) therefore agree pad-for-pad.

The question is how the physical positions map to the standard 2×5 layout, where pin 1 is opposite pin 2, odd pins are on one row and even pins on the other.

| Column (x) | Row A (y=0) pad → net | Std pin (row A) | Row B (y=−4.07) pad → net | Std pin (row B) |
|---|---|---|---|---|
| −2.54 | **1** → +2V5 | 1 VTref | **10** → IBEX_~TMS | 2 TMS/SWDIO |
| −1.27 | **2** → GND | 3 GND | **9** → IBEX_~TCK | 4 TCK/SWCLK |
| 0 | **3** → GND | 5 GND | **8** → IBEX_~TDO | 6 TDO/SWO |
| +1.27 | **4** → NC | 7 KEY | **7** → IBEX_~TDI | 8 TDI |
| +2.54 | **5** → NC | 9 GNDDetect | **6** → IBEX_~RESET | 10 nRESET |

**Result:** if physical position (col −2.54, row A) is the connector's pin-1 / cable pin-1 position, the board implements the 10-pin Cortex debug layout exactly. The only deviation is pin 9 (GNDDetect), which is NC.

The silkscreen pin-1 dot sits at (−2.55, 2.2), just outside pad 1, so the marking is consistent with pad 1. The ARM pinout itself comes from the task brief: UNVERIFIED (ARM document not in `datasheets/`). Samtec's own pin numbering and land pattern are not on the catalog page: UNVERIFIED (J3-3).

Geometry check vs Samtec page (the -DV drawing shows 5.84 mm/.230" tail span, 1.27 mm pitch):
- Footprint: pitch 1.27, row c-c 4.07, pads 0.74×2.79.
- Pad outer extent 4.07+2.79 = 6.86 mm, inner gap 1.28 mm. That contains the 5.84 mm tail span, which is plausible.
- The exact recommended land is UNVERIFIED.
- F.Fab body is 6.35×3.43 mm, which is the bare header. It does not show the **-K keying shroud** (a "Keying Shroud for mating with FFSD", -DV only, per the ordering grid). Courtyard is 8.35×9.72 mm. Shroud clearance is UNVERIFIED (J3-3).

### 3b. Pin table

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | VTref | +2V5 | OK | Target I/O rail. FPGA bank SA (pinlist: R6/R7/T6/U5/V5 are bank SA). VDD_SA balls P6/P8 = +2V5 (netlist). RP2040 IOVDD is +2V5 (U7.1 = +2V5). |
| 2 | GND | GND | OK | std pin 3 |
| 3 | GND | GND | OK | std pin 5 |
| 4 | KEY | unconnected | OK | std pin 7 = key/NC |
| 5 | GNDDetect | unconnected | NOTE | Std pin 9 is normally tied to GND on the target (J3-4) |
| 6 | nRESET | IBEX_~{RESET}: U1.R7 (IO_SA_A2), U7.6 (RP2040 GPIO4), R25 10k → +2V5 | CHECK | Pull-up present. Shared with the RP2040 (J3-2). |
| 7 | TDI | IBEX_~{TDI}: U1.T6 (IO_SA_B1), U7.5 (GPIO3) | CHECK | J3-2 |
| 8 | TDO | IBEX_~{TDO}: U1.R6 (IO_SA_A1), U7.4 (GPIO2) | CHECK | J3-2 |
| 9 | TCK | IBEX_~{TCK}: U1.V5 (IO_SA_B0), U7.3 (GPIO1) | CHECK | No pull-up/down on TCK. J3-2. |
| 10 | TMS | IBEX_~{TMS}: U1.U5 (IO_SA_A0), U7.2 (GPIO0), R30 10k → +2V5 | CHECK | J3-2 |

RP2040 pin numbers come from `RP2040.pdf` p.13 (QFN-56 pinout: pins 2..7 = GPIO0..GPIO5). The netlist confirms U7.7 = GPIO5.

The GateMate balls are **user GPIO (IO_SA_*)**, not the FPGA configuration JTAG (pinlist). J3 is therefore the debug port of the soft Ibex core, not "external JTAG to the FPGA" as DESIGN_INTENT assumed.

---

## 4. J1: ISO 7816 header (2×4, 2.54 mm, horizontal)

Footprint pad positions (local): pad 1 (0,0), 2 (2.54,0), 3 (0,2.54), 4 (2.54,2.54), 5 (0,5.08), 6 (2.54,5.08), 7 (0,7.62), 8 (2.54,7.62). So the footprint is **odd/even**: pin 1 is opposite pin 2.

The symbol is Counter_Clockwise: its graphic shows 1..4 down the left and 5..8 up the right, which suggests pin 1 opposite pin 8.

Pad numbers equal symbol pin numbers, so **electrically the PCB matches the netlist**. Only the drawing misrepresents the physical layout (J1-1).

Physical layout as built (row x=0 | row x=2.54):

| Row | x=0 | x=2.54 |
|---|---|---|
| 1 | pad 1 GND | pad 2 ISO (card VCC) |
| 2 | pad 3 /ISO_RST | pad 4 /ISO_CLK |
| 3 | pad 5 /ISO_IO | pad 6 /ISO_AS0 |
| 4 | pad 7 /ISO_AS1 | pad 8 /ISO_AS2 |

What the CCW symbol graphic implies instead: GND opposite AS2, ISO opposite AS1, RST opposite AS0, CLK opposite IO.

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| 1 | Pin_1 | GND | OK / CHECK | ISO C5 GND. Physical position: see J1-1. |
| 2 | Pin_2 | ISO (U3.6 TPS22919 OUT, U4.5 MIC5219 OUT, U6.19 TXB0108 VCCB, C38/C63 4u7) | CHECK | ISO C1 VCC. Rail voltage depends on R32/R34/R35 = ToDo and on U3/U4 exclusivity (see rails/U3/U4/U6 reviews). |
| 3 | Pin_3 | /ISO_RST (U6.20, B-side) | OK | ISO C2 RST. Push-pull from TXB0108. |
| 4 | Pin_4 | /ISO_CLK (U6.18) | OK | ISO C3 CLK |
| 5 | Pin_5 | /ISO_IO (U6.17) | WARNING | ISO C7 I/O is bidirectional with an open-drain card driver (ISO 7816-3, UNVERIFIED locally). TXB0108 translates push-pull only and cannot take pull-ups <50 kΩ. There is no pull-up on the net (J1-2). |
| 6 | Pin_6 | /ISO_AS0 (U6.16) | CHECK | Not an ISO 7816-2 contact. Purpose (C4/C8 AUX? card-adapter select?) is unknown (J1-3). |
| 7 | Pin_7 | /ISO_AS1 (U6.15) | CHECK | same |
| 8 | Pin_8 | /ISO_AS2 (U6.14) | CHECK | same |

Missing vs ISO 7816 contacts:
- C6 VPP: absent. Acceptable for class A/B/C cards if the reader leaves it unused (ISO 7816-3, UNVERIFIED locally).
- No card-presence switch contact (J1-3).

---

## 5. J4: 2×15 SMD socket (user I/O)

The footprint is odd/even (pad 2k−1 at x=+2.52, pad 2k at x=−2.52, same y), which matches the Odd_Even symbol. All 30 pads carry the netlist net.

Bank voltages come from the pinlist plus the netlist:
- EB: VDD_EB A16/B18 = +2V5
- WA: N5/P3 = +2V5
- SB: N11/N13 = +2V5
- SER: VDD_SER

| Pin | Net | FPGA ball / function | Status | Reason |
|---|---|---|---|---|
| 1 | +2V5 | rail (U12 MIC5219) | NOTE | Adjacent to pin 2 (+1V8). See J4-3. |
| 2 | +1V8 | rail (U9 MIC5219; PSRAM + bank WC) | NOTE | Exposed PSRAM/bank rail (J4-3) |
| 3 | Extern17 | A15 IO_EB_B8 | CHECK | 2.5 V I/O (J4-4) |
| 4 | Extern16 | B15 IO_EB_A8 | CHECK | " |
| 5 | Extern11 | A17 IO_EB_B5 | CHECK | " |
| 6 | Extern10 | B17 IO_EB_A5 | CHECK | " |
| 7 | Extern9 | C17 IO_EB_B4 | CHECK | " |
| 8 | Extern8 | C18 IO_EB_A4 | CHECK | " |
| 9 | Extern5 | D17 IO_EB_B2 | CHECK | " |
| 10 | Extern4 | D18 IO_EB_A2 | CHECK | " |
| 11 | Extern15 | C15 IO_EB_B7 | CHECK | " |
| 12 | Extern1 | F17 IO_EB_B0 | CHECK | " |
| 13 | Extern13 | C16 IO_EB_B6 | CHECK | " |
| 14 | Extern0 | F18 IO_EB_A0 | CHECK | " |
| 15 | Extern6 | E16 IO_EB_A3 | CHECK | " |
| 16 | SER_CLK_N | T13 SER_CLK_N; R12 "NA" DNP across P/N | CHECK | J4-5 |
| 17 | Extern3 | F15 IO_EB_B1 | CHECK | 2.5 V I/O |
| 18 | SER_CLK_P | T12 SER_CLK | CHECK | J4-5 |
| 19 | Extern12 | D16 IO_EB_A6 | CHECK | 2.5 V I/O |
| 20 | SER_TX_P | U13 SER_TX_P | CHECK | Direct, no AC coupling (J4-5) |
| 21 | Extern7 | E15 IO_EB_B3 | CHECK | 2.5 V I/O |
| 22 | SER_TX_N | V13 SER_TX_N | CHECK | J4-5 |
| 23 | FPGA_SPI_FWD | R4 IO_WA_B5 / SPI_FWD (config function) | CHECK | Config-related dual-use ball exposed (J4-6) |
| 24 | SER_RX_N | V11 SER_RX_N | CHECK | J4-5 |
| 25 | ~{RST_FPGA} | T15 RST_N; also R10 100 Ω ← RP2040 RP_RST, R76 10k ← PG_Core, R1 1k button, R45 2k LED, C4 100n | CHECK | External drive resets the FPGA or fights the RP2040 (J4-6) |
| 26 | SER_RX_P | U11 SER_RX_P | CHECK | J4-5 |
| 27 | Net-(J4-Pin_27) → R50 100 Ω → **CLK0** (N14, driven by CR1 osc via R5 100 Ω) | clock input 1 | WARNING | J4-2 |
| 28 | Net-(J4-Pin_28) → R59 100 Ω → CLK3 (R13) | clock input 4 | OK | Series-protected clock input from the header |
| 29 | GND | — | NOTE | Only 2 GND pins for 30 positions, with SerDes present (J4-5) |
| 30 | GND | — | NOTE | same |

---

## 6. Findings

**USB-1 — WARNING — J2 SH, J5 SH (4 shell pads "0" each) — net GND (symbol) / none (PCB)**
- Problem: The four shell tabs are numbered "0" in the footprint. The symbol pin is "SH", so the schematic's SH→GND connection is never transferred to copper. The shell pads have no net on either connector. Zones will not connect to them, and DRC will not flag the missing connection. Both shells float.
- Evidence (design): The netlist puts J2.SH and J5.SH on GND. In the PCB, J2/J5 pads `'0'` ×4 have net None (extracted from MillerV2.kicad_pcb). pcb_parity.md lines 10–31 agree.
- Evidence (spec): USB4216-03-A_GCT.pdf sheet 1, pin table: "SHELL — GND". The Recommended PCB Layout shows 4 shell lands.
- Impact: USB data still works, so this is not graded ERROR. However, cable-shield and ESD current has no defined return path, there is no ESD protection (USB-7), and copper does not match the schematic.
- Fix: Renumber the 4 shell pads to "SH" in the footprint, or add an "SH" pin mapping. Update PCB from schematic. Optionally connect via an RC or ferrite if a separate chassis ground is wanted.

**USB-2 — WARNING — J2.A4/B4, J5 via D2 — +5V**
- Problem: VBUS capacitance directly on the port is 40.9 µF, well above the 10 µF USB 2.0 attach limit (inrush).
- Evidence (design): +5V has C33 4u7, C36 100n, C64 4u7, C65 22u, C75 4u7, C78 4u7 = 40.9 µF. q.py net +5V; each capacitor's other pin is on GND (q.py ref). J2 VBUS connects straight to it. J5 reaches it through D2 SS12, which does not limit inrush.
- Evidence (spec): USB 2.0 §7.2.4.1, max 10 µF at VBUS. UNVERIFIED: the spec is not in `datasheets/`.
- Fix: Reduce the capacitance on the port side, or add a soft-start load switch/inrush limiter ahead of +5V.

**USB-3 — WARNING — J2.A4/B4 — +5V**
- Problem: J2 VBUS sits directly on +5V. When the board is powered from J5 only, +5V (J5 VBUS − V_F(D2)) appears on J2's VBUS contacts. A sink (Rd on CC) must not drive VBUS: this back-feeds a connected but unpowered host or charger. With A-to-C cables it drives the host's VBUS.
- Evidence (design): J2.A4/A9/B4/B9 = +5V = D2.1 (cathode). D2.2 = J5 VBUS. There is no diode or switch between J2 and +5V.
- Evidence (spec): USB 2.0 / Type-C: devices must not source VBUS upstream. UNVERIFIED locally.
- Fix: Add a second OR-ing diode (or ideal-diode/load switch) for J2 VBUS, mirroring D2.

**USB-4 — NOTE — J2/J5 A9, B9, A12, B12**
- Problem: These symbol pins have no footprint pad, which produces parity warnings.
- Evidence (design): pins/J2.md and pins/J5.md list "PCB pad NO".
- Evidence (spec): GCT layout labels the shared lands "A1 B12", "A4 B9", "B4 A9", "B1 A12", so these contacts are on the A1/A4/B4/B1 lands. Same net in the netlist, so no electrical issue.
- Fix: Optional. Use a 12-pin-land symbol or name the footprint pads to match, so the parity check is clean.

**USB-5 — CHECK (ERROR if full-speed is intended) — J2.A7/B7 (D−), J2.A6/B6 (D+)**
- Problem: The 1.5 kΩ pull-up is fitted on **D−** (R36). R33 on D+ is DNP. The port therefore enumerates as a **low-speed (1.5 Mb/s)** device. DESIGN_INTENT (assumed) says "USB FS PHY".
- Evidence (design):
  - R36 [1.5k] pin 2 = Net-(J2-D--PadA7), pin 1 = /VPU(3.3) = IC1.1.
  - R33 [1.5k **DNP**] connects to D+.
  - IC1 SPEED (pin 10) = TranSpeed = U1.L3, set by FPGA logic.
- Evidence (spec): TUSB1106.pdf p.3 note A: "Connect to D– for low-speed operation and to D+ for high-speed operation." (This is the datasheet's wording; full-speed is meant, since the device is FS/LS only.) p.4 pin table, D+: "For full-speed mode, connect to pin Vpu(3.3) via a 1.5-kΩ resistor". SPEED pin: LOW = LS, HIGH = FS.
- Fix: For FS, swap the population (fit R33, DNP R36) and drive TranSpeed high. If LS is intended, confirm that the gateware sets SPEED low.

**USB-6 — NOTE — J5.A6/B6, A7/B7**
- Problem: The USB series resistors are 33 Ω. RP2040 documentation calls for 27 Ω.
- Evidence (design): R6 [33] (D−), R7 [33] (D+).
- Evidence (spec): RP2040.pdf p.13 (USB_DM/USB_DP row: "A 27 Ω series termination…"). RP2040_hw_design.pdf p.12: "these I/Os do require 27 Ω series termination resistors".
- Fix: Change to 27 Ω.

**USB-7 — NOTE — J2, J5 (VBUS, D±, CC)**
- Problem: There is no ESD/TVS protection on either USB port, while DESIGN_INTENT (assumed) lists bench ESD exposure on the USB connectors.
- Evidence (design): No TVS/ESD parts in parts.md. D± go straight through 33 Ω to IC1 and U7.
- Evidence (spec): There is no part datasheet requirement, so this is a NOTE (intent-dependent).
- Fix: Add a low-capacitance USB ESD array (D+, D−, VBUS, optionally CC) at each connector.

**J3-1 — OK / info — J3 numbering**
- The CCW symbol plus the CCW-numbered footprint place every signal at the standard 10-pin Cortex position (table 3a). There is no swap. This answers the brief's concern: the footprint is not odd/even, so no mismatch exists.

**J3-2 — CHECK — J3.6..10 — IBEX_~{TMS/TCK/TDO/TDI/RESET}**
- Problem 1: J3 connects to FPGA **user GPIO in bank SA** (U5/V5/R6/T6/R7 = IO_SA_A0/B0/A1/B1/A2 per pinlist), i.e. a soft Ibex TAP. It is not the GateMate configuration JTAG.
- Problem 2: The same nets go to RP2040 GPIO0..4 (U7 pins 2–6). An external probe on J3 contends with RP2040 firmware unless the DirtyJTAG firmware tri-states those pins.
- Problem 3: There is no defined TCK idle pull, and TDI has no pull-up.
- Evidence (design): q.py ref J3 / U7. Pinlist lines for U5, V5, R6, T6, R7.
- Evidence (spec): RP2040.pdf p.13 pinout (pins 2–6 = GPIO0–4). gatemate-ccgm1a1-pinlist.csv (IO_SA_*).
- Fix/confirm:
  - Confirm the intent (Ibex debug, not FPGA config).
  - Make sure the RP2040 firmware keeps GPIO0–4 Hi-Z when an external probe is used, or add series resistors or a jumper.
  - Optionally add a TCK pull-down.

**J3-3 — CHECK — J3 mechanical / pin-1**
- Problem: The Samtec catalog page (FTSH-105-01-L-DV-K.pdf) does not give the pin-numbering diagram or the recommended land pattern. The correct mapping in J3-1 relies on footprint pad 1 being the physical pin-1 position, and on the **-K keying shroud** orienting the FFSD/ARM cable so that cable pin 1 lands on pad 1.
- Evidence (design): The F.Fab outline is the bare 6.35×3.43 mm body, with no shroud drawn. The silk pin-1 dot is next to pad 1.
- Evidence (spec): FTSH-105-01-L-DV-K.pdf ordering grid: "–K = Keying Shroud for mating with FFSD (Style –01 only, 05 thru 25 pins/row, –DV only)". The pin numbering and land pattern are UNVERIFIED: the Samtec footprint drawing (FTSH-1xx-xx-xxx-DV-K-xx mechanical) is needed.
- Fix: Get the Samtec part drawing. Verify the pin-1 corner, the key side and the shroud courtyard against the footprint and 3D model.

**J3-4 — NOTE — J3.5 (std pin 9, GNDDetect) — unconnected**
- Problem: The ARM 10-pin layout defines pin 9 as GNDDetect, normally tied to GND on the target, so some probes can detect the target. This design leaves it NC.
- Evidence (design): J3.5 = unconnected-(J3-Pin_5-Pad5).
- Evidence (spec): Task-brief pinout. ARM document not in repo (UNVERIFIED).
- Fix: Tie to GND unless deliberately NC.

**J1-1 — CHECK — J1 all pins — symbol graphic vs footprint**
- Problem: The Counter_Clockwise symbol graphic suggests pin 1 opposite pin 8 (GND↔AS2, ISO↔AS1, RST↔AS0, CLK↔IO). The PinHeader_2x04 footprint is odd/even: GND↔ISO, RST↔CLK, IO↔AS0, AS1↔AS2. Copper matches the netlist (pad n = pin n). But any cable, adapter or card-socket board wired from the schematic picture will be miswired, and VCC (pad 2) sits directly opposite GND (pad 1).
- Evidence (design): PCB pad coordinates in §4. Symbol `Connector_Generic:Conn_02x04_Counter_Clockwise`.
- Evidence (spec): KiCad standard PinHeader_2x04 footprint numbering (odd/even), confirmed from the PCB pad coordinates.
- Fix: Change the symbol to `Conn_02x04_Odd_Even`, or the footprint to a CCW-numbered variant, so that drawing equals physical. Document the mating-side pinout.

**J1-2 — WARNING — J1.5 — /ISO_IO (U6.17 TXB0108 B-side)**
- Problem: The ISO 7816 card I/O is bidirectional with open-drain drivers, needing a pull-up to card VCC on the reader side. The TXB0108 cannot translate open-drain signals and tolerates only ≥50 kΩ pull-ups. There is no pull-up anywhere on the net, so the high level is undefined when the card releases the line.
- Evidence (design): /ISO_IO connects only J1.5 and U6.17. The A-side iso_IO connects U1 and U6 only (rails.md).
- Evidence (spec):
  - TXB0108.pdf p.15 §7.1: "This device can only translate push-pull CMOS logic outputs. If for open-drain signal translation, please refer to TI TXS products".
  - p.17 §7.3.5: pull-ups must be >50 kΩ, and the device "should not be used in applications such as I2C or 1-Wire where an open-drain driver is connected".
  - The ISO 7816-3 open-drain I/O requirement is UNVERIFIED (standard not in repo).
- Fix: Route ISO_IO through an open-drain-capable translator (TXS0102/TXS0108E, or a discrete MOSFET translator) with a pull-up to ISO VCC. Cross-check with the U6 review, which also covers VCCA=+2V5 > VCCB with a 1.8 V class-C card.

**J1-3 — CHECK — J1.6..8 /ISO_AS0..2; missing contacts**
- Problem: AS0..AS2 are not ISO 7816-2 contacts. Their function is undocumented (AUX C4/C8? socket address select?). C6 (VPP) and a card-presence switch are not provided. The mating-side pinout is UNKNOWN per DESIGN_INTENT.
- Evidence (design): q.py ref J1.
- Evidence (spec): ISO 7816-2 contact list from the task brief (C1 VCC, C2 RST, C3 CLK, C5 GND, C6 VPP, C7 IO). UNVERIFIED locally.
- Fix: Document the mating cable/socket pinout. Decide whether card-detect is needed, so the FPGA does not apply VCC with no card present.

**J4-1 — OK / info — J4 footprint/symbol**
- Odd_Even symbol on the odd/even PinSocket footprint: consistent. All 30 pads carry their nets.

**J4-2 — WARNING — J4.27 — Net-(J4-Pin_27) → R50 100 Ω → CLK0**
- Problem: The board oscillator clock CLK0 (CR1 → R5 100 Ω → U1.N14) is also routed through R50 to the header. This creates an unterminated stub on the main clock (SI and EMI). Anything plugged into pin 27 that drives or loads it fights the oscillator, and both outputs see each other through 200 Ω.
- Evidence (design): q.py ref R50 / R5. CLK0 = R5.1, R50.1, U1.N14 (pinlist: N14 = CLK0, "1st clock input").
- Evidence (spec): ECS-TXO-3225MV.pdf is not opened here. The oscillator load and drive check belongs to the CR1 review. The contention mechanism follows from the netlist.
- Fix: Confirm whether pin 27 is meant as a clock output to a daughterboard or as an external clock input. If it is an input, it should go to a separate clock-capable ball (like pin 28 → CLK3), not onto the oscillator net. If it is an output, consider making R50 DNP by default.

**J4-3 — NOTE — J4.1 +2V5, J4.2 +1V8**
- Problem: Both regulated rails are exposed on adjacent pins. +1V8 feeds the PSRAM (U10/U11) and FPGA bank WC, and +2V5 feeds the whole FPGA I/O, RP2040, flash and so on. External load on these rails is unbudgeted (MIC5219). A short between pins 1 and 2 drives 2.5 V into the 1.8 V PSRAM rail.
- Evidence (design): q.py ref J4 pins 1, 2.
- Evidence (spec): MIC5219 current limit belongs to the U9/U12 reviews.
- Fix: Document the allowed external current. Consider a polyfuse or series resistor, or non-adjacent placement.

**J4-4 — CHECK — J4.3..15, 17, 19, 21 Extern*, all bank EB**
- Problem: All Extern* signals are bank-EB I/O at **2.5 V**, not 5 V or 3.3 V tolerant. There is no series protection.
- Evidence (design): VDD_EB balls A16/B18 = +2V5 (netlist). Balls per pinlist.
- Evidence (spec): The GateMate DS1001 abs-max for VDD_IO pins is to be cited in the U1 review.
- Fix: Confirm the voltage of the mating hardware.

**J4-5 — CHECK — J4.16/18 SER_CLK_N/P, 20/22 SER_TX_P/N, 24/26 SER_RX_N/P**
- Problem: The SerDes is brought straight to a 2.54 mm socket with no AC coupling. The only GND pins are 29/30, at the far end. R12 across SER_CLK is "NA" DNP.
- Evidence (design): q.py ref J4, R12.
- Evidence (spec): GateMate_DS1001.pdf p.169 (Fig. 5.4 notes, Case 3a). This text covers the **CCGM1A2 2nd SerDes**; it is applied here to SER1 (U13/V13/U11/V11) **by analogy**: "Typically, AC coupling C1 and C2 is required. If this is not the case, a direct connection can be established … provided that the interface specification allows it." I found no SER1-specific statement on pp.160–172.
- Fix: Confirm intended use. Note that 2.54 mm headers are only usable for low-rate SerDes tests.

**J4-6 — CHECK — J4.25 ~{RST_FPGA}, J4.23 FPGA_SPI_FWD (R4)**
- Problem: The FPGA reset and a configuration-function ball are exposed. Grounding pin 25 holds the FPGA in reset. Driving it high fights the RP2040 reset driver (via R10 100 Ω) and the PG pull. The behaviour of SPI_FWD during configuration needs to be known before it is used as a user pin.
- Evidence (design): q.py ref J4, R10, R76, R1.
- Evidence (spec): See the U1 review for the RST_N/SPI_FWD function.
- Fix: Confirm intent and document it.

---

## 7. Open questions for the designer
1. USB-5: Should J2 (TUSB1106) be full-speed or low-speed? The D− pull-up currently selects LS.
2. USB-1: Is the floating shell deliberate? If not, renumber the footprint shell pads to SH.
3. USB-3: When powered from J5 only, J2 VBUS is live. Is a second OR diode acceptable?
4. J3: Is J3 meant only for the soft Ibex core? Does the RP2040 firmware release GPIO0–4 when an external probe is attached? Which cable/probe is used (FFSD 10-pin, keyed)?
5. J1: What does the mating card socket/cable pinout look like? What are AS0..AS2? Is card-detect needed? Which card classes (A 5 V / B 3 V / C 1.8 V) must be supported?
6. J4: Is pin 27 a CLK0 output or an external clock input? What is the expected external load on +2V5/+1V8? What voltage does the mating hardware use? What is the intended SerDes use?
