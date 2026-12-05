# Errata Rev 1 (Power, ISO7816, USB-PHY)

Betrifft auch Rev 2, solange dort der TXB0108 bleibt (Stand MergingOlimex 78e9b9b: ja).

| ID | Beschreibung | Auswirkung | Workaround | Fix Rev 2 | Status |
|---|---|---|---|---|---|
| E-T1 | TXB0108 (U6) an der Open-Drain-Leitung ISO_IO. TXB-Typen sind für Open-Drain mit Pull-up nicht ausgelegt (One-Shot-Beschleuniger arbeitet gegen den Pull-up). Ein Pull-up an ISO_IO ist im Schaltplan nicht zu finden; im Kartenmodus kommt er vom Leser, im Leser-Modus fehlt er | ATR evtl. verfälscht oder nicht lesbar; im Leser-Modus ohne Pull-up undefinierter Ruhepegel | Pull-up extern ergänzen (Leser-Modus) | TXS-Typ oder diskreter MOSFET-Wandler für ISO_IO, Pull-up vorsehen | offen, am Scope prüfen |
| E-T2 | Klassentabelle im Schaltplan: B (3,3 V) und C (1,8 V) scheinen vertauscht. TLV75801 (V_FB = 0,55 V), R24 = 50k, R23 = 22k, R29 = 18,2k an EA_A7: EA_A7 = Z → 0,55·(1+50/22) = 1,80 V; EA_A7 = LOW → R29 parallel zu R23 → 0,55·(1+50/9,96) = 3,31 V | falsche Kartenspannung im Leser-Modus | im FPGA-Design invertiert ansteuern | Tabelle korrigieren (Rev 2 nutzt neue Schaltung, dort prüfen) | offen, nur Leser-Modus |
| E-T3 | Kartenversorgung nicht bestückt (U16, U18, C127, C128, R23, R24, R29) | **kein Fehler:** laut Schaltplan-Notiz nur für den Leser-Modus („used as Master“). Im Kartenmodus liefert der Leser VCC | Leser-Modus: `ISO` extern an den C127-Pads speisen | – | geschlossen |
| E-T4 | TXB0108 verlangt V_CCA ≤ V_CCB. V_CCA = +2V5 (FPGA-Seite), V_CCB = Netz `ISO` (Kartenspannung) | Class C (1,8 V) liegt außerhalb der Spezifikation des TXB0108, Pegelwandlung unzuverlässig | nur Class A/B (5 V / 3 V) testen; Leserspannung vor dem Anschließen messen | V_CCA ≤ 1,8 V wählen (z. B. +1V8-Bank) oder anderen Wandler | offen, Datenblatt + Messung |
