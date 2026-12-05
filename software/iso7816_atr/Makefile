# Benoetigt ghdl; fuer synthesize/implement/bitstream die oss-cad-suite (yosys mit ghdl-Plugin, nextpnr-himbaechel, gmpack).
# Zwei Designs:  make simulation MODE=card   (Board ist Karte, Leser liefert CLK/RST)
#                make simulation MODE=atr    (Board ist Leser, liest eine echte Karte)
MODE        ?= card
FPGA_DEVICE  = CCGM1A1
TOP          = iso7816_$(MODE)_top
TB           = iso7816_$(MODE)_tb
CCF          = iso7816_$(MODE).ccf
SRC          = iso7816_rx.vhd iso7816_atr_top.vhd iso7816_card_top.vhd

simulation:
	ghdl -a --std=08 $(SRC) $(TB).vhd
	ghdl -e --std=08 $(TB)
	ghdl -r --std=08 $(TB) --wave=$(TB).ghw

synthesize:
	yosys -m ghdl -ql synth_log.txt -p "ghdl --std=08 $(SRC) -e $(TOP); synth_gatemate -top $(TOP) -luttree -nomx8; write_json $(TOP)_netlist.json"

implement:
	nextpnr-himbaechel --device=$(FPGA_DEVICE) --json $(TOP)_netlist.json -o ccf=$(CCF) -o out=out.txt --router router2

bitstream:
	gmpack out.txt $(TOP).bit

clean:
	rm -f *.cf *.ghw *.json out.txt *.bit synth_log.txt
