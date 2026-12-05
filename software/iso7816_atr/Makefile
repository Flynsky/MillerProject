# Benoetigt ghdl; fuer synthesize/implement/bitstream die oss-cad-suite (yosys mit ghdl-Plugin, nextpnr-himbaechel, gmpack).
# Drei Designs:  make simulation MODE=card   (Board ist Karte, Leser liefert CLK/RST)
#                make simulation MODE=atr    (Board ist Leser, liest eine echte Karte)
#                make simulation MODE=diag   (Kartenmodus + Statuszeile ueber die RP2040-UART, 115200 8N1)
# Windows-Build der oss-cad-suite hat kein GHDL-Plugin: dort 'make synth_win' (ghdl --synth -> Verilog -> yosys).
MODE        ?= card
FPGA_DEVICE  = CCGM1A1
TOP          = iso7816_$(MODE)_top
TB           = iso7816_$(MODE)_tb
CCF          = iso7816_$(MODE).ccf
SRC          = iso7816_rx.vhd uart_tx.vhd iso7816_atr_top.vhd iso7816_card_top.vhd iso7816_diag_top.vhd

simulation:
	ghdl -a --std=08 $(SRC) $(TB).vhd
	ghdl -e --std=08 $(TB)
	ghdl -r --std=08 $(TB) --wave=$(TB).ghw

synthesize:
	yosys -m ghdl -ql synth_log.txt -p "ghdl --std=08 $(SRC) -e $(TOP); synth_gatemate -top $(TOP) -luttree -nomx8; write_json $(TOP)_netlist.json"

synth_win:
	ghdl -a --std=08 $(SRC)
	ghdl --synth --std=08 --out=verilog $(TOP) > $(TOP).v
	yosys -ql synth_log.txt -p "read_verilog $(TOP).v; synth_gatemate -top $(TOP) -luttree -nomx8; write_json $(TOP)_netlist.json"

implement:
	nextpnr-himbaechel --device=$(FPGA_DEVICE) --json $(TOP)_netlist.json -o ccf=$(CCF) -o out=out.txt --router router2

bitstream:
	gmpack out.txt $(TOP).bit

flash:
	openFPGALoader -c dirtyJtag $(TOP).bit

clean:
	rm -f *.cf *.ghw *.json out.txt synth_log.txt $(TOP).v
