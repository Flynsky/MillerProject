# ISO 7816 interface rework — U8 SN74LVC2T45DCUR, U15 SN74LVC2G07DBVR, R47, R66, C76, C83, J1

Snapshot: schematic files saved 2026-12-06 17:20:18 (KiCad 10.0.8, `kicad-cli sch export netlist`). Replaces U6 (TXB0108, removed).

Datasheets read:
- `datasheets/sn74lvc2t45.pdf` — TI SCES516N (Dec 2003, rev. Jun 2024): p.1 features (VCC isolation, Ioff), p.3 Fig 4-1 / Table 4-1 (DCU pinout), p.4–5 §5.3 Recommended Operating Conditions, p.6 §5.5 Electrical Characteristics, p.14 §7.1 ("high on DIR allows data transmission from A to B"), p.15 Table 7-1 Function Table, p.19 §8.3.1 Power-Up Consideration (bypass).
- `datasheets/sn74lvc2g07.pdf` — TI SCES308M (Aug 2001, rev. Nov 2026): p.3 Fig 4-1 / Table 4-1 (DBV pinout), p.4 §5.3 Recommended Operating Conditions (VIH/VIL, VI/VO ≤ 5.5 V, IOL), p.5 §5.5 (II ±5 µA, Ioff), p.9 §7.3.1 (open-drain pull-up "typically 10kΩ"), §7.3.2 (Ioff), §7.3.3 (no floating CMOS inputs), p.10 §7.3.5 (over-voltage tolerant inputs), Function Table (A=L → Y=L, A=H → Y=Z), p.13 §8.3 (0.1 µF bypass).
- `references/ts_102221v150000p.pdf` — ETSI TS 102 221 V15.0.0: §4.5.1.1 (C4/C8 unused: low or high-Z), §4.5.3 (inactive contacts 0 ± 0.4 V), Tables 5.2/5.3 (class A RST/CLK), 5.4 (class A I/O), 5.5/5.8 (class B), 5.9/5.12 (class C: VCC 1.62–1.98 V; I/O VOH ≥ 0.7·VCC at IOH 20 µA; tR/tF ≤ 1 µs at 30 pF; note 1 pull-up 20 kΩ), Table 6.6 note (≈10 kΩ for fast Di).
- `GateMate_DS1001.pdf` p.161 Table 4.5 (VIN max VDDIO + 0.4 V; VIH 0.43–0.51·VDDIO without Schmitt trigger).

## Pin table

| Pin | Name | Net | Status | Reason + citation |
|---|---|---|---|---|
| U8.1 | VCCA | +2V5 | OK | 1.65–5.5 V (p.3 Table 4-1, p.4 §5.3). Bank EA = +2V5. C39 100 nF on +2V5 next to U8 (schematic placement). |
| U8.2 | A1 | iso_rst (U1.J18) | OK / NOTE | Input (DIR = H). FPGA VOH 2.5 V ≥ VIH 1.7 V (VCCI 2.3–2.7 V, p.4). Floats until the FPGA is configured → N-22. |
| U8.3 | A2 | iso_clk (U1.J17) | OK / NOTE | As A1. |
| U8.4 | GND | GND | OK | |
| U8.5 | DIR | +2V5 | OK | DIR = H → A to B (p.14 §7.1, p.15 Table 7-1); DIR is referenced to VCCA (p.1), VCCA = +2V5 → VIH 1.7 V met. |
| U8.6 | B2 | /ISO_CLK → J1.3 | OK | Push-pull at VCCB, VOH ≥ VCCO − 0.1 V at 100 µA (p.6 Table 5.5) ≥ 0.7·VCC (TS 102 221 Tables 5.3/5.7/5.11); ns edges ≪ 9 % of period / 50 ns. |
| U8.7 | B1 | /ISO_RST → J1.4 | OK | VOH ≥ VCC − 0.1 V ≥ VCC − 0.7 V (Table 5.2). |
| U8.8 | VCCB | ISO | OK / NOTE | 1.65–5.5 V (p.4). ISO = 0 V when the card is off → VCC isolation: both ports high-Z (p.1), Ioff ±2 µA (p.6) → C2/C3 ≤ 0.1 V into 50 kΩ, meets §4.5.3. Class C lower limit 1.62 V (Table 5.9) is below VCCB min 1.65 V — fine with U4 set to ≈1.8 V (N-23). C76 100 nF on ISO. |
| U15.1 | 1A | iso_IO_tx (U1.J16) | OK / NOTE | TX: A = L pulls the card line low, A = H releases (Function Table). Over-voltage tolerant (p.10 §7.3.5), FPGA 2.5 V ≥ VIH. Floats before configuration → N-22. |
| U15.2 | GND | GND | OK | |
| U15.3 | 2A | /ISO_IO | **ERROR (class C)** | RX input. VCC = +2V5 → VIH = 1.7 V (p.4 §5.3, VCC 2.3–2.7 V). Class C line high ≤ VCC(card) = 1.62–1.98 V (Table 5.9) minus R66 · leakage → below 1.7 V → E-07. Classes A/B OK. |
| U15.4 | 2Y | iso_IO_rx (U1.J15, R47 → +2V5) | OK / WARNING | Open-drain output, pull-up R47 to +2V5 (VO ≤ 5.5 V, p.4). R47 value "ToDo" → W-19. GateMate VIH ≤ 0.51 · 2.5 = 1.28 V (DS1001 Table 4.5). |
| U15.5 | VCC | +2V5 | **ERROR (class C)** | See U15.3; fix: +1V8. C83 100 nF (p.13 §8.3: 0.1 µF). |
| U15.6 | 1Y | /ISO_IO | OK | Open-drain, IOL 8 mA at VCC 2.3 V (p.4) ≫ card-side pull-up current. Never drives high → cannot fight the card. Ioff: no path to ISO when unpowered (p.9 §7.3.2). |
| R66 | pull-up | ISO ↔ /ISO_IO | WARNING | Value "ToDo" → W-19 (recommend 10 kΩ). Goes to ISO, so the line is 0 V when the card is off (meets §4.5.3, fixes the old TXB0108 finding E-06). |
| R47 | pull-up | +2V5 ↔ iso_IO_rx | WARNING | Value "ToDo" → W-19 (recommend 10 kΩ, p.9 §7.3.1). |
| C76 | 100 nF | ISO | OK | U8 VCCB bypass (p.19 §8.3.1). |
| C83 | 100 nF | +2V5 | OK | U15 VCC bypass. |
| J1.1 / J1.8 | GND | GND | OK | |
| J1.2 | VCC | ISO | OK | Card VCC (C1). |
| J1.3 | CLK | /ISO_CLK | OK | |
| J1.4 | RST | /ISO_RST | OK | |
| J1.5 | I/O | /ISO_IO | OK | Open-drain with reader pull-up — matches Table 5.4/5.8/5.12 note 1. |
| J1.6 / J1.7 | AS | iso_ASO (U1.H16), iso_AS1 (U1.H15) | CHECK | Direct FPGA (bank EA, 2.5 V) to header, no level shift / series R → C-26. |

Footprints: U8 `Package_SO:VSSOP-8_2.3x2mm_P0.5mm` (KiCad std, pads 1–4 left top→bottom, 5–8 right bottom→top) = TI DCU0008A (p.3 Fig 4-1). U15 `LovelyLittleLibary:SOT-23-6_L2.9-W1.6-P0.95-LS2.8-BR` (EasyEDA import): pads 1–3 at x=+1.35 (y +0.95 → −0.95), 4–6 at x=−1.35 (y −0.95 → +0.95), pin-1 dot at (1.4, 1.65) next to pad 1 → standard SOT-23-6 rotated 180°, counter-clockwise numbering, matches TI DBV (p.3 Fig 4-1). PCB pad nets = schematic nets (pcb_parity.md clean for U8/U15/J1).

## Findings

**E-07 — ERROR — U15.5 (VCC), U15.3 (2A) — +2V5, /ISO_IO.** Receive buffer threshold too high for class C.
- Design: U15 VCC = +2V5; 2A on /ISO_IO pulled to ISO via R66; U4/isoV2 still provide a ≈1.8 V setting (E-01 / C-05).
- Spec: SN74LVC2G07 VIH = 1.7 V at VCC 2.3–2.7 V (p.4 §5.3). Class C VCC = 1.62–1.98 V (TS 102 221 Table 5.9); card VOH ≥ 0.7·VCC at IOH 20 µA (Table 5.12). Line high with R66 = 10 kΩ and ≤ 25 µA leakage (card 20 µA + U15 II 5 µA, p.5): 1.62 − 0.25 = 1.37 V worst case; 1.8 − 0.25 = 1.55 V nominal. All < 1.7 V → a released line reads as 0, T=0/T=1 reception fails for class C cards. Class A (≥ 3.8 V) and class B (≥ 0.7·2.7 = 1.89 V) pass.
- Fix: connect U15.5 to +1V8 (keep C83). VIH = 0.65·VCC = 1.17 V at 1.8 V (1.20 V at +1V8 = 1.85 V). 1A tolerates 2.5 V (p.10 §7.3.5), 2Y may be pulled to +2V5 and 1Y to 5 V (VO ≤ 5.5 V, p.4), IOL 4 mA at 1.65 V (p.4) ≫ 0.55 mA needed. No back-feed into +1V8 (PSRAM abs max 2.3 V): only negative clamps (p.10 Fig 7-1), over-voltage-tolerant inputs without positive clamp (p.10 §7.3.5). VIL 0.35·1.65 = 0.58 V ≥ card VOL 0.3/0.4 V. Alternative: drop class C (then document it and constrain isoV2).

**W-19 — WARNING — R66, R47 — /ISO_IO, iso_IO_rx.** Pull-up values "ToDo".
- R66 (reader pull-up, Table 5.4/5.8/5.12 note 1): 20 kΩ gives tR ≈ 2.2·20 kΩ·30 pF = 1.32 µs > 1 µs (tR limit at 30 pF, same tables); with header/cable/U15 (~45 pF) ≈ 2 µs. 10 kΩ: 0.66 µs (30 pF) / ≈ 1.0 µs (45 pF). Card sink at 10 kΩ ≤ 5.5 V/10 kΩ = 0.55 mA ≤ 1 mA (VOL condition). → **R66 = 10 kΩ** (Table 6.6 note recommends ≈10 kΩ anyway). Fast Di (Table 6.6, 400 ns) is not reachable with 10 kΩ unless C ≤ 18 pF — do not offer DI = 0111.
- R47: **10 kΩ** to +2V5 (sn74lvc2g07 p.9 §7.3.1 "typically, a 10kΩ resistor is suitable"); 0.25 mA sink, RC with ~10 pF = 0.1 µs.

**C-26 — CHECK — J1.6, J1.7; U1.H16, U1.H15 — iso_ASO, iso_AS1.** FPGA bank-EA balls go straight to the card header.
- If these are card contacts C4/C8: TS 102 221 §4.5.1.1 requires low or high-Z when unused (gateware must never drive them high unless a function is defined). Any voltage above VDDIO + 0.4 V = 2.9 V (DS1001 Table 4.5) — a card that actually drives C4/C8 (USB-ICC / proprietary) at class A, or a miswired cable (C-10: the odd/even footprint puts pin 2 next to pins 1/4 only, not next to 6/7) — is applied directly to the FPGA. No series resistance limits the clamp current.
- Fix: either remove them (C4/C8 are not used by T=0/T=1, TS 102 221 §4.5.2.1) or add 1 kΩ series resistors / 0 Ω DNP links, and state which card contacts J1.6/J1.7 map to.

**N-22 — NOTE — U15.1, U8.2, U8.3 — iso_IO_tx, iso_rst, iso_clk.** Inputs float while the FPGA is unconfigured (DS1001 p.141 Table 3.2: high-Z). sn74lvc2g07 p.9 §7.3.3: "Do not leave standard CMOS inputs floating"; ISO is off in that state (isoV0/isoV1 10 kΩ pull-downs), so there is no card-side effect, only undefined input current. Add 10 kΩ pull-up iso_IO_tx → +2V5 (line released by default) and 10–100 kΩ pull-down on iso_rst (RST low by default). Gateware rules: hold iso_rst = 0 and iso_IO_tx = 1 before enabling ISO (U8 B-port follows A as soon as VCCB is up); deactivate RST → CLK low → iso_IO_tx = 0 → ISO off (ISO/IEC 7816-3 §6.4).

**N-23 — NOTE — U15 symbol, U8.8.** U15 symbol (LovelyLittleLibary) has all pins "unspecified", no datasheet/MPN field → ERC cannot check it (6 pin_to_pin warnings). U8 VCCB min 1.65 V vs class C VCC min 1.62 V — keep the ISO 1.8 V setpoint ≥ 1.65 V incl. tolerance.

## Resolved by this rework
- E-05 (TXB0108 VCCA ≤ VCCB violated for class C): U8 accepts any VCCA/VCCB 1.65–5.5 V combination (p.1, p.4).
- E-06 (open-drain I/O through TXB0108, no pull-up): I/O now uses open-drain buffers + R66 pull-up to card VCC.
- W-08 (TXB0108 OE tied high while VCCB switches): U8 has VCC isolation (p.1); U15 never drives high.
- N-10 (TXB0108 unused channels): part removed.
- Previous §4.5.3 concern (I/O leaking onto an unpowered card): R66 goes to ISO, U8 is high-Z at VCCB = 0.

## Update — snapshot 2026-12-06 18:19:08
Changes: FPGA bank EA (VDD_EA balls G14/H17/J14/L14/L17) moved from +2V5 to +1V8; U8.1 (VCCA), U8.5 (DIR), U15.5 (VCC), R47 now on +1V8; R47 = R66 = 10k; R87 100k iso_rst→GND, R88 100k iso_IO_tx→GND; R86 1k (J1.6↔iso_ASO), R76 1k (J1.7↔iso_AS1).

| Pin | Net | Status | Reason |
|---|---|---|---|
| U8.1 VCCA / U8.5 DIR | +1V8 | OK | 1.65–5.5 V; DIR VIH = 0.65·VCCA (sn74lvc2t45 p.4) — DIR tied to VCCA = high = A→B. |
| U8.2/3 A1/A2 | iso_rst/iso_clk (1.8 V bank) | OK | VIH = 0.65·VCCA ≈ 1.17 V; R87 holds RST low before configuration. iso_clk floats before configuration (card off — harmless). |
| U15.5 VCC | +1V8 | OK | E-07 resolved: VIH 0.65·1.8 ≈ 1.17 V ≤ class C line high (≥ 1.37 V worst case). No back-feed into +1V8: negative clamps only (p.10 Fig 7-1). |
| U15.1 1A | iso_IO_tx, R88 → GND | OK | Before configuration 1A = L → I/O held low (card VCC off then). |
| U15.4 2Y | iso_IO_rx, R47 10k → +1V8 | OK | FPGA bank 1.8 V, VIH ≤ 0.51·1.8 = 0.92 V (DS1001 Table 4.5). |
| R66 | 10k ISO → /ISO_IO | OK | tR ≈ 0.66 µs at 30 pF; card sink ≤ 0.55 mA. |
| R86 / R76 | 1k series AS0/AS1 | OK | C-26 resolved. Residual: bank 1.8 V (VIN ≤ 2.2 V); 5 V external → ≤ 2.8 mA clamp current. |
| isoV1 (G17) → U4.EN | 1.8 V | **ERROR E-08** | MIC5219 VEN,H ≥ 2.0 V (MIC5219.pdf p.7). Bank EA can only reach 1.8 V. |
| isoV0 (G16) → U3.ON | 1.8 V | OK | TPS22919 VIH ≥ 1.0 V (TPS22919.pdf p.5). |
| isoV2 (G18) → R32 | 1.8 V | CHECK C-05 | Class A: U4 ADJ ≈ 2.9 V back-drives the 1.8 V pin via R32 unless isoV2 is driven low. |

## Update — snapshot 2026-12-06 20:14:48
Bank EA, U8.1/5 and R47 on +2V5; U15.5 + C83 on +1V8. U15: 1A VIH 1.17 V ← FPGA 2.5 V (OK, input 5.5 V tolerant); 2A VIH 1.17 V ← card I/O (class C ≥ 1.37 V worst case, OK; class A 5 V within 5.5 V input range); 1Y/2Y open-drain to ISO/+2V5 (OK). U8: VCCA 2.5 V, VCCB = ISO. isoV1 at 2.5 V ≥ MIC5219 VEN,H 2.0 V. ISO divider R34/R35/R32 = 22k/31.6k/14.3k → Z 3.03 V (B), low 1.80 V (C). Alternative U15 VCC = ISO rejected (class A: 1A VIH 3.5 V > 2.5 V drive).
