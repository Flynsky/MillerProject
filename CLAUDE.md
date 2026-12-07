# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this project is

The Miller Project is a custom FPGA board based on the **Cologne Chip GateMate A1** (CCGM1A1, TFBGA-324), derived from the Olimex **GateMateA1-EVB Rev C** reference design. The board is meant to run a RISC-V **Ibex** SoC and adds a **TUSB1106 USB full-speed PHY** on a second USB-C port (device mode, reference design: lowRISC Sonata) plus an **ISO 7816** smart-card interface (FPGA pins to a pin header, possibly level shifters, card VCC switching). Team documentation (README, LAB_GUIDE, reports, comments in `.ccf` files) is in German.

Team areas (from README): Ibex port, PCB schematic + layout, USB PHY / ISO7816 / power domains, pin assignment + constraints + bring-up (the hardware/HDL link).

## Repository layout

- `hardware/MillerV1/` – first revision (KiCad, single flat schematic), already manufactured (Gerbers, BOMs, iBOM, Aisler stackup). The USB PHY was wired to former VGA pins in bank WB.
- `hardware/MillerV2/` – current redesign, work in progress on branch `MergingOlimex`. Hierarchical schematic: `MillerV2.kicad_sch` (root) → `FpgaIOs`, `FpgaMisc`, `Power`, `DirtyJtag` sheets. The README "ToDo Redesign" list describes the goals (TUSB1106 PHY, extra USB connector, ISO7816 header, remove unused Olimex parts).
- `references/` – Olimex GateMateA1-EVB Rev C KiCad project (the design MillerV2 is merged from), GateMate pin lists (`gatemate_pin_list/*.csv`, ball ↔ `IO_<bank>_<A|B><n>` mapping), and datasheets/specs (TUSB1106, USB 2.0, ETSI TS 102 221 for smart cards).
- `software/` – FPGA designs and toolchain experiments:
  - `RIGSoC/` – **git submodule** (github.com/xhandl67/RIGSoC), the Ibex SoC. It is empty until you run `git submodule update --init`.
  - `4-bit-counter/`, `sys_verilog_test/` – small SystemVerilog examples with a Makefile template for the whole flow.
  - `blinking-led-bit-source/`, `usb_phy_test/` (VHDL USB device test) – designs with `.ccf` pin constraints.
  - `jtag_programmer/dirtyJtag.uf2` – RP2040 firmware that acts as the on-board JTAG programmer.
- `doc/reports/report_fynn.tex` – LaTeX project report (assets in `doc/reports/assets/`, `ibex_bilder/`).
- `Dockerfile` – remote lab container (oss-cad-suite, RISC-V GCC, openFPGALoader, code-server). It copies `flash-fpga.sh`, `read-uart.py`, and `entrypoint.sh`, which are **not in this repo**.

## FPGA toolchain (open source, oss-cad-suite)

Flow: Yosys `synth_gatemate` → `nextpnr-himbaechel --device=CCGM1A1` → `gmpack` → `openFPGALoader -c dirtyJtag`. Simulation uses Verilator + GTKWave. Use the example Makefiles (`software/4-bit-counter/Makefile`) as the template:

```bash
make synthesize   # yosys -> <top>_netlist.json
make implement    # nextpnr-himbaechel place & route (uses --vopt allow-unconstrained)
make bitstream    # gmpack
make simulation   # verilator --binary --trace, then gtkwave wave.vcd
make flash        # openFPGALoader -c dirtyJtag (PATH_OPENFPGALOADER is hardcoded per user, so adjust it)
```

RIGSoC (from `software/LAB_GUIDE.md`): `make firmware` (RISC-V firmware → `rtl/firmware_mem_init.svh`), `make soc` (synthesis + P&R), `make flash` (loads `Impl/impl.bit`).

Board interaction: `openFPGALoader -c dirtyJtag --detect` should report idcode `0x20000001`. In the lab container, `flash-fpga [-f] <bit>` flashes SRAM (or SPI flash with `-f`) under a `flock`. The RP2040 exposes UART on `/dev/ttyACM0` (FPGA RX = T9, TX = R9), 115200 baud.

## Pin constraints (.ccf)

GateMate constraint syntax: `Pin_in|Pin_out "<net>" Loc = "IO_<bank>_<A|B><n>";` (optionally `| SCHMITT_TRIGGER=true`). The 10 MHz oscillator is on `IO_SB_A8`. The TUSB1106 signals (SOFTCON, ~OE, RCV, VP, VM, SUSPND, SPEED, VPO, VMO) are in bank WB. Their assignments are in `software/usb_phy_test/usb_phy_test.ccf` and match **MillerV1** routing. If MillerV2 pin assignments change, update the `.ccf` files to match. Use the pin list CSVs to translate between BGA ball names and `IO_*` names.

## KiCad notes

- `kicad-cli` is installed. Use it for ERC/DRC and exports instead of editing generated outputs. Example: `kicad-cli sch erc hardware/MillerV2/MillerV2.kicad_sch`, `kicad-cli pcb drc hardware/MillerV2/MillerV2.kicad_pcb`, `kicad-cli sch export pdf ...`.
- `.kicad_sch`/`.kicad_pcb` are large S-expression files. Make edits in KiCad when possible. Hand edits must keep UUIDs and the sheet hierarchy consistent. Lock files (`~*.lck`) mean KiCad currently has the project open.
- Library tables: MillerV2's `fp-lib-table`/`sym-lib-table` point to `${KIPRJMOD}/libary/...` (typo dir inherited from V1), but MillerV2 only has `Library/` (`Library/New_Library.kicad_sym`, `Library/Library.pretty`). 3D models are embedded or live in `packages3D/`.
- Design rules are in `*.kicad_dru`. The stackup is Aisler 4-layer (`stackup_aisler.pdf`).
