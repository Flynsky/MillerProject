# Design improvement context: MillerV2

<!-- Drafted by Claude from Chats in _review_inputs/context_sources/chats.md (a408f07a ISO/review session, ba9d0a56), README.md, software/LAB_GUIDE.md (password not copied), doc/reports/report_fynn.tex, hardware/MillerV2/review/{DESIGN_INTENT.md,memory.md,REPORT.md}, snapshot schematic title block and _review_inputs/bom.csv.; check and edit. -->

## The product and its future
- Second revision of a university prototype: a GateMate FPGA smart-card board derived from the Olimex GateMateA1-EVB Rev C. V1 was built and hand-assembled.
- Next step (next semester): full USB device enumeration in gateware, plus bring-up of USB and ISO. Prototype, not production (guess).

## Volumes and cost
- V1: 3 boards plus spares (+15 % passives, +1 IC of each type). BOM had 79 unique lines and about 800 parts for 3 boards.
- U1 (CCGM1A2, about $51 at DigiKey) is likely the biggest cost (guess). The designer prefers overkill decoupling over cost and the USB limit.

## Manufacturing
- V1: AISLER 4-layer PCB (chosen as a local supplier), hand placement with a stencil and hotplate reflow; 0402 parts and BGA-324. V2: LCSC numbers added for JLCPCB assembly where JLC has the part, FPGA consigned.
- Sourcing: DigiKey is the only large distributor with the GateMate (Mouser doesn't have it). The V1 BOM was consolidated on DigiKey, using cut tape instead of Digi-Reel.

## Test, bring-up and programming
- Bring-up plan in stages: power smoke test (multimeter), clock + JTAG (`openFPGALoader --detect` → idcode 0x20000001), USB PHY, then ISO test patterns before real cards.
- Programmed through the on-board RP2040 DirtyJTAG (UF2 firmware) on J5, into FPGA SRAM or SPI flash (U5 is DNP on V2).

## Pain points so far
- V1: the 10 MHz oscillator was missing from the DigiKey order, so the FPGA had no clock, and a second fault was never identified. Hotplate reflow left solder bridges that needed rework.
- V1: the RP2040 boot flash failed (its replacement too). V2 review: MIC5219 divider mix-ups and LCSC part vs footprint mismatches (U14, J2/J5).

## Firmware and reuse
- Open toolchain: Yosys → nextpnr-himbaechel → gmpack → openFPGALoader. RIGSoC Ibex SoC and a VHDL USB SIE test. The `.ccf` files must follow any pin changes.
- Reused designs: Olimex EVB (power, RP2040 DirtyJTAG, PSRAM) and the lowRISC Sonata TUSB1106 circuit. Team wishes: one PMIC with several bucks and fewer capacitor values.

## Fixed constraints
- GateMate FPGA (European, open toolchain) is the purpose of the project. USB-C ports and ISO 7816 classes A/B/C stay.
- Designer decisions: no diode on J2 VBUS (back-feed accepted), and generous VBUS decoupling above the USB 10 µF limit is accepted.
