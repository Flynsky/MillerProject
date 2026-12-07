# Phase 3 — consolidated ERROR/WARNING claims to verify (deduplicated by the lead reviewer)

Each claim is stated neutrally. Verifiers: try to DISPROVE it from the netlist (scripts/q.py) and the primary datasheet. Do NOT read review/components/ or review/system/ (those are the producers' reasoning).

## Group V1 — power-up / reset / enables
- **E1** (ERROR) MIC5219 feedback dividers R57/R58 (U9 → +1V8), R67/R68 (U12 → +2V5), R70/R71 (U13 → +3V3), R34/R35/R32 (U4 → ISO) all have value "ToDo" → every LDO output voltage is undefined. Producers' proposed values (MIC5219 Eq 4-14: Vout = 1.242·(R2/R1+1), R1 = OUT→ADJ): R57/R58 = 100k/45.3k (1.805 V); R67/R68 = 100k/102k (2.509 V); R70/R71 = 100k/169k (3.341 V). Verify the equation orientation and these numbers.
- **E2** (ERROR) R76 (10k) connects PG_Core (U9.EN, U12.EN, pulled up by R84 100k to +5V via U14 PG) to ~{RST_FPGA} (U1.T15 RST_N, U7.26 RP2040 RUN, button FPGA_RST1 via 1k, LED FPGA_RST2). Claims: (a) pressing FPGA_RST1 pulls PG_Core to ≈0.5 V, inside MIC5219 EN undefined band (0.4–2.0 V) → +2V5/+1V8 may switch off; (b) at power-up the ~{RST_FPGA} loads are powered from +2V5 (which U12 itself creates) so PG_Core may be held below 2.0 V and +2V5 may never start; (c) with nothing pressed, ~{RST_FPGA} is pulled toward 5 V and idles ≈3 V, above GateMate VIN max (VDDIO+0.4 V) and RP2040 RUN abs max (IOVDD+0.5 V); R78 (10k pull-up of ~{RST_FPGA} to +2V5) is DNP. Olimex reference has a diode (1N5819) at this position.
- **W3** (WARNING) R84 100k pull-up on PG_Core cannot guarantee MIC5219 VEN,H ≥ 2.0 V with two EN inputs at worst-case EN input current.
- **W4** (WARNING) U13 EN fed through R69 (100k) with C79: at worst-case EN current and +5V from J5 via D2 the EN voltage may fall below 2.0 V.

## Group V2 — FPGA power
- **E3** (ERROR) R41–R44 (0 Ω from FPGA balls U14/U16/V14/V16 to GND) are all DNP. For the CCGM1A1 (A1) die these balls (at least U16) are GND per DS1001 → floating ground balls on the A1 build.
- **W8** (WARNING) VDD_CORE divider (U14 TPS62A02A, R53 1k top, R54 2k + R61 3.01k bottom, R64 6.04k DNP) gives 1.099 V; with 5 % resistors spread 1.036–1.169 V (outside DS1001 speed-mode window); fitting R64 too gives ≈1.2 V ≈ abs max.
- **W9** (WARNING) VDD_CORE total output capacitance ≈102 µF exceeds the TPS62A02A characterized range (10–47 µF).
- **W10** (WARNING) POR_EN (ball U1) unconnected → internal POR disabled; DS1001 then requires a clean RST_N rising edge after supplies are stable, which the circuit does not guarantee.

## Group V3 — USB
- **E4** (ERROR) J2 port via TUSB1106 (IC1): 1.5k pull-up R36 is fitted from VPU to D− (J2.A7/B7), R33 (to D+) is DNP → host detects low-speed; gateware (software/usb_phy_test/usb_phy_test_top.vhd) runs full-speed.
- **W1** (WARNING) TUSB1106 control inputs (~OE pin 3, SOFTCON pin 2, SUSPND 7, SPEED 10, VPO 13, VMO 14) have no external pull resistors; FPGA WB-bank pins are high-Z until configured → PHY may drive D± or attach while FPGA is unconfigured.
- **W2** (WARNING) J2 VBUS (A4/B4) tied directly to +5V; J5 VBUS reaches +5V via D2. Powered from J5, the board drives 5 V−Vf onto J2 VBUS (back-feeding the J2 host); two hosts can back-feed through D2 direction only partly.
- **W5** (WARNING) +5V bulk capacitance ≈40.9 µF > USB 2.0 10 µF attach limit; also inrush when MIC5219s enable (no soft-start).
- **W13** (WARNING) J2 and J5 USB-C shell pads are numbered "0" in the PCB footprint and have no net → shells unconnected; symbol pin SH = GND has no pad.

## Group V4 — ISO 7816 path
- **E5** (ERROR) U6 TXB0108: VCCA = +2V5, VCCB = ISO (switchable 5 V via U3 or LDO U4 ~3 V / 1.8 V). TXB0108 requires VCCA ≤ VCCB → violated when ISO = 1.8 V (class C, mentioned in a schematic note).
- **E6** (ERROR) The ISO 7816 card I/O line (J1 ISO_IO ↔ U6 B-side ↔ FPGA iso_IO) is open-drain bidirectional; TXB0108 is for push-pull and only tolerates pull-ups ≥50 kΩ; there is no pull-up on the line at all.
- **W11** (WARNING) TXB0108 OE tied directly to +2V5 although VCCB (ISO) is switched during operation; datasheet recommends OE low during power-up/down of either rail.
- **W12** (WARNING) ISO rail has two sources (U3 TPS22919 OUT and U4 MIC5219 OUT, both on net ISO) enabled by independent FPGA pins isoV0/isoV1 with no hardware interlock and no discharge path.

## Group V5 — RP2040 / programmer
- **E7** (ERROR) RP2040 GPIO0..4 connect to FPGA SA-bank Ibex JTAG nets and to header J3; the stock dirtyJtag.uf2 firmware configures GPIO0 and GPIO4 as UART TX push-pull outputs → contention with any external probe on J3 and UART traffic toggles Ibex TMS/RESET.
- **W18** (WARNING) R10 (100 Ω) ties RP2040 RUN (U7.26) to ~{RST_FPGA}: FPGA reset resets the programmer; RP2040 GPIO20 (net JTAG_RST, firmware's FPGA-reset pin in Olimex design) is unconnected; no RP2040 reset button.
- **W19** (WARNING) RP2040 USB series resistors R6/R7 are 33 Ω; RP2040 datasheet/hardware guide specify 27 Ω.
- **W20** (WARNING) Y1 ABM8-272-T3 (12 MHz, CL = ? pF) with load caps and 100 Ω series R taken from Olimex; effective load mismatch.
- **W21** (WARNING) RP2040 missing per-pin decoupling on USB_VDD (U7.48), ADC_AVDD (U7.43), second DVDD (U7.23/50).

## Group V6 — BOM / caps / misc
- **W6** (WARNING) MIC5219 needs ≥ 22 µF output capacitance for Vout < 3 V? (verify the datasheet's actual requirement); +1V8 has ≈9.7 µF; all output caps are MLCC though datasheet asks for ESR ≈ 1 Ω.
- **W7** (WARNING) U12 (+2V5) thermal: (5 − 2.5) V × I_load in SOT-23-5 (θJA from datasheet) limits load to ~150–190 mA at 40 °C; +2V5 feeds all FPGA IO banks, RP2040, flash, oscillator, LEDs.
- **W14** (WARNING) D2: value/datasheet field "SS12" (Vishay, SMA/DO-214AC only) vs footprint SOD-123 and LCSC C84354.
- **W15** (WARNING) U2 value "ZD25WQ16C" lacks package code; footprint SOIC-8 5.3×5.3 mm (208 mil).
- **W17** (WARNING) Green LEDs CFG_DONE1 / FPGA_LED1 at +2V5 through 2k resistors: with green Vf (2.0–3.0 V) current 0–0.25 mA → may not light.
- **W22** (WARNING) No MPN on most parts, no capacitor voltage ratings in the BOM.
- **W23** (WARNING) Project fp-lib-table points to nonexistent `libary/.pretty`; OLIMEX_* and LovelyLittleLibary not in repo → footprints not rebuildable from the repo (verify whether all footprints are embedded in .kicad_pcb).
