# Review instructions: MillerV2

This file tells the AI design review what to check in this project. Edit it freely: it is sent with every review run. The plugin adds the automated check results and the output format itself.

## Schematic

1. Automated checks: judge every ERC error and warning, grouped; which are real problems, which are harmless.
2. Sheet by sheet:
   - Power: regulator input/output voltages and feedback dividers, enable pins, decoupling per supply pin, power-on sequencing, nothing left floating.
   - Main ICs: pin usage against the datasheet / pin list, I/O bank voltages against the connected signals, configuration and clock pins.
   - Interfaces (USB, programming/debug headers, connectors): pull-ups/downs, series resistors, ESD, VBUS handling, swapped pairs.
   - General: unconnected pins without no-connect flags, labels with the same name but a different type (local vs. global), net names that differ only in spelling, missing values, wrong footprints.
3. If a previous revision is configured: what was removed or changed, and whether something needed was lost.

## PCB

1. Automated checks: judge DRC (zones refilled on a copy) and schematic parity; group real problems, name the harmless ones.
2. Unrouted nets, shorts, clearance problems, decoupling capacitors close to their pins, differential pairs, connectors on the board edge, mounting holes, silkscreen.
