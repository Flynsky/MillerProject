-- uart_tx.vhd: 8N1-Sender. BAUD_DIV = Systemtakte pro Bit (10 MHz / 87 = 114943 Baud, -0,2 % zu 115200).
library ieee;
use ieee.std_logic_1164.all;

entity uart_tx is
    generic (BAUD_DIV : positive := 87);
    port (
        clk   : in  std_logic;
        data  : in  std_logic_vector(7 downto 0);
        start : in  std_logic;           -- 1 Takt Puls, nur wenn busy = 0
        busy  : out std_logic;
        tx    : out std_logic
    );
end entity;

architecture rtl of uart_tx is
    signal shreg : std_logic_vector(9 downto 0) := (others => '1');
    signal cnt   : natural range 0 to BAUD_DIV - 1 := 0;
    signal bits  : natural range 0 to 10 := 0;
begin
    process (clk)
    begin
        if rising_edge(clk) then
            if bits = 0 then
                if start = '1' then
                    shreg <= '1' & data & '0';   -- Stopp, Daten (LSB zuerst), Start
                    bits  <= 10;
                    cnt   <= BAUD_DIV - 1;
                end if;
            elsif cnt = 0 then
                shreg <= '1' & shreg(9 downto 1);
                bits  <= bits - 1;
                cnt   <= BAUD_DIV - 1;
            else
                cnt <= cnt - 1;
            end if;
        end if;
    end process;
    tx   <= shreg(0);
    busy <= '1' when bits /= 0 else '0';
end architecture;
