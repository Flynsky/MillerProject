-- iso7816_atr_top.vhd: Aktivierung einer ISO7816-Karte und Empfang des ATR auf MillerV1.
-- Ablauf nach Konfiguration: RST low, CLK an, nach RST_LOW_CLKS Kartentakten RST high, ATR empfangen.
-- LED an (Pin low), sobald das erste Byte ein gueltiges TS ist (x"3B" direct, x"03" = x"3F" inverse convention).
-- Kartenversorgung (Netz ISO) muss vorher anliegen: U16/U18 sind in Rev 1 nicht bestueckt (errata E-T3).
library ieee;
use ieee.std_logic_1164.all;

entity iso7816_atr_top is
    generic (
        CLK_DIV      : positive := 4;      -- 10 MHz / 4 = 2,5 MHz Kartentakt (erlaubt: 1-5 MHz)
        RST_LOW_CLKS : positive := 1000    -- Norm: min. 400 Kartentakte RST low nach CLK-Start
    );
    port (
        clk10    : in  std_logic;          -- 10-MHz-Oszillator (CLK0)
        iso_clk  : out std_logic;
        iso_rst  : out std_logic;
        iso_io   : in  std_logic;          -- nur Eingang: FPGA treibt die Open-Drain-Leitung nie
        led      : out std_logic           -- low = LED an = gueltiges TS empfangen
    );
end entity;

architecture rtl of iso7816_atr_top is
    signal div_cnt   : natural range 0 to CLK_DIV - 1 := 0;
    signal cclk      : std_logic := '0';
    signal rst_cnt   : natural range 0 to RST_LOW_CLKS * CLK_DIV := 0;
    signal card_rst  : std_logic := '0';
    signal rx_data   : std_logic_vector(7 downto 0);
    signal rx_valid  : std_logic;
    signal rx_par_ok : std_logic;
    signal rx_rst    : std_logic;
    signal first     : std_logic := '1';
    signal ts_ok     : std_logic := '0';
begin
    -- Kartentakt: Tastverhaeltnis 50 % bei geradem CLK_DIV
    process (clk10)
    begin
        if rising_edge(clk10) then
            if div_cnt = CLK_DIV - 1 then
                div_cnt <= 0;
            else
                div_cnt <= div_cnt + 1;
            end if;
            if div_cnt < CLK_DIV / 2 then cclk <= '0'; else cclk <= '1'; end if;
        end if;
    end process;
    iso_clk <= cclk;

    -- Reset-Ablauf: RST bleibt RST_LOW_CLKS Kartentakte low, danach dauerhaft high
    process (clk10)
    begin
        if rising_edge(clk10) then
            if rst_cnt = RST_LOW_CLKS * CLK_DIV then
                card_rst <= '1';
            else
                rst_cnt <= rst_cnt + 1;
            end if;
        end if;
    end process;
    iso_rst <= card_rst;

    rx_rst <= not card_rst;
    u_rx : entity work.iso7816_rx
        generic map (ETU_CLKS => 372 * CLK_DIV)
        port map (clk => clk10, rst => rx_rst, io => iso_io,
                  data => rx_data, valid => rx_valid, parity_ok => rx_par_ok);

    process (clk10)
    begin
        if rising_edge(clk10) then
            if rx_valid = '1' and first = '1' then
                first <= '0';
                if rx_data = x"3B" and rx_par_ok = '1' then
                    ts_ok <= '1';
                elsif rx_data = x"03" and rx_par_ok = '0' then
                    ts_ok <= '1';          -- inverse convention: auch das Paritaetsbit ist invertiert
                end if;
            end if;
        end if;
    end process;
    led <= not ts_ok;                  -- FPGA_LED ist low-aktiv (Kathode am FPGA-Pin, R25)
end architecture;
