import schemdraw, schemdraw.elements as elm
schemdraw.use('matplotlib')
out='/tmp/claude-1000/s/820781490424/scratchpad/sch/'
L=lambda a,b: elm.Line().at(a).to(b)
def nmos(drain, label=None):
    q=elm.NFet(bulk=True).right().reverse().anchor('drain').at(drain)
    if label: q.label(label, loc='right', ofst=(0.8,0), fontsize=10)
    elm.Ground().at(q.source); return q
def note(y, txt, size=10): elm.Label().at((0,y)).label(txt, fontsize=size, halign='left')

# ---------------- Fig 1: output cell ----------------
with schemdraw.Drawing(file=out+'1_output_cell.png', dpi=130, show=False) as d:
    d.config(fontsize=12)
    note(6.3,'Output cell   (5x: RST, CLK, AS0, AS1, AS2)',14)
    q=nmos((4,0),'Q  NMOS\nVth <= 1 V')
    g=q.gate
    L(g,(0.8,g[1])); elm.Dot(open=True).at((0.8,g[1])).label('FPGA pin\n2.5 V push-pull\n(inverted in RTL)',loc='left')
    elm.Dot().at((2,g[1])); elm.Resistor().at((2,g[1])).down().label('100k',loc='bottom'); elm.Ground()
    elm.Dot().at((4,0)); elm.Resistor().at((4,0)).up().label('Rpu',loc='bottom'); elm.Vdd().label('ISO  (card VCC)')
    L((4,0),(7,0)); elm.Dot(open=True).at((7,0)).label('card contact (J1)',loc='right')
    note(-5.0,'Rpu:  RST 10k   AS0-2 10k   CLK 470R  (CLK at 1-2 MHz: tr = 2.2*470R*30pF = 33 ns, sim. OK)')
    note(-5.6,'RTL 1 -> Q on -> contact LOW.   RTL 0 / FPGA unconfigured (100k) -> Q off -> contact = card VCC.')
    note(-6.2,'Card VCC off -> Rpu goes to 0 V -> every contact is automatically low (deactivation order for free).')

# ---------------- Fig 2: I/O line, single pin ----------------
with schemdraw.Drawing(file=out+'2_io_line.png', dpi=130, show=False) as d:
    d.config(fontsize=12)
    note(6.0,'Card I/O (C7):  ONE FPGA pin, bidirectional MOSFET level shifter',14)
    q=elm.NFet(bulk=True).up().flip().anchor('source').at((3.5,0))
    q.label('Q  NMOS\nVth <= 1 V\nRDS spec. @1.8 V',loc='bottom',ofst=(0,-0.2),fontsize=10)
    # gate to +1V8
    L(q.gate,(q.gate[0],3.0)); elm.Vdd().at((q.gate[0],3.0)).label('+1V8')
    # FPGA side
    L((0.8,0),(3.5,0)); elm.Dot(open=True).at((0.8,0)).label('iso_io\n(drive 0 or Z,\nalways read)',loc='left')
    elm.Dot().at((1.9,0)); elm.Resistor().at((1.9,0)).up().label('10k',loc='bottom'); elm.Vdd().label('+1V8')
    # card side
    L(q.drain,(9.5,q.drain[1])); elm.Dot(open=True).at((9.5,q.drain[1])).label('card I/O (J1.5)',loc='right')
    elm.Dot().at((7.5,q.drain[1])); elm.Resistor().at((7.5,q.drain[1])).up().label('20k',loc='bottom'); elm.Vdd().label('ISO (card VCC)')
    note(-3.0,'FPGA drives 0 -> Vgs = 1.8 V, Q on -> card line low.')
    note(-3.6,'Card drives 0 -> body diode, then Q, pull the FPGA side low -> FPGA reads 0.')
    note(-4.2,'Both release -> FPGA side 1.8 V (reads 1, Schmitt OK: > 0.67*2.5 V), card side = card VCC, Q off.')
    note(-4.8,'FPGA pin never sees more than 1.8 V in any class (sim: classes A/B/C, 1.62-5.5 V).')
    note(-5.4,'Rule: drive the pin 0 while card VCC is off (else ~1 V / 34 uA leaks onto the unpowered card I/O).')

# ---------------- Fig 3: card VCC ----------------
with schemdraw.Drawing(file=out+'3_card_vcc.png', dpi=130, show=False) as d:
    d.config(fontsize=11)
    note(8.2,'Card VCC (C1):  2-bit code -> one-hot decoder -> exactly one supply switch on (hardware interlock)',14)
    BUS=-3.0; gates={}
    def column(sx, rail, kind, cls):
        gx=sx-2.2
        if kind!='b2b':
            p=elm.PFet(bulk=True).right().reverse().anchor('source').at((sx,4.5))
            elm.Vdd().at((sx,6.3)).label(rail); L((sx,6.3),(sx,4.5))
            L(p.gate,(gx,p.gate[1])); elm.Dot().at((gx,p.gate[1]))
            elm.Resistor().at((gx,p.gate[1])).to((gx,5.6)).label('100k',loc='bottom',fontsize=9)
            L((gx,5.6),(sx,5.6)); elm.Dot().at((sx,5.6))
            L((gx,p.gate[1]),(gx,0))
            if kind=='schottky':
                elm.Schottky().at(p.drain).down().label('BAT54',loc='bottom',fontsize=9)
                L(d.here,(sx,BUS))
            else: L(p.drain,(sx,BUS))
        else:
            q1=elm.PFet(bulk=True).right().reverse().flip().anchor('drain').at((sx,4.5))
            elm.Vdd().at((sx,6.3)).label(rail); L((sx,6.3),(sx,4.5))
            q2=elm.PFet(bulk=True).right().reverse().anchor('source').at((sx,2.0))
            L(q1.source,q2.source)
            L(q1.gate,(gx,q1.gate[1])); L(q2.gate,(gx,q2.gate[1])); L((gx,q1.gate[1]),(gx,0))
            elm.Dot().at((gx,q2.gate[1]))
            elm.Dot().at((sx,2.5)); elm.Resistor().at((sx,2.5)).to((gx+0.45,2.5)).scale(0.5).label('100k',loc='top',fontsize=8)
            L((gx+0.45,2.5),(gx,2.5)); elm.Dot().at((gx,2.5))
            L(q2.drain,(sx,BUS))
            elm.Label().at((sx+0.3,2.6)).label('back-to-back:\nblocks 5 V from\nreaching +1V8',fontsize=9,halign='left')
        elm.Dot().at((gx,0))
        n=nmos((gx,0)); gates[cls]=n.gate
        elm.Dot().at((sx,BUS)); elm.Label().at((sx-0.15,BUS+0.45)).label('class '+cls,fontsize=10,halign='right')
    column(7,'+5V','plain','A  5 V')
    column(13,'+3V3','schottky','B  ~3.0 V')
    column(19,'+1V8','b2b','C  1.8 V')
    L((7,BUS),(24,BUS)); elm.Dot(open=True).at((24,BUS)).label('ISO -> J1.2',loc='right')
    elm.Dot().at((21.5,BUS)); elm.Resistor().at((21.5,BUS)).down().label('10k\nbleed',loc='top',fontsize=9); elm.Ground()
    elm.Dot().at((23.2,BUS)); elm.Capacitor().at((23.2,BUS)).down().label('100n\n+4u7',loc='bottom',fontsize=9); elm.Ground()
    ic=elm.Ic(pins=[elm.IcPin('A0',side='left'),elm.IcPin('A1',side='left'),
                    elm.IcPin('Y1',side='right'),elm.IcPin('Y2',side='right'),elm.IcPin('Y3',side='right'),elm.IcPin('Y0',side='right')],
              pinspacing=1.0, edgepadH=0.6, edgepadW=1.0, label='74HC238\nVCC = +2V5\nA2,E1,E2 = GND\nE3 = +2V5', lblsize=10).right().at((-1,-8))
    ys={p:getattr(ic,p)[1] for p in ('Y0','Y1','Y2','Y3')}
    order=sorted([('Y3','A  5 V'),('Y2','B  ~3.0 V'),('Y1','C  1.8 V')], key=lambda t:-ys[t[0]])
    for pin,cls in order:
        p=getattr(ic,pin); gt=gates[cls]; xv=gt[0]-0.6
        L(p,(xv,p[1])); L((xv,p[1]),(xv,gt[1])); L((xv,gt[1]),gt)
    L(ic.Y0,(ic.Y0[0]+0.8,ic.Y0[1])); elm.Label().at((ic.Y0[0]+0.9,ic.Y0[1])).label('off (nc)',halign='left',fontsize=9)
    for i,(pin,name) in enumerate((('A0','iso_v0'),('A1','iso_v1'))):
        p=getattr(ic,pin); x=p[0]-1.2-(4.0 if pin=='A1' else 0)
        L(p,(x-1.2,p[1])); elm.Dot(open=True).at((x-1.2,p[1])).label(name,loc='left')
        elm.Dot().at((x,p[1])); elm.Resistor().at((x,p[1])).down().scale(0.6).label('100k',loc='bottom',fontsize=9); elm.Ground()
    note(-12.8,'iso_v1 iso_v0:  00 off   01 class C   10 class B   11 class A.   Pull-downs -> off while the FPGA is unconfigured.')
    note(-13.4,'B path: +3V3 minus Schottky drop (0.15-0.35 V) = 2.95-3.15 V (spec 2.7-3.3 V); the diode also blocks 5 V back into +3V3.')
    note(-14.0,'PMOS: Vth <= 1 V, RDS(on) specified at Vgs = -1.8 V.   Change class: 00 first, wait ~150 ms (10k x 4u7 bleed, 3 tau), then the new code.')
