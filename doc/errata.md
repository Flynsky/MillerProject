# Errata Rev 1 (Power, ISO7816, USB-PHY)

| ID | Beschreibung | Auswirkung | Workaround | Fix Rev 2 | Status |
|---|---|---|---|---|---|
| E-T1 | TXB0108 (U6) an der Open-Drain-Leitung ISO_IO: TXB-Typen sind für Open-Drain mit Pull-up nicht ausgelegt (One-Shot-Beschleuniger kämpft gegen Pull-up) | ATR evtl. verfälscht oder nicht lesbar | – | ggf. TXS-Typ oder diskreter MOSFET-Wandler für ISO_IO | offen, messen |
| E-T2 | Klassentabelle im Schaltplan: B (3,3 V) und C (1,8 V) scheinen vertauscht. Nachgerechnet für TLV75801 (V_FB = 0,55 V), R24 = 50k, R23 = 22k, R29 = 18,2k an EA_A7: EA_A7 = Z → 0,55·(1+50/22) = 1,80 V; EA_A7 = LOW → R29 parallel zu R23 → 0,55·(1+50/9,96) = 3,31 V | falsche Kartenspannung, wenn FPGA nach Tabelle schaltet; 3,3 V an einer reinen Class-C-Karte | im FPGA-Design invertiert ansteuern; vor Kartentest messen | Tabelle korrigieren | offen, am Board bestätigen |
| E-T3 | Kartenversorgung nicht bestückt (DNP): U16, U18, C127, C128, R23, R24, R29 | kein ISO7816-Test möglich, Netz `ISO` ohne Spannung | nachbestücken oder `ISO` extern speisen | in Rev 2 bestücken | offen |
