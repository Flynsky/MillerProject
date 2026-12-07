# Power tree (from netlist; regulator Vout from feedback divider math)


## U4 MIC5219YM5 (MIC5219 adj, Vref=1.242 V per datasheet — VERIFY in Phase 1)
- IN: `+5V`  EN: `isoV1`  OUT net: `ISO`  FB net: `/FB_I`
- FB resistors (fitted): R32=14.3k (other end `isoV2`), R34=22k (other end `ISO`), R35=31.6k (other end `GND`)
- Vout = 1.242·(R2/R1+1) = 1.242·(31600/22000+1) = **3.026 V** (MIC5219 Eq 4-14: R1 = OUT→ADJ, R2 = ADJ→GND; only resistors with direct OUT/GND ends counted)
- Loads on `ISO` (9 pins): C38, C63, C76, J1, R34, R66, U3, U4, U8

## U9 MIC5219YM5 (MIC5219 adj, Vref=1.242 V per datasheet — VERIFY in Phase 1)
- IN: `+5V`  EN: `PG_Core`  OUT net: `+1V8`  FB net: `Net-(U9-ADJ)`
- FB resistors (fitted): R57=22k (other end `+1V8`), R58=10k (other end `GND`)
- Vout = 1.242·(R2/R1+1) = 1.242·(10000/22000+1) = **1.807 V** (MIC5219 Eq 4-14: R1 = OUT→ADJ, R2 = ADJ→GND; only resistors with direct OUT/GND ends counted)
- Loads on `+1V8` (18 pins): C34, C35, C68, C69, C70, C83, J4, R48, R57, U1×5, U10, U11, U15, U9

## U12 MIC5219YM5 (MIC5219 adj, Vref=1.242 V per datasheet — VERIFY in Phase 1)
- IN: `+5V`  EN: `PG_Core`  OUT net: `+2V5`  FB net: `Net-(U12-ADJ)`
- FB resistors (fitted): R67=10k (other end `+2V5`), R68=10k (other end `GND`)
- Vout = 1.242·(R2/R1+1) = 1.242·(10000/10000+1) = **2.484 V** (MIC5219 Eq 4-14: R1 = OUT→ADJ, R2 = ADJ→GND; only resistors with direct OUT/GND ends counted)
- Loads on `+2V5` (104 pins): C2, C24, C25, C26, C27, C28, C29, C30, C31, C32, C37, C39, C5, C51, C62, C66, C67, C74, C77, C8, C85, C86, C87, C88, C89, C90, CFG_FAIL1, CFG_SET1×4, CR1×2, FPGA_LED1, FPGA_RST2, IC1, J3, J4, R11, R14, R16, R18, R21, R22, R24, R25, R27, R28, R30, R47, R49, R55, R67, R78, U1×39, U12, U2, U5, U7×6, U8×2

## U13 MIC5219YM5 (MIC5219 adj, Vref=1.242 V per datasheet — VERIFY in Phase 1)
- IN: `+5V`  EN: `Net-(U13-EN)`  OUT net: `+3V3`  FB net: `Net-(U13-ADJ)`
- FB resistors (fitted): R70=6.04k (other end `+3V3`), R71=10k (other end `GND`)
- Vout = 1.242·(R2/R1+1) = 1.242·(10000/6040+1) = **3.298 V** (MIC5219 Eq 4-14: R1 = OUT→ADJ, R2 = ADJ→GND; only resistors with direct OUT/GND ends counted)
- Loads on `+3V3` (10 pins): C45, C80, C82, IC1×2, R70, U13, U7×3

## U14 TPS62A02ADRL (TPS62A02A, Vref=0.6 V per datasheet — VERIFY in Phase 1)
- IN: `+5V`  EN: `+5V`  OUT net: `VDD_CORE`  FB net: `Net-(U14-FB)`
- FB resistors (fitted): R53=1k (other end `VDD_CORE`), R54=2k (other end `GND`), R61=3.01k (other end `GND`); DNP: ['R64']
- Vout = 0.6·(1+1000/1202) = **1.099 V** (only resistors with direct OUT/GND ends counted; others listed above)
- Loads on `VDD_CORE` (51 pins): C40, C41, C42, C43, C44, C46, C50, C52, C53, C54, C55, C56, C57, C58, C59, C60, C61, C71, L3, R39, R53, R81, R82, U1×28

## Other power nets

- `+1V8` (18 pins): sources ['U9.5']; ICs: ['J4', 'U1', 'U10', 'U11', 'U15', 'U9']
- `+2V5` (104 pins): sources ['U12.5']; ICs: ['CFG_FAIL1', 'CFG_SET1', 'CR1', 'FPGA_LED1', 'FPGA_RST2', 'IC1', 'J3', 'J4', 'U1', 'U12', 'U2', 'U5', 'U7', 'U8']
- `+3V3` (10 pins): sources ['U13.5']; ICs: ['IC1', 'U13', 'U7']
- `+5V` (23 pins): sources []; ICs: ['D2', 'J2', 'PWR_LED1', 'PWR_LED2', 'U12', 'U13', 'U14', 'U3', 'U4', 'U9']
- `/VPU(3.3)` (3 pins): sources []; ICs: ['IC1']
- `ISO` (9 pins): sources ['U3.6', 'U4.5']; ICs: ['J1', 'U3', 'U4', 'U8']
- `PG_Core` (5 pins): sources []; ICs: ['U12', 'U9']
- `VDD_CORE` (51 pins): sources []; ICs: ['L3', 'U1']
- `isoV0` (3 pins): sources []; ICs: ['U1', 'U3']
- `isoV1` (3 pins): sources []; ICs: ['U1', 'U4']
- `isoV2` (2 pins): sources []; ICs: ['U1']
- `iso_AS1` (2 pins): sources []; ICs: ['U1']
- `iso_ASO` (2 pins): sources []; ICs: ['U1']
- `iso_IO_rx` (3 pins): sources []; ICs: ['U1', 'U15']
- `iso_IO_tx` (3 pins): sources []; ICs: ['U1', 'U15']
- `iso_clk` (2 pins): sources []; ICs: ['U1', 'U8']
- `iso_rst` (3 pins): sources []; ICs: ['U1', 'U8']
