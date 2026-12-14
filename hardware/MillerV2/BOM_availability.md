# MillerV2 – BOM availability (LCSC / Mouser / DigiKey)

Checked 2026-12-13 against the live schematic (`kicad-cli sch export bom`, branch MergingOlimex).
Fully-DNP parts (U5, R12, C79) are left out.

**How reliable each column is**
- **LCSC:** live stock from LCSC's product API for every C-number.
- **Mouser / DigiKey:** both sites block automated requests, so these columns come from web-search snapshots of their product pages. Stock numbers are only a guide, and regional sites disagree. Re-check before ordering.
- ✅ = listed and in stock · ⚠️ = listed, but 0 stock or the stock could not be confirmed · ❌ = not listed / not found · ? = not found by search (Mouser hides a lot from search engines, so this does not mean "not sold").

## 1. Problem parts (decide before ordering)

| Ref | Part | LCSC | Mouser | DigiKey | Pin-compatible alternative | Notes |
|---|---|---|---|---|---|---|
| U1 | value **CCGM1A2** (symbol: CCGM1A1) – FPGA | A2: ❌ · A1: ⚠️ C5567851, **0 stock** | A2: ❌ · A1: ? | **A2: ✅ 4158-CCGM1A2-BGA324-ND, 94 in stock** (checked 2026-12-14) · A1: ✅ | A1 ↔ A2 are pin-compatible (Cologne Chip UG1004) | A2 is available, but only at DigiKey. Decide A1 or A2; with A1, fit R41–R44 (the review flags the current population as not valid for A1). |
| IC1 | TUSB1106PWR (USB PHY) | ⚠️ C2877032, **0 stock** ($5.97) | ✅ 595-TUSB1106PWR, ~2.3k | ✅ listed | TUSB1106IPWRQ1: same TSSOP-16, but **differential input mode only**. Check this against how VPO/VMO are driven. The RSV/RGT/RTZ variants are QFN and need a footprint change. | No LCSC number in the schematic. Order from Mouser/DigiKey and consign it to JLC. |
| U2 | ZD25WQ16C(SIGT) (RP2040 flash, +2V5) | ⚠️ C5353597, **0 stock** | ❌ | ❌ | 1) **GigaDevice GD25WQ16ESIGR** (1.65–3.6 V, 208 mil, Winbond-style status registers): only found at Arrow, not confirmed at LCSC/Mouser/DigiKey. 2) **Macronix MX25R1635FM2IH2** (1.65–3.6 V, 8-SOP): DigiKey ✅ ~2.2k. **208 mil not confirmed.** The QE bit sits in SR1 (not SR2 like Winbond/Zetta), so check or rebuild the boot2 in `dirtyJtag.uf2`, otherwise it won't boot. | ⛔ **Not** GD25Q16ESIGR (LCSC C2922792, 49k in stock), W25Q16JV or W25Q16RV: they need ≥ 2.7 V and the rail is 2.5 V. W25Q16JW/DW are 1.8 V only. |
| U10, U11 | LY68S3200SLT (PSRAM, 1.8 V) | ⚠️ C261882, **0 stock** | ❌ | ❌ | **ISSI IS66WVS4M8ALL-104NLI** (32 Mbit, 1.65–1.95 V, SOIC-8 150 mil): DigiKey ✅ ~800 (26 weeks lead time), LCSC C17645790 0 stock, Mouser ?. Pinout and timing have **not been checked against the datasheet**; do that before swapping. Espressif ESP-PSRAM32 (1.8 V, SOP8-150) would be another candidate, but no listing was found at the three distributors. | ⛔ Not the **BLL** variant (2.7–3.6 V). Lyontek parts are effectively only sold through LCSC. |
| U14 | TPS62A02ADRLR (buck, SOT-563) | ⚠️ C5820994, **0 stock** | ⚠️ listed (~100, only via aggregator snapshot) | ⚠️ **0 stock, restock expected 2027-04-05** (checked 2026-12-14). TPS62A02DRLR is also 0 (2027-04-22). | TPS62A02**DRLR** (same SOT-563 pinout, PSM instead of forced PWM at light load): LCSC C5350187 is also 0 stock today; listed at DigiKey | `review/parts.md` still lists C25687169 = TPS62A02A**PDDCR** (SOT-23-6, different pinout). That entry is stale. The live schematic's C5820994 is the correct part. |
| J2, J5 | USB4216-03-A (USB-C, footprint `USB421603A`) | ❌ USB4216 not at LCSC. The field C37616412 is **USB4215-03-A** (124 in stock), whose **land pattern differs** | ✅ 640-USB4216-03-A, ~5k (older snapshot) | ✅ listed, 10 weeks lead time | No drop-in at LCSC. Using USB4215 means changing the footprint (plated shell slots). | Remove C37616412 from the field, or change the footprint. |
| FPGA_BUT1, FPGA_RST1, RP-BOOT1 | Würth 434133025816 (tactile switch) | ⚠️ The field C778166 is **G-Switch GT-TC048A-H025-L1** (8,090 in stock, 4.2×3.2 mm clone, land pattern not checked). The Würth original is listed at JLC as C5504987, but LCSC's API returns "not found". | ? | ✅ ~4.9k–8.2k (17–27 weeks lead time) | The G-Switch clone is probably fine (same 4.2×3.2 SMD-4P body), but its datasheet has not been checked against the footprint | |
| CFG_SET1 | DSHP04TS-S (4× DIP, 1.27 mm) | ✅ C319050 (XKB), 18,709 | ❌ | ❌ | LCSC: C40736 YE DSHP04TSGET (21k). Mouser/DigiKey: **Same Sky DS05-127-2-04BK-SMT-TR** (DigiKey, 1.27 mm, 4 positions). Check its pad span against the 7.62 mm footprint. | |
| J1 | 2×4 header, 2.54 mm, right-angle | — no MPN | generic | generic | any | An MPN is needed for ordering |
| J4 | 2×15 socket, 2.54 mm, SMD | — no MPN | generic | generic | any SMD 2×15 socket (check the pad pattern) | An MPN is needed for ordering |

## 2. Name-brand parts (available)

| Ref | Part | LCSC | Mouser | DigiKey | Pin-compatible alternative / notes |
|---|---|---|---|---|---|
| U7 | RP2040 | ✅ C2040, 38k | ✅ SC0914(13)/(7), tens of thousands | ✅ SC0914(7), ~12k | — |
| Y1 | ABM8-272-T3 (12 MHz) | ✅ **C20625731**, 9,645 | ? | ✅ listed | The LCSC field currently holds MPN text. Enter C20625731. |
| CR1 | ECS-TXO-3225MV-100-TR (10 MHz TCXO) | ✅ C2442721, **only 202** | ? | ✅ ~4.2k | Any 3225 4-pin TCXO/XO with the same pinout (pin 1 E/D) |
| J3 | Samtec FTSH-105-01-L-DV-K | ✅ C5155080, 5,464 | ? (−DV-TR listed) | ✅ (−K-A / −K-P-TR variants in stock) | −K-P-TR = same part with a pick-and-place pad, on tape & reel |
| U4, U9, U12, U13 | MIC5219YM5-TR (ADJ) | ✅ C145689, 1,721 | ⚠️ 998-MIC5219YM5TR listed, stock unknown | ⚠️ listed; some regions show 0 / backorder | — |
| L3 | Murata DFE252012F-1R0M=P2 | ✅ C435392, 34,955 | ⚠️ listed | ⚠️ the exact F part is unclear. DFE252012**P**-1R0M=P2 is in stock (same 1008 footprint, Isat 3.2 A instead of 3.3 A). | |
| U3 | TPS22919DCKR | ✅ C2149796, 15,170 | not checked¹ | not checked¹ | |
| U8 | SN74LVC2T45DCUR | ✅ C15741, 34,325 | not checked¹ | not checked¹ | |
| U15 | SN74LVC2G07DBVR | ✅ C37708, 24,490 | not checked¹ | not checked¹ | |
| Q1 | MMBT2222A (JSMSEMI) | ✅ C916372, 169k | generic | generic | onsemi / Nexperia / Diodes MMBT2222A (SOT-23 B-E-C) |
| D2 | B5819W-TP (MCC, SOD-123) | ✅ C84354, 42k | generic | generic | any B5819W / 1N5819 in SOD-123 |

¹ High-volume TI catalog parts. Not looked up individually; both distributors normally stock them.

## 3. Passives and LEDs

LCSC stock is fine for all of them. The C-numbers for resistors and LEDs are Chinese brands that Mouser and DigiKey don't carry. Order any equivalent there (e.g. Yageo RC0402FR-07…, Panasonic ERJ-2RKF…).

| Value | Qty | LCSC (brand / MPN, stock) | Mouser / DigiKey |
|---|---|---|---|
| 100n 0402 | 30 | C1525 Samsung CL05B104KO5NNNC, 3.4M | same MPN (Samsung)² |
| 18p 0402 | 2 | C106202 Yageo CC0402JRNPO9BN180, 1.4M | same MPN (Yageo)² |
| 2u2 0402 | 36 | C107369 Samsung CL05A225KP5NSNC, 1.1M | same MPN² |
| 4u7 0402 | 5 | C368809 Samsung CL05A475KP5NRNC, 1.7M | same MPN² |
| 22u 0805 25 V | 3 | C6119899 HRE CGA0805X5R226M250MT, 522k | equivalent, e.g. Samsung CL21A226MAQNNNE |
| Resistors 0402 1 % (0R, 1R, 33R, 100R, 200R, 1k, 1.5k, 2k, 3.01k, 5.1k, 6.04k, 10k, 14.3k, 22k, 31.6k, 100k) | — | Hottech / HWA CHN / VO / GiantOhm, all in stock (lowest: 0R C5140078 with 400, 14.3k C3016059 with 600; MOQ 100) | equivalent (Yageo / Panasonic) |
| RED LED 0402 | 2 | C917184 TOGIALED, 2,280 | equivalent |
| YELLOW LED 0402 | 4 | C20608782 YONGYUTAI, 12,500 | equivalent |
| GREEN LED 0402 | 1 | C74338 Everlight 16-213/GHC-YR1S1/3T, 232k | equivalent² |

² Not looked up per part. Qty includes partly-DNP positions (e.g. C37, C73).

## 4. Schematic fields to fix

- Y1: LCSC = `C20625731` (currently holds MPN text).
- CFG_FAIL1/FPGA_RST2, buttons, CR1: remove leading/trailing spaces and the extra text from the LCSC field.
- J2/J5: C37616412 (USB4215) does not match the USB4216 footprint.
- U1: **decision needed**: A1 or A2? The value says A2, the symbol and documentation say A1, and the DNP population (R41–R44) fits A1 only if those resistors are fitted.
- IC1, U1, U10/U11, J1, J4: no LCSC number or MPN yet.

## 5. DigiKey field check (`DigiPartNumber`, 2026-12-14)

Every number was looked up on digikey.com. Wrong or missing entries:

> **Re-checked 2026-12-14 evening against the live schematic.** The rows marked "Fixed (not applied)" were written here but **never made it into the schematic**: neither the working tree nor HEAD / HEAD~1 has them. The old wrong numbers are still in the fields. ⛔ marks a row that still needs a fix.

| Ref | Entry | Problem | Fix |
|---|---|---|---|
| C70, C71, C77 (22u 0805) | 490-5858-1-ND | This is the **18 pF** 0402 cap (Murata GRM1555C1H180JA01D), the same number as C6/C7 | ✔ **Fixed in schematic** (by hand): 1276-6687-1-ND = Samsung CL21A226KQCLRNC, 6.3 V X5R ±10 %, ~18.8k in stock. 6.3 V is enough, because the rails are only +1V8/+2V5/VDD_CORE. (The earlier suggestion was 587-3239-1-ND.) |
| R11, R14, … (27× 10k) | P10KLCT-ND | **Doesn't exist** (27 parts) | ⛔ **Fixed (not applied)** → use 311-10.0KLRCT-ND (Yageo RC0402FR-0710KL, 12.5M in stock). Panasonic P10.0KLCT-ND is 0 stock until 2027-01-15. |
| R33, R49 (1.5k) | P1.5KLCT-ND | Doesn't exist | ✔ **Fixed in schematic:** P1.50KLCT-ND (ERJ-2RKF1501X) |
| R34, R57 (22k) | P22KLCT-ND | Doesn't exist | ✔ **Fixed in schematic:** P22.0KLCT-ND (ERJ-2RKF2202X) |
| R3, R8, R79, R80 (5.1k) | P5.1KLCT-ND | Doesn't exist | ✔ **Fixed in schematic:** P5.10KLCT-ND (ERJ-2RKF5101X) |
| R6, R7, … (33R) | P33LCT-ND | Doesn't exist | ✔ **Fixed in schematic:** P33.0LCT-ND (ERJ-2RKF33R0X) |
| J1 (2×4, PinHeader **male** footprint, horizontal) | S5557-ND | Sullins PPPC042LJBN-RC is a **female** right-angle socket | Decide male or female, then match the footprint or the part number |
| U14 | 296-TLV62585PDRLRCT-ND | The field actually holds the **TLV62585PDRLR**, while the value and LCSC say TPS62A02ADRL. Checked against the datasheets (SLVSEP4, SLUSEG9E): **drop-in**. Same DRL pinout (1 GND, 2 SW, 3 VIN, 4 EN, 5 FB, **6 PG**), same 0.6 V FB, and 1 µH + 22 µF is a recommended combination. Differences: 1.5 MHz instead of 2.4 MHz, 3 A instead of 2 A, auto PSM at light load. DigiKey has ~6.6k in stock. (Do **not** use TLV62585DRL without the P: pin 6 is NC.) | Make value, LCSC and DigiKey name the same part. Either set the value to TLV62585PDRLR (then LCSC needs a new C-number), or keep the TPS62A02A and wait for the backorder. |
| C47, C48, … (4u7) | 311-1734-1-ND | ✔ **OK.** Yageo CC0402MRX5R6BB475, 10 V X5R ±20 %, sold by DigiKey directly, 340,561 in stock (DigiKey page checked 2026-12-14). The earlier "Marketplace" finding was wrong. The 64 weeks is only the manufacturer's standard lead time. 10 V is enough for C63 on ISO (up to 5 V). | — |
| U2, U5 | 5369-BY25Q16AWSIG(T)-ND | ✔ **New part** (replaces ZD25WQ16C / MX25R): BYTe/Boya BY25Q16AWSIG(T). Checked against the Boya datasheet Rev 2.0: 1.65–3.6 V, so +2V5 works. "S" = SOP8 208 mil, which fits `SOIC-8_5.3x5.3mm`. **Winbond-style registers:** QE = SR2 bit 1 (S9), 35h reads SR2, and 01h takes 2 bytes (SR1+SR2). So the `boot2_w25q080` in `dirtyJtag.uf2` should boot unchanged. ~9k in stock. U5 is now **fitted** (`dnp no`), so 2 pcs. Is that intended? | — |
| U10, U11 | 706-IS66WVS4M8ALL-104NLI-ND | ✔ The part fits (checked against the ISSI datasheet Rev A2). The value and datasheet fields still say LY68S3200SLT. Only 111 in stock, and DigiKey takes no backorders. | Set the value to IS66WVS4M8ALL-104NLI and swap the datasheet |

Correct and in stock: 100n Samsung CL05B104KP5VPNC (10 V), 18p Murata, 2u2 Taiyo Yuden LMK105BJ225KV-F (10 V), all three LEDs (Würth 150040RS/VS/YS73240), Würth buttons, Same Sky DIP switch, USB4216-03-A, Samtec FTSH (SAM8799-ND), J4 Sullins NPTC152KFMS-RC (30-pin SMD socket), TUSB1106PWR, RP2040, TPS22919, MIC5219, SN74LVC2T45, SN74LVC2G07, IS66WVS4M8ALL (only 111 in stock), MX25R1635FM2IH2, ABM8-272-T3, ECS TCXO, DFE252012F, MMBT2222A (Diotec), B5819W, and the other resistors. R39/R81/R82 P1.0JCT-ND is 5 %, while the LCSC part is 1 %.

Still unchecked, because the datasheet sites block automated access: the IS66WVS4M8ALL pinout, the MX25R1635FM2IH2 body width (208 mil?) and its QE bit / boot2 compatibility, and the DS05-127 land pattern against the KingTek footprint.

## 6. Open points checked (2026-12-14)

- **U2/U5 MX25R1635FM2IH2** (Macronix datasheet Rev. 1.6):
  - **Footprint:** M2 = 8-SOP "200 mil (official 209 mil)", E1 = 5.28 mm nom., E = 7.90 mm (p. 80). It fits `SOIC-8_5.3x5.3mm`.
  - **Pinout:** CS#, SO/SIO1, WP#/SIO2, GND, SI/SIO0, SCLK, RESET#/SIO3, VCC (p. 7). Same as before. Pin 7 is RESET# here, not HOLD#; both are active low.
  - **⛔ Won't boot with the current `dirtyJtag.uf2`.** Its boot2 is the Pico SDK `boot2_w25q080`: it reads SR2 with 35h and writes `01h 00 02`. The MX25R has no 35h command, and QE is **status register bit 6** (pp. 27–32, command table p. 7). After that write QE stays 0, and 4READ (EBh) needs QE = 1 (p. 40), so boot fails. BOOTSEL/UF2 flashing itself still works.
  - **Fix:** rebuild DirtyJtag with `PICO_BOOT_STAGE2_CHOOSE_IS25LP080=1` (ISSI-style QE = SR bit 6) or `PICO_BOOT_STAGE2_CHOOSE_GENERIC_03H=1` (slow, works with any flash). Alternatively, find a flash with a Winbond-style register layout.
- **U10/U11 IS66WVS4M8ALL-104NLI:**
  - Pinout CE#, SO/SIO1, SIO2, VSS, SI/SIO0, SCLK, SIO3, VDD matches the LY68S3200. The source is second-hand: a third-party pin table, plus the fact that every serial PSRAM in KiCad's library uses this layout. The ISSI datasheet itself (issi.com) could not be read.
  - VDD 1.65–1.95 V (DigiKey).
- **U14 TPS62A02NADRLR is not a drop-in.** On the "N" variants, pin 6 is OUT (output-voltage sense) instead of PG (TI SLUSEG9E, Table 5-1). On this board, pin 6 drives PG via R85. Options: backorder the ADRLR (DigiKey, April 2027), check Mouser, or switch to TPS62A02APDDCR (SOT-23-6, LCSC C25687169 in stock), which needs a footprint change.
- **CFG_SET1 DS05-127-2-04BK-SMT:** body 6.65 × 5.4 mm, 1.27 mm pitch. The land pattern against the KingTek footprint (pad rows at ±3.81 mm) is **still unchecked**, because the Same Sky datasheet can't be fetched automatically.
- **U10/U11 IS66WVS4M8ALL-104NLI vs LY68S3200SLT** (ISSI datasheet Rev A2 compared with the Lyontek datasheet Rev 1.2): **compatible.**
  - Pinout is identical: 1 CE#, 2 SO/SIO1, 3 SIO2, 4 VSS, 5 SI/SIO0, 6 CLK, 7 SIO3, 8 VDD.
  - "N" = 8-pin SOIC 150 mil. VDD 1.65–1.95 V (ALL; **not** BLL = 3 V). Bank WC and the PSRAM VCC are both +1V8.
  - 1 KB page wrap and 150 µs power-up on both.
  - The same commands exist on both: 03h/0Bh/EBh (6 wait cycles), 02h/38h, 35h/F5h.
  - Differences: the ISSI's **tCEM (max CE# low time) is 4 µs** at 85 °C (1 µs at 105 °C) instead of 5 µs, so the PSRAM controller's burst length has to stay below that. ISSI also has 66h/99h reset, 9Fh ID and C0h burst length, and allows 03h/0Bh in QPI.
