# DESIGN_INTENT (DRAFT by reviewer — not confirmed by designer)

Sources: README.md (ToDo Redesign), software/LAB_GUIDE.md, software/*/.ccf, doc/reports/MillerV2-hardware-review.html (prior review; goals section only),
Olimex GateMateA1-EVB Rev C (references/). Every item marked **ASSUMED** must be confirmed by the designer; findings that depend on it are reported as CHECK.

## Board function
- Lab/scientific board around Cologne Chip GateMate (CCGM1A1, FBGA-324), derived from Olimex GateMateA1-EVB Rev C and Miller V1.
- Runs a RISC-V Ibex SoC (RIGSoC). Adds: TUSB1106 USB FS PHY on a second USB-C (device mode, ref: lowRISC Sonata),
  ISO 7816 smart-card interface (FPGA pins via SN74LVC2T45 (RST/CLK) and SN74LVC2G07 (open-drain I/O) to header J1, card VCC switched; classes A/B/C per schematic note — since 2026-12-06; FPGA bank EA (all ISO signals) on +1V8 since 18:19), 2× LY68S3200 PSRAM.
- Prior-review goal statement (ASSUMED still valid): one PCB should accept A1, A2 and A4 GateMate dies (same FBGA-324), easy to solder/manufacture/understand.
- Environment: indoor lab, consumer-grade, 0–40 °C, bench ESD exposure only on USB connectors and headers. (ASSUMED)

## Power
- Input: USB-C VBUS 5 V (USB 2.0 port, ≤500 mA default / ≤900 mA... no PD). Two ports: J5 = RP2040 DirtyJTAG programmer port (VBUS via SS12 D2), J2 = TUSB1106 device port. Reverse polarity not possible (USB-C). (ASSUMED)
- Rails (ASSUMED from net names):
  - VDD_CORE: TPS62A02A buck (U14); GateMate core. Intended mode **ASSUMED: "normal" mode per DS1001** (designer to confirm 1.0/1.1/1.2 V).
  - +2V5: MIC5219 (U12) — FPGA VDDIO banks incl. config bank, RP2040 IOVDD, oscillator, flash, LEDs.
  - +1V8: MIC5219 (U9) — PSRAM (LY68S3200 1.8 V part) and its FPGA bank.
  - +3V3: MIC5219 (U13) — TUSB1106 VCC/VREG, RP2040 USB_VDD / VREG_VIN.
  - ISO: card VCC, either TPS22919 (U3, switch = 5 V class A) or MIC5219 (U4, adjustable class B 3 V / class C 1.8 V via isoV2 divider switching). **ASSUMED: only one source enabled at a time, controlled by FPGA isoV0/isoV1/isoV2.**
- Load currents: not specified. ASSUMED FPGA core ≤ 500 mA, +2V5 ≤ 300 mA, +1V8 ≤ 100 mA, +3V3 ≤ 100 mA, ISO ≤ 60 mA (ISO 7816 class A max).

## Connectors (mating side ASSUMED)
- J2 USB-C (USB4216 family?), device-mode USB FS via TUSB1106; UFP → CC 5.1 kΩ pull-downs.
- J5 USB-C, RP2040 DirtyJTAG + CDC UART; UFP.
- J3 2×5 1.27 mm (FTSH-105) JTAG: ASSUMED ARM 10-pin Cortex debug pinout for external JTAG to the FPGA.
- J1 2×4 2.54 mm horizontal header: ISO 7816 card socket cable (VCC, RST, CLK, IO, GND, AUX). Pinout of the other side: UNKNOWN.
- J4 2×15 2.54 mm socket: user I/O / extension (Extern*). Other side: UNKNOWN.

## FPGA / MCU
- FPGA configured by RP2040 (DirtyJTAG firmware, `openFPGALoader -c dirtyJtag`) via JTAG and/or SPI; config flash U5 DNP. UART: RP2040 CDC ↔ FPGA T9/R9 (per LAB_GUIDE for V1).
- RP2040 boots from ZD25WQ16C QSPI flash; BOOTSEL button RP-BOOT1.
- Pin constraints: software/usb_phy_test/usb_phy_test.ccf (V1 routing: TUSB1106 on WB bank K1/K4/K3/J3/J4/H1/L3/L4/L1).

## Deliberate deviations (don't flag)
- ISO7816 label case-mismatch (from prior review "Excluded").
- Leftover unused FPGA pins NC.

## Assembly variants / DNP
- U5 (FPGA config SPI flash) DNP.
- Die variants A1/A2/A4 via 0 Ω options (R16–R19, R40–R44) — ASSUMED.

## Specific concerns
- README ToDo: TUSB1106 redesign, extra USB-C device port, ISO7816 header + level shifting, remove unused Olimex parts.
