-- iso7816_card_top.vhd: MillerV1 als ISO7816-Karte (Kartenmodus). Der Leser liefert VCC, CLK und RST.
-- Laeuft komplett im Takt des Lesers (iso_clk), wie eine echte Karte; 1 ETU = 372 Takte (Default Fi/Di).
-- Nach RST high wartet die Karte ATR_DELAY Takte (Norm: 400..40000) und sendet dann ATR.
-- ISO_IO ist Open-Drain: die Karte zieht nur nach 0 oder laesst los ('Z'), der Pull-up macht die 1.
library ieee;
use ieee.std_logic_1164.all;

entity iso7816_card_top is
    generic (
        ETU       : positive := 372;
        ATR_DELAY : positive := 1000
    );
    port (
        iso_clk : in    std_logic;     -- Kartentakt vom Leser
        iso_rst : in    std_logic;     -- Reset vom Leser, low aktiv
        iso_io  : inout std_logic;     -- Open-Drain
        led     : out   std_logic      -- low = LED an = ATR komplett gesendet
    );
end entity;

architecture rtl of iso7816_card_top is
    type bytes_t is array (natural range <>) of std_logic_vector(7 downto 0);
    -- TS = 3B (direct convention), T0 = 02 (keine Interface-Bytes, 2 historische Bytes), "MV"
    constant ATR : bytes_t := (x"3B", x"02", x"4D", x"56");

    type state_t is (WAIT_RST, DELAY, SEND, DONE);
    signal state   : state_t := WAIT_RST;
    signal rst_s   : std_logic_vector(1 downto 0) := "11";  -- Synchronisierer fuer RST; "11", damit kein Schein-Reset nach Konfiguration
    signal cnt     : natural range 0 to ATR_DELAY := 0;      -- ATR_DELAY >= ETU, deckt auch ETU-Zaehler ab
    signal byte_i  : natural range 0 to ATR'length - 1 := 0;
    signal bit_i   : natural range 0 to 11 := 0;             -- 0 Start, 1-8 Daten, 9 Paritaet, 10-11 Guard
    signal pull_lo : std_logic := '0';
    signal sent    : std_logic := '0';

    function even_par(b : std_logic_vector(7 downto 0)) return std_logic is
        variable p : std_logic := '0';
    begin
        for i in b'range loop p := p xor b(i); end loop;
        return p;
    end function;
begin
    process (iso_clk)
        variable b : std_logic;
    begin
        if rising_edge(iso_clk) then
            rst_s <= rst_s(0) & iso_rst;
            if rst_s(1) = '0' then                  -- Reset aktiv (auch Warm-Reset waehrend des ATR)
                state   <= DELAY;
                cnt     <= 0;
                pull_lo <= '0';
            else
                case state is
                    when WAIT_RST =>                -- nach Konfiguration erst einen Reset des Lesers abwarten
                        null;
                    when DELAY =>
                        if cnt = ATR_DELAY - 1 then
                            cnt <= 0; byte_i <= 0; bit_i <= 0; state <= SEND;
                        else
                            cnt <= cnt + 1;
                        end if;
                    when SEND =>
                        case bit_i is
                            when 0      => b := '0';
                            when 1 to 8 => b := ATR(byte_i)(bit_i - 1);
                            when 9      => b := even_par(ATR(byte_i));
                            when others => b := '1';
                        end case;
                        pull_lo <= not b;
                        if cnt = ETU - 1 then
                            cnt <= 0;
                            if bit_i = 11 then
                                bit_i <= 0;
                                if byte_i = ATR'length - 1 then
                                    state <= DONE;
                                else
                                    byte_i <= byte_i + 1;
                                end if;
                            else
                                bit_i <= bit_i + 1;
                            end if;
                        else
                            cnt <= cnt + 1;
                        end if;
                    when DONE =>
                        pull_lo <= '0';
                        sent    <= '1';
                end case;
                -- shortcut: Error Signal des Lesers (Paritaetsfehler) wird ignoriert, kein Wiederholen; reicht fuer den ATR-Test.
            end if;
        end if;
    end process;

    iso_io <= '0' when pull_lo = '1' else 'Z';
    led    <= not sent;                -- FPGA_LED ist low-aktiv (Kathode am FPGA-Pin, R25)
end architecture;
