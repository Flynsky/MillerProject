-- iso7816_card_tb.vhd: selbstpruefende Testbench fuer den Kartenmodus. Erfolg = "TB PASSED".
-- Modell eines Lesers: 3,57 MHz Takt, RST, Pull-up auf I/O. Ein iso7816_rx im Lesertakt liest den ATR mit.
-- Geprueft: Bytes + Paritaet, ATR-Start 400..40000 Takte nach RST, kein Senden ohne Reset, nie aktiv '1' treiben,
-- Warm-Reset liefert den ATR erneut.
library ieee;
use ieee.std_logic_1164.all;

entity iso7816_card_tb is
end entity;

architecture sim of iso7816_card_tb is
    constant T_CLK : time := 280 ns;               -- ca. 3,57 MHz
    type bytes_t is array (natural range <>) of std_logic_vector(7 downto 0);
    constant EXP   : bytes_t := (x"3B", x"02", x"4D", x"56");

    signal clk       : std_logic := '0';
    signal done      : boolean := false;
    signal rst       : std_logic := '0';
    signal io        : std_logic;
    signal io_x      : std_logic;
    signal led       : std_logic;
    signal mon_data  : std_logic_vector(7 downto 0);
    signal mon_valid : std_logic;
    signal mon_par   : std_logic;
    signal clk_count : natural := 0;
begin
    clk <= not clk after T_CLK / 2 when not done;
    io  <= 'H';                                    -- Pull-up im Leser
    io_x <= to_x01(io);
    process (clk) begin
        if rising_edge(clk) then clk_count <= clk_count + 1; end if;
    end process;

    dut : entity work.iso7816_card_top
        port map (iso_clk => clk, iso_rst => rst, iso_io => io, led => led);

    mon : entity work.iso7816_rx
        generic map (ETU_CLKS => 372)
        port map (clk => clk, rst => '0', io => io_x, data => mon_data, valid => mon_valid, parity_ok => mon_par);

    -- Open-Drain: die Leitung darf nie hart '1' sein
    assert io /= '1' report "Karte treibt I/O aktiv auf 1" severity failure;

    reader : process
        variable t_rst : natural;
    begin
        -- RST bleibt zunaechst high wie nach dem Konfigurieren: ohne Reset darf nichts kommen
        rst <= '1';
        wait for 3000 * T_CLK;
        assert io_x = '1' and mon_valid = '0' report "ATR ohne Reset gesendet" severity failure;

        for run in 1 to 2 loop                      -- Kalt-Reset, dann Warm-Reset
            rst <= '0';
            wait for 500 * T_CLK;
            wait until rising_edge(clk);
            rst   <= '1';
            t_rst := clk_count;
            wait until falling_edge(io_x);
            assert clk_count - t_rst >= 400 and clk_count - t_rst <= 40000
                report "ATR-Start ausserhalb 400..40000 Takte" severity failure;
            for n in EXP'range loop
                wait until rising_edge(clk) and mon_valid = '1';
                assert mon_data = EXP(n) report "Lauf " & integer'image(run) & ", Byte " & integer'image(n) & " falsch" severity failure;
                assert mon_par = '1' report "Paritaet falsch" severity failure;
            end loop;
            wait for 5 * 372 * T_CLK;
            assert led = '0' report "LED nach ATR aus (low-aktiv)" severity failure;
            assert io_x = '1' report "I/O nach ATR nicht losgelassen" severity failure;
        end loop;
        report "TB PASSED";
        done <= true;
        wait;
    end process;
end architecture;
