# Errata Rev 1 (Power, ISO7816, USB-PHY)

| ID | Beschreibung | Auswirkung | Workaround | Fix Rev 2 | Status |
|---|---|---|---|---|---|
| E-T1 | TXB0108 an der Open-Drain-Leitung ISO_IO mit externem Pull-up: TXB-Typen sind dafür nicht ausgelegt (One-Shot gegen Pull-up) | ATR evtl. verfälscht oder nicht lesbar | – | ggf. TXS-Typ oder diskreter MOSFET-Wandler | offen, messen |
