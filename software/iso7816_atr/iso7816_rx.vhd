-- iso7816_rx.vhd: Empfaenger fuer ISO/IEC 7816-3 Zeichen (Start, 8 Daten LSB zuerst, gerade Paritaet).
-- Dekodiert immer in "direct convention". Bei inverse convention erscheint TS als x"03".
-- ETU_CLKS = Systemtakte pro ETU (Default-ETU = 372 Kartentakte).
library ieee;
use ieee.std_logic_1164.all;

entity iso7816_rx is
    generic (ETU_CLKS : positive := 1488);   -- 10 MHz Systemtakt, Kartentakt 2,5 MHz
    port (
        clk       : in  std_logic;
        rst       : in  std_logic;           -- synchron, high aktiv
        io        : in  std_logic;           -- ISO_IO, nur lesen (Open-Drain-Leitung)
        data      : out std_logic_vector(7 downto 0);
        valid     : out std_logic;           -- 1 Takt Puls pro Zeichen
        parity_ok : out std_logic            -- gerade Paritaet ueber 8 Daten + Paritaetsbit
    );
end entity;

architecture rtl of iso7816_rx is
    type state_t is (IDLE, START, BITS, STOP);
    signal state  : state_t := IDLE;
    signal io_s   : std_logic_vector(2 downto 0) := "111";  -- Synchronisierer + Flankenerkennung
    signal cnt    : natural range 0 to ETU_CLKS := 0;
    signal bitn   : natural range 0 to 8 := 0;
    signal shreg  : std_logic_vector(8 downto 0) := (others => '0');
begin
    process (clk)
        variable par : std_logic;
    begin
        if rising_edge(clk) then
            io_s  <= io_s(1 downto 0) & io;
            valid <= '0';
            if rst = '1' then
                state <= IDLE;
            else
                case state is
                    when IDLE =>
                        -- fallende Flanke = Startbit (Flanke, nicht Pegel: ein Paritaetsbit 0 darf keinen Start ausloesen)
                        if io_s(2) = '1' and io_s(1) = '0' then
                            cnt   <= ETU_CLKS / 2;
                            state <= START;
                        end if;
                    when START =>                       -- Bitmitte des Startbits pruefen
                        if cnt = 0 then
                            if io_s(1) = '0' then
                                cnt <= ETU_CLKS - 1; bitn <= 0; state <= BITS;
                            else
                                state <= IDLE;          -- Stoerimpuls
                            end if;
                        else
                            cnt <= cnt - 1;
                        end if;
                    when BITS =>                        -- 8 Daten + Paritaet in Bitmitte abtasten
                        if cnt = 0 then
                            shreg <= io_s(1) & shreg(8 downto 1);
                            cnt   <= ETU_CLKS - 1;
                            if bitn = 8 then
                                state <= STOP;
                            else
                                bitn <= bitn + 1;
                            end if;
                        else
                            cnt <= cnt - 1;
                        end if;
                    when STOP =>                        -- Zeichen ausgeben, auf Ruhepegel warten
                        par := '0';
                        for i in 0 to 8 loop
                            par := par xor shreg(i);
                        end loop;
                        data      <= shreg(7 downto 0);
                        parity_ok <= not par;
                        valid     <= '1';
                        state     <= IDLE;
                end case;
                -- shortcut: Karte zieht bei Paritaetsfehler I/O ab 10,5 ETU low (Error Signal); hier wird das nicht behandelt, nur fuer den ATR-Test.
            end if;
        end if;
    end process;
end architecture;
