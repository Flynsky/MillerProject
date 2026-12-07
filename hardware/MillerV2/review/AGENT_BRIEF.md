# Phase 1 brief — per-component review (read fully before starting)

You are a senior hardware engineer doing a formal pre-fabrication schematic/pinout review of ONE component (or a small group)
of the MillerV2 KiCad board (GateMate FPGA board). Layout is out of scope. Quality over speed. Never guess.

Paths (all under /home/fynn/projects/MillerProject/hardware/MillerV2/review/):
- `pins/<REF>.md` — generated pin table: pin, symbol name, electrical type, net, other pins on net, PCB pad present, PCB pad net.
- `scripts/q.py` — netlist query: `python3 scripts/q.py ref <REF>...` (every pin, net, neighbours WITH VALUES and DNP),
  `python3 scripts/q.py net '<regex>'`, `python3 scripts/q.py val <REF>`. Run from the review/ dir. THE NETLIST IS GROUND TRUTH. Do not read .kicad_sch to infer connectivity.
  (You may grep the .kicad_sch only for text notes / title / field values the netlist lacks; say so if you do.)
- `rails.md` (power tree), `nets.md`, `parts.md`, `erc.md`, `pcb_parity.md`, `CHECKPOINT.md` (early candidate findings — verify, don't copy).
- `datasheets/` — primary sources (see `datasheets/SOURCES.tsv` for URL). Read with `pdftotext -layout -f N -l M file.pdf -` (find pages with `pdftotext ... | grep -n`). Cite **file + page + table/figure** for every part claim.
- `DESIGN_INTENT.md` — DRAFT intent written by the reviewer, NOT confirmed. Findings that depend on an ASSUMED item → CHECK.
- Reference design: `/home/fynn/projects/MillerProject/references/GateMateA1-EVB-Rev.C/GateMateA1-EVB_Rev_C.pdf` (Olimex schematic; useful for what the original did — not a datasheet).
- GateMate pin lists: `/home/fynn/projects/MillerProject/references/gatemate_pin_list/gatemate-ccgm1a1-pinlist.csv` (and a2).

Rules
1. Primary sources only. Every claim about a part cites datasheet file + page + table/figure. If the datasheet is missing or doesn't cover the exact package/variant, write "UNVERIFIED – datasheet needed". Do not state pinouts from memory.
2. Exact variant: match package/pin count/voltage option/suffix (e.g. MIC5219YM5 = SOT-23-5 adjustable? verify).
3. Every finding has two pieces of evidence: what the design does (ref.pin + net from netlist, with values) and what it should do (datasheet citation or calculation shown).
4. Severity: ERROR (won't work / damage), WARNING (out of spec, marginal, reliability), CHECK (depends on intent – question for designer), NOTE (improvement). No generic best-practice padding.
5. Value "ToDo" on a part = value undefined in the design; treat as such.
6. Do NOT modify any project file. Only write your output file.

Check (for every pin, one row each, none skipped):
A. Symbol ↔ datasheet ↔ footprint: pin numbers + names vs datasheet pin table for the exact package; footprint pad count/numbering incl. exposed pad; symbol pin numbers = footprint pad numbers (pins/<REF>.md "PCB pad" columns). Polarity for diodes/LEDs.
B. Power/GND on correct rail within recommended operating range; ALL supply pins connected; decoupling/bulk per datasheet (value, count, voltage rating);
   strap/boot/mode pins state at reset; enable/reset/PG polarity, pull-ups on open-drain and their rail; unused pins per datasheet (NC vs DNC);
   I/O levels vs every connected pin (VIH/VIL/VOH/VOL) on the other side's rail, abs-max incl. while unpowered (back-powering);
   required external components recalculated (dividers → Vout with tolerance, crystal load caps, LED resistors, timing RC, inductor);
   MCU/FPGA: pin function actually exists on that ball, bank voltage matches connected devices, config/boot/clock/JTAG pins.
   Errata affecting hardware if known from the datasheet.

Output: write `components/<NAME>.md` with:
1. Header: part(s), exact variant assumed, datasheet file(s) + revision + sections/pages read.
2. Full pin table: Pin | Name | Net | Status (OK/ERROR/WARNING/CHECK/NOTE) | Reason + citation. Every pin listed.
3. Findings list, each: ID (<NAME>-n), Severity, Ref.Pin, Net, Problem, Evidence-design (netlist), Evidence-spec (file p.X Table/Fig Y or calc), Fix.
4. Open questions for designer.
Final reply to the caller: ≤15 lines: counts per severity and one line per ERROR/WARNING.
