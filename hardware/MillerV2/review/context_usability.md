# Usability context: MillerV2

<!-- Drafted by Claude from Chats in _review_inputs/context_sources/chats.md (a408f07a ISO/review session, ba9d0a56), README.md, software/LAB_GUIDE.md (password not copied), doc/reports/report_fynn.tex, hardware/MillerV2/review/{DESIGN_INTENT.md,memory.md,REPORT.md}, snapshot schematic title block and _review_inputs/bom.csv.; check and edit. -->

## The product
- GateMate FPGA board (U1 CCGM1A2) that runs a RISC-V Ibex SoC as a smart-card platform, with an ISO 7816 interface, a USB FS device port (TUSB1106 on J2) and an on-board RP2040 DirtyJTAG programmer (J5).
- Users load bitstreams with `openFPGALoader -c dirtyJtag`, use the UART on /dev/ttyACM0 (115200 baud) and connect smart cards to the ISO header J1.

## The users
- University student team of 4 (HM course "Projekt GateMate SS26"), engineers in training working on HW, HDL and the Ibex port; work continues next semester.
- Few boards that the team shares: V1 was 3 prototypes, and one board sits in a 24/7 remote lab. V2 quantity unknown (guess: similar).

## How and where it is used
- Lab bench or desk. One board is used remotely in a Docker lab container (web IDE/SSH, `flash-fpga` with a flock so two people can't flash at once).
- Powered from USB-C (J5 debug port and/or J2 device port, both feed +5V). Designer: both ports will realistically be plugged into the same laptop.

## Enclosure and mechanics
- Bare board with 4 mounting holes (guess: no case). J2/J5 USB-C are on the left edge, the 2×4 right-angle ISO header J1 on the bottom edge.
- Reference designators are hidden on the silkscreen. The goal was to make it look nicer ("bissl hübscher"), so there is an HM logo and uniform labels.

## What users plug in, press and look at
- Plug in: 2× USB-C, a smart card via a cable to J1 (the pinout on the cable side is unknown), J4 2×15 expansion socket, J3 1.27 mm JTAG. Press: FPGA reset, FPGA user button, RP2040 BOOTSEL, CFG DIP switch.
- Look at: power LEDs, CFG_FAIL (red), CFG_DONE/JTAG/FPGA LEDs. V1 lessons: only one 5 V LED wanted, plus an LED showing that the last rail in the power cascade is up.

## Known complaints and wishes
- V1: the RP2040 kept staying in boot mode after flashing because its flash failed, and the Winbond replacement also died later. There was no FPGA clock (oscillator missing from the order).
- V2: the PC can show "USB device not recognized" on J2 until the FPGA is configured (SOFTCON floats). The designer accepts this.

## Fixed constraints
- ISO 7816 / ETSI TS 102 221 card classes A/B/C (5/3/1.8 V) with the designer's own card-VCC switching. Writer/master mode is the focus; reader/slave is nice to have.
- USB-C connectors. Must stay compatible with openFPGALoader dirtyJtag and the existing `.ccf` pin assignments (TUSB1106 in bank WB as on V1).
