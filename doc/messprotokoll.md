# Messprotokoll Rev 1: Power, ISO7816, USB-PHY

Board: Rev 1 (MillerV1, Stand: Commit ______ laut Timo/Fynn) | Datum: ____ | Wer: Tobi
Messmittel: Multimeter ______, Scope ______, Netzteil ______ (Strombegrenzung: ____ mA)

## 1. Versorgungsschienen

Netznamen aus `hardware/MillerV1/MillerV1.kicad_sch`. Regler: 5× TPS62A02 (Buck), Power-Good-Signale PG_*.

| Rail | Soll | Ist | Ripple | PG-Signal | OK? |
|---|---|---|---|---|---|
| +5V_USB | 5,0 V | | | – | |
| +3V3 | 3,3 V | | | PG_3V3 | |
| +2V5 | 2,5 V | | | PG_2V5 | |
| +1V8 | 1,8 V | | | PG_1V8 | |
| +1V2 | 1,2 V | | | PG_1V2 | |
| VDD_CORE | ____ V | | | PG_VCore | |
| VDD_PLL | ____ V | | | – | |
| VDD_SER / VDD_SER_PLL | ____ V | | | – | |

Einschaltreihenfolge (gemessen): __________________
Soll laut GateMate-Datenblatt: __________________

## 2. ISO7816 ohne Karte

Netze: ISO_AS0..ISO_AS2 (Klassenwahl), ISO_CLK, ISO_RST, ISO_IO. Pegelwandler: TXB0108.

| Klasse | ISO_AS2..0 | Soll | Gemessen | OK? |
|---|---|---|---|---|
| A | ___ | 5 V | | |
| B | ___ | 3,3 V | | |
| C | ___ | 1,8 V | | |

ISO_CLK: ____ MHz, ISO_RST: ______, I/O-Pull-up: ____ kΩ
TXB0108 an ISO_IO: Ruhepegel ____ V, Low-Pegel ____ V, Auffälligkeiten: ____________

## 3. ISO7816 mit Testkarte

Karte: ____________ | ATR: ____________ | OK? ____

## 4. USB-PHY (TUSB1106, optional, Lead: Timo)

VCC ____ V, VIO (+1V8) ____ V, VPU(3.3) ____ V
USB_2_D+ Ruhepegel ____ V | Host erkennt: FS / LS / nichts
Sendetest (`software/usb_phy_test`): Pegel ____ V, Flankenzeit ____ ns

## 5. Auffälligkeiten → errata.md

1.
2.

## 6. Offen

- Testkarte: vorhanden?
- Laborplatz: geklärt?
- Commit des bestückten Rev-1-Boards: geklärt?
