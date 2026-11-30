# Messprotokoll Rev 1: Power, ISO7816, USB-PHY

Board: Rev 1 (MillerV1, Stand: Commit ______ laut Timo/Fynn) | Datum: ____ | Wer: Tobi
Messmittel: Multimeter ______, Scope ______, Netzteil ______ (Strombegrenzung: ____ mA)

Sollwerte aus `hardware/MillerV1/MillerV1.kicad_sch`.

## 1. Versorgungsschienen

5× TPS62A02 (Buck), Vout = 0,6 V · (1 + Ra/Rb).

| Rail | Regler | Ra / Rb | Soll | Ist | Ripple | PG-Signal | OK? |
|---|---|---|---|---|---|---|---|
| +5V_USB | – (USB) | – | 5,0 V | | | – | |
| VDD_CORE | U15 | Jumper VDD_CORE_SET1 (MJ6) | 1,00 V (1-2 zu, Default) | | | PG_VCore | |
| +2V5 | U11 | 3,32k / 1,05k | 2,50 V | | | PG_2V5 | |
| +3V3 | U12 | 4,7k / 1,05k | 3,29 V | | | PG_3V3 | |
| +1V8 | U13 | 20k / 10k | 1,80 V | | | PG_1V8 | |
| +1V2 | U14 | 10k / 10k | 1,20 V | | | PG_1V2 | |
| VDD_PLL | aus VDD_CORE über R5 4,7 Ω | – | = VDD_CORE | | | – | |
| VDD_SER_PLL | aus VDD_CORE über Ferrit L1 | – | = VDD_CORE | | | – | |
| VDD_SER | aus VDD_CORE über Ferrit L2 | – | = VDD_CORE | | | – | |

VDD_CORE-Jumper: beide offen = 0,90 V (Low Power), 1-2 zu = 1,00 V (Economy), 2-3 zu = 1,10 V (Speed).
Achtung: Bei 0,90 V läuft SerDes nicht (VDD_SER min. 0,95 V laut Schaltplan-Notiz).
Erlaubt laut CCGM1A1: VDD_CORE 0,85–1,15 V, VDD_SER / VDD_SER_PLL 0,95–1,15 V.

Jumper-Stellung beim Messen: ________

Einschaltreihenfolge (Soll, PG-Kaskade laut Schaltplan): VDD_CORE → +2V5 → +3V3 → +1V8 → +1V2
Einschaltreihenfolge (gemessen): __________________

## 2. ISO7816 ohne Karte

**Wichtig:** Die Kartenversorgung ist in Rev 1 **nicht bestückt** (DNP): U16 (TLV75801-LDO), U18 (SiP32432-Lastschalter),
C127, C128, R23, R24, R29. Ohne Nachbestückung liegt auf dem Netz `ISO` keine Spannung, also auch kein Vccb am TXB0108 (U6).
Vor dem Test klären: nachbestücken oder `ISO` extern aus dem Labornetzteil speisen (mit Strombegrenzung).

Kartenstecker: J2 (2×4-Stiftleiste). Pegelwandler U6 TXB0108: Vcca = +2V5 (FPGA-Seite), Vccb = ISO (Karten-Seite), OE fest an +2V5.
Signale: ISO_RST, ISO_CLK, ISO_IO, ISO_AS0..2 (AS = anwendungsspezifische Kartenkontakte, keine Klassenwahl).

Klassenwahl über FPGA-Pins EA_B7 und EA_A7 (Tabelle aus dem Schaltplan):

| Klasse | EA_B7 | EA_A7 | Soll an ISO | Gemessen | OK? |
|---|---|---|---|---|---|
| A | LOW | – | 5 V (+5V_USB durchgeschaltet über U18) | | |
| B | HIGH | Z | 3,3 V | | |
| C | HIGH | LOW | 1,8 V | | |

Achtung: Nachgerechnet sind B und C in der Tabelle vertauscht (siehe errata.md, E-T2). Gemessene Spannung zählt.

ISO_CLK: ____ MHz, ISO_RST: ______
TXB0108 an ISO_IO: Ruhepegel ____ V, Low-Pegel ____ V, Auffälligkeiten: ____________

## 3. ISO7816 mit Testkarte

Karte: ____________ | ATR: ____________ | OK? ____
ATR mitlesen mit `software/iso7816_atr` (Byte-Ausgabe) oder Scope.

## 4. USB-PHY (TUSB1106, optional, Lead: Timo)

VCC ____ V, VIO (+1V8) ____ V, VPU(3.3) ____ V
USB_2_D+ Ruhepegel ____ V | Host erkennt: FS / LS / nichts
Sendetest (`software/usb_phy_test`): Pegel ____ V, Flankenzeit ____ ns

## 5. Auffälligkeiten → errata.md

1.
2.

## 6. Offen

- Kartenversorgung: nachbestücken oder extern speisen?
- Testkarte: vorhanden?
- Laborplatz: geklärt?
- Commit des bestückten Rev-1-Boards: geklärt?
