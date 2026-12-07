# Phase 0 checkpoint (2026-12-04)
Revision: branch MergingOlimex @ 78e9b9b + uncommitted edits to all sheets/PCB (KiCad had project open). KiCad 10.0.8.
Inputs missing: DESIGN_INTENT.md, datasheets/. Prior review exists: doc/reports/MillerV2-hardware-review.{html,pdf} (cross-check only).
Candidate findings carried forward (unverified):
- R32/R34/R35, R57/R58, R67/R68, R70/R71 = "ToDo": all MIC5219 Vout undefined (ISO, +1V8, +2V5, +3V3).
- J2/J5 shield pads "0" have no PCB net (symbol SH=GND). A9/B9/A12/B12 have no pads – UNVERIFIED vs connector DS.
- ISO net driven by U3.OUT and U4.OUT (back-feed?).
- R33 and R36 (both 1.5k) from /VPU(3.3) to D+ and D- (FS device should pull up D+ only) – verify topology.
- U1 VDD_SB via R16/R18=0R (R17/R19 200R), U1 GND balls U14/U16/V14/V16 via R41-44=0R.
- VDD_CORE divider ≈1.20 V (R53 1k / R54‖R61‖R64) – check vs DS1001 mode.
- U6 TXB0108 VCCA=+2V5, VCCB=ISO – VCCA≤VCCB at low ISO class?
- /CFG_FAILED label vs pin name; PCB net "{slash}CFG_FAILED" – CHECK sync.
- Single-pin labels: RCV, SUSPEND, VGA_HSync, VGA_VSync, EA_B8, Extern2, Extern14, JTAG_RST, JTAG_TRST.
- Libraries OLIMEX_*, New_Libary, LovelyLittleLibary not in project lib tables (ERC 267 lib warnings).
- Most parts have no MPN field.
Phase 5: do not touch pre-existing doc/reports/report_fynn.* LaTeX files. Output: hardware/MillerV2/reportClaude.pdf (+ review/REPORT.pdf).
