-- iso7816_diag_top.vhd: Kartenmodus (iso7816_card_top) plus Diagnose ueber die RP2040-UART (115200 8N1).
-- Sendet jede Sekunde eine Zeile:  CLK=00000000 Hz RST=0 RES=00000000 ATR=0 IO=0
--   CLK = gemessener Lesertakt, RST = aktueller Pegel, RES = Anzahl Resets (RST 0->1) seit Konfiguration,
--   ATR = ATR mindestens einmal gesendet, IO = aktueller Pegel von ISO_IO.
-- Takt-Messung: im Lesertakt wird alle 32 Takte ein Bit umgeschaltet; dessen Flanken zaehlt der 10-MHz-Takt.
library ieee;
use ieee.std_logic_1164.all;
use ieee.numeric_std.all;

entity iso7816_diag_top is
    generic (
        GATE_CLKS : positive := 10_000_000;   -- Messfenster in 10-MHz-Takten (1 s)
        BAUD_DIV  : positive := 87
    );
    port (
        clk10   : in    std_logic;
        uart_tx : out   std_logic;
        iso_clk : in    std_logic;
        iso_rst : in    std_logic;
        iso_io  : inout std_logic;
        led     : out   std_logic             -- low-aktiv, wie iso7816_card_top
    );
end entity;

architecture rtl of iso7816_diag_top is
    constant SCALE : positive := 32 * (10_000_000 / GATE_CLKS);  -- Flanken -> Hz

    type pow_t is array (0 to 7) of unsigned(31 downto 0);
    constant POW10 : pow_t := (to_unsigned(10_000_000, 32), to_unsigned(1_000_000, 32), to_unsigned(100_000, 32),
                               to_unsigned(10_000, 32), to_unsigned(1_000, 32), to_unsigned(100, 32),
                               to_unsigned(10, 32), to_unsigned(1, 32));
    type digits_t is array (0 to 7) of unsigned(3 downto 0);

    signal card_led  : std_logic;
    signal div       : unsigned(4 downto 0) := (others => '0');   -- im Lesertakt
    signal tgl       : std_logic := '0';                          -- im Lesertakt
    signal tgl_s     : std_logic_vector(2 downto 0) := "000";
    signal rst_s     : std_logic_vector(2 downto 0) := "000";
    signal io_s      : std_logic_vector(1 downto 0) := "11";
    signal atr_s     : std_logic_vector(1 downto 0) := "00";
    signal gate      : natural range 0 to GATE_CLKS - 1 := 0;
    signal edges     : unsigned(31 downto 0) := (others => '0');
    signal resets    : unsigned(31 downto 0) := (others => '0');

    type state_t is (IDLE, CONV, SEND);
    signal state     : state_t := IDLE;
    signal val       : unsigned(31 downto 0) := (others => '0');
    signal which     : natural range 0 to 1 := 0;                 -- 0 = CLK, 1 = RES
    signal k         : natural range 0 to 7 := 0;
    signal dig       : digits_t := (others => (others => '0'));
    signal d_clk     : digits_t := (others => (others => '0'));
    signal d_res     : digits_t := (others => (others => '0'));
    signal snap_rst, snap_atr, snap_io : std_logic := '0';
    signal pos       : natural range 0 to 46 := 0;
    signal tx_data   : std_logic_vector(7 downto 0) := (others => '0');
    signal tx_start  : std_logic := '0';
    signal tx_busy   : std_logic;

    function ch(c : character) return std_logic_vector is
    begin
        return std_logic_vector(to_unsigned(character'pos(c), 8));
    end function;
    function dg(d : unsigned(3 downto 0)) return std_logic_vector is
    begin
        return std_logic_vector(to_unsigned(48, 8) + resize(d, 8));
    end function;
    function bt(b : std_logic) return std_logic_vector is
    begin
        if b = '1' then return ch('1'); else return ch('0'); end if;
    end function;
begin
    u_card : entity work.iso7816_card_top
        port map (iso_clk => iso_clk, iso_rst => iso_rst, iso_io => iso_io, led => card_led);
    led <= card_led;

    -- Lesertakt / 64 als Rechtecksignal (eine Flanke alle 32 Takte)
    process (iso_clk)
    begin
        if rising_edge(iso_clk) then
            div <= div + 1;
            if div = 31 then tgl <= not tgl; end if;
        end if;
    end process;

    process (clk10)
        variable line_char : std_logic_vector(7 downto 0);
    begin
        if rising_edge(clk10) then
            tgl_s <= tgl_s(1 downto 0) & tgl;
            rst_s <= rst_s(1 downto 0) & iso_rst;
            io_s  <= io_s(0) & to_x01(iso_io);
            atr_s <= atr_s(0) & (not card_led);
            tx_start <= '0';

            if tgl_s(2) /= tgl_s(1) then edges <= edges + 1; end if;
            if rst_s(2) = '0' and rst_s(1) = '1' then resets <= resets + 1; end if;

            if gate = GATE_CLKS - 1 then
                gate <= 0;
                edges <= (others => '0');
                if state = IDLE then                     -- shortcut: laeuft die Ausgabe noch, faellt diese Sekunde aus
                    val      <= resize(edges * SCALE, 32);
                    which    <= 0;
                    k        <= 0;
                    dig      <= (others => (others => '0'));
                    snap_rst <= rst_s(1);
                    snap_atr <= atr_s(1);
                    snap_io  <= io_s(1);
                    state    <= CONV;
                end if;
            else
                gate <= gate + 1;
            end if;

            case state is
                when IDLE => null;
                when CONV =>                             -- Dezimalwandlung durch wiederholte Subtraktion
                    if val >= POW10(k) then
                        val    <= val - POW10(k);
                        dig(k) <= dig(k) + 1;
                    elsif k /= 7 then
                        k <= k + 1;
                    elsif which = 0 then
                        d_clk <= dig;
                        dig   <= (others => (others => '0'));
                        val   <= resets;
                        which <= 1;
                        k     <= 0;
                    else
                        d_res <= dig;
                        pos   <= 0;
                        state <= SEND;
                    end if;
                when SEND =>
                    if tx_busy = '0' and tx_start = '0' then
                        case pos is
                            when 0  => line_char := ch('C');
                            when 1  => line_char := ch('L');
                            when 2  => line_char := ch('K');
                            when 3  => line_char := ch('=');
                            when 4 to 11 => line_char := dg(d_clk(pos - 4));
                            when 12 => line_char := ch(' ');
                            when 13 => line_char := ch('H');
                            when 14 => line_char := ch('z');
                            when 15 => line_char := ch(' ');
                            when 16 => line_char := ch('R');
                            when 17 => line_char := ch('S');
                            when 18 => line_char := ch('T');
                            when 19 => line_char := ch('=');
                            when 20 => line_char := bt(snap_rst);
                            when 21 => line_char := ch(' ');
                            when 22 => line_char := ch('R');
                            when 23 => line_char := ch('E');
                            when 24 => line_char := ch('S');
                            when 25 => line_char := ch('=');
                            when 26 to 33 => line_char := dg(d_res(pos - 26));
                            when 34 => line_char := ch(' ');
                            when 35 => line_char := ch('A');
                            when 36 => line_char := ch('T');
                            when 37 => line_char := ch('R');
                            when 38 => line_char := ch('=');
                            when 39 => line_char := bt(snap_atr);
                            when 40 => line_char := ch(' ');
                            when 41 => line_char := ch('I');
                            when 42 => line_char := ch('O');
                            when 43 => line_char := ch('=');
                            when 44 => line_char := bt(snap_io);
                            when 45 => line_char := x"0D";
                            when others => line_char := x"0A";
                        end case;
                        tx_data  <= line_char;
                        tx_start <= '1';
                        if pos = 46 then state <= IDLE; else pos <= pos + 1; end if;
                    end if;
            end case;
        end if;
    end process;

    u_tx : entity work.uart_tx
        generic map (BAUD_DIV => BAUD_DIV)
        port map (clk => clk10, data => tx_data, start => tx_start, busy => tx_busy, tx => uart_tx);
end architecture;
