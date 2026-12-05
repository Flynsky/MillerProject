-- iso7816_diag_tb.vhd: selbstpruefende Testbench fuer die Diagnose-UART. Erfolg = "TB PASSED".
-- Messfenster 10 ms statt 1 s (GATE_CLKS = 100000). Leser: 3,2 MHz, RST erst low, dann high -> ATR.
-- Prueft Zeilenformat, gemessene Frequenz (+-1 %), RST, Reset-Zaehler, ATR-Flag und IO-Pegel.
library ieee;
use ieee.std_logic_1164.all;

entity iso7816_diag_tb is
end entity;

architecture sim of iso7816_diag_tb is
    constant T_SYS  : time := 100 ns;
    constant T_ISO  : time := 312.5 ns;           -- 3,2 MHz
    constant T_BAUD : time := 87 * T_SYS;

    signal clk10, iso_clk : std_logic := '0';
    signal done           : boolean := false;
    signal iso_run        : boolean := false;
    signal rst            : std_logic := '0';
    signal io             : std_logic;
    signal tx             : std_logic;
    signal led            : std_logic;

    function digits_to_int(s : string) return natural is
        variable v : natural := 0;
    begin
        for i in s'range loop v := v * 10 + (character'pos(s(i)) - 48); end loop;
        return v;
    end function;
begin
    clk10   <= not clk10 after T_SYS / 2 when not done;
    iso_clk <= not iso_clk after T_ISO / 2 when iso_run and not done;
    io      <= 'H';

    dut : entity work.iso7816_diag_top
        generic map (GATE_CLKS => 100_000)
        port map (clk10 => clk10, uart_tx => tx, iso_clk => iso_clk, iso_rst => rst, iso_io => io, led => led);

    process
        variable line_s : string(1 to 45);
        variable c      : std_logic_vector(7 downto 0);
        variable f      : natural;

        function to_integer(v : std_logic_vector(7 downto 0)) return natural is
            variable r : natural := 0;
        begin
            for i in 7 downto 0 loop
                r := r * 2;
                if v(i) = '1' then r := r + 1; end if;
            end loop;
            return r;
        end function;

        procedure get_line is
        begin
            for i in 1 to 47 loop
                wait until falling_edge(tx);
                wait for T_BAUD / 2;
                assert tx = '0' report "Startbit fehlt" severity failure;
                for b in 0 to 7 loop
                    wait for T_BAUD;
                    c(b) := tx;
                end loop;
                wait for T_BAUD;
                assert tx = '1' report "Stoppbit fehlt" severity failure;
                if i <= 45 then line_s(i) := character'val(to_integer(c)); end if;
                if i = 46 then assert c = x"0D" report "CR fehlt" severity failure; end if;
                if i = 47 then assert c = x"0A" report "LF fehlt" severity failure; end if;
            end loop;
            report "UART: " & line_s;
        end procedure;
    begin
        -- 1. Zeile ohne Leser: kein Takt, RST low
        get_line;
        assert line_s = "CLK=00000000 Hz RST=0 RES=00000000 ATR=0 IO=1"
            report "Zeile ohne Leser falsch" severity failure;

        -- Leser startet: Takt an, RST 500 Takte low, dann high
        iso_run <= true;
        wait for 500 * T_ISO;
        rst <= '1';
        -- ATR braucht ca. 1000 + 4*12*372 Takte = ca. 6 ms; zwei Fenster abwarten
        get_line;
        get_line;
        get_line;
        f := digits_to_int(line_s(5 to 12));
        assert f > 3_168_000 and f < 3_232_000
            report "Frequenz falsch: " & integer'image(f) severity failure;
        assert line_s(13 to 45) = " Hz RST=1 RES=00000001 ATR=1 IO=1"
            report "Status nach ATR falsch" severity failure;
        assert led = '0' report "LED nach ATR aus (low-aktiv)" severity failure;
        report "TB PASSED";
        done <= true;
        wait;
    end process;
end architecture;
