# Benoetigt oss-cad-suite (ghdl, yosys mit ghdl-Plugin, nextpnr-himbaechel, gmpack), z. B. im Docker-Image des Repos.
FPGA_DEVICE = CCGM1A1
TOP  = iso7816_atr_top
SRC  = iso7816_rx.vhd iso7816_atr_top.vhd
TB   = iso7816_atr_tb

simulation:
	ghdl -a --std=08 $(SRC) $(TB).vhd
	ghdl -e --std=08 $(TB)
	ghdl -r --std=08 $(TB) --wave=$(TB).ghw

synthesize:
	yosys -m ghdl -ql synth_log.txt -p "ghdl --std=08 $(SRC) -e $(TOP); synth_gatemate -top $(TOP) -luttree -nomx8; write_json $(TOP)_netlist.json"

implement:
	nextpnr-himbaechel --device=$(FPGA_DEVICE) --json $(TOP)_netlist.json -o ccf=iso7816_atr.ccf -o out=out.txt --router router2

bitstream:
	gmpack out.txt $(TOP).bit

clean:
	rm -f *.cf *.ghw *.json out.txt *.bit synth_log.txt
