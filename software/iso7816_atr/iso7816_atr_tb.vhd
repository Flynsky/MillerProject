-- iso7816_atr_tb.vhd: selbstpruefende Testbench. Erfolg = "TB PASSED" am Ende, sonst bricht ein assert ab.
-- DUT d: direct convention (TS 3B), DUT i: inverse convention (TS 3F). Ein zweiter iso7816_rx liest mit.
library ieee;
use ieee.std_logic_1164.all;

entity iso7816_atr_tb is
end entity;

architecture sim of iso7816_atr_tb is
    constant CLK_DIV : positive := 4;
    constant T_CLK   : time := 100 ns;                 -- 10 MHz
    constant ETU     : time := 372 * CLK_DIV * T_CLK;  -- 148,8 us

    signal clk                 : std_logic := '0';
    signal done                : boolean := false;
    signal rst_d, rst_i        : std_logic;
    signal io_d, io_i          : std_logic := '1';
    signal led_d, led_i        : std_logic;
    signal mon_data            : std_logic_vector(7 downto 0);
    signal mon_valid, mon_par  : std_logic;

    function even_par(b : std_logic_vector(7 downto 0)) return std_logic is
        variable p : std_logic := '0';
    begin
        for i in b'range loop p := p xor b(i); end loop;
        return p;
    end function;

    -- direct convention: Start, Daten LSB zuerst, Paritaet, 2 ETU Guard Time
    procedure send_direct(signal io : out std_logic; b : std_logic_vector(7 downto 0); bad_par : boolean := false) is
    begin
        io <= '0'; wait for ETU;
        for i in 0 to 7 loop io <= b(i); wait for ETU; end loop;
        if bad_par then io <= not even_par(b); else io <= even_par(b); end if;
        wait for ETU;
        io <= '1'; wait for 2 * ETU;
    end procedure;

    -- inverse convention: Pegel invertiert, MSB zuerst
    procedure send_inverse(signal io : out std_logic; b : std_logic_vector(7 downto 0)) is
    begin
        io <= '0'; wait for ETU;
        for i in 7 downto 0 loop io <= not b(i); wait for ETU; end loop;
        io <= not even_par(b); wait for ETU;
        io <= '1'; wait for 2 * ETU;
    end procedure;
begin
    clk <= not clk after T_CLK / 2 when not done;

    dut_d : entity work.iso7816_atr_top
        generic map (CLK_DIV => CLK_DIV, RST_LOW_CLKS => 10)
        port map (clk10 => clk, iso_clk => open, iso_rst => rst_d, iso_io => io_d, led => led_d);

    dut_i : entity work.iso7816_atr_top
        generic map (CLK_DIV => CLK_DIV, RST_LOW_CLKS => 10)
        port map (clk10 => clk, iso_clk => open, iso_rst => rst_i, iso_io => io_i, led => led_i);

    mon : entity work.iso7816_rx
        generic map (ETU_CLKS => 372 * CLK_DIV)
        port map (clk => clk, rst => '0', io => io_d, data => mon_data, valid => mon_valid, parity_ok => mon_par);

    card_d : process
    begin
        wait until rst_d = '1';
        assert led_d = '1' report "LED vor dem ATR an (low-aktiv)" severity failure;
        wait for 3 * ETU;
        send_direct(io_d, x"3B");
        send_direct(io_d, x"03");               -- Paritaetsbit 0: darf keinen Fehlstart ausloesen
        send_direct(io_d, x"95");
        send_direct(io_d, x"18", bad_par => true);
        wait;
    end process;

    card_i : process
    begin
        wait until rst_i = '1';
        wait for 3 * ETU;
        send_inverse(io_i, x"3F");
        wait;
    end process;

    check : process
        type bytes_t is array (natural range <>) of std_logic_vector(7 downto 0);
        constant EXP     : bytes_t := (x"3B", x"03", x"95", x"18");
        constant EXP_PAR : std_logic_vector(0 to 3) := "1110";
    begin
        for n in EXP'range loop
            wait until rising_edge(clk) and mon_valid = '1';
            assert mon_data = EXP(n)
                report "Byte " & integer'image(n) & " falsch" severity failure;
            assert mon_par = EXP_PAR(n)
                report "Paritaet Byte " & integer'image(n) & " falsch" severity failure;
        end loop;
        wait for 3 * ETU;
        assert mon_valid = '0' report "zusaetzliches Zeichen empfangen" severity failure;
        assert led_d = '0' report "LED direct convention aus (low-aktiv)" severity failure;
        assert led_i = '0' report "LED inverse convention aus (low-aktiv)" severity failure;
        report "TB PASSED";
        done <= true;
        wait;
    end process;
end architecture;
