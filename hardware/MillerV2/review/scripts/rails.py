import xml.etree.ElementTree as ET, os, re, collections
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t=ET.parse(f'{R}/netlist.xml').getroot()
val={c.get('ref'):c.findtext('value') for c in t.find('components')}
dnp={c.get('ref') for c in t.find('components') if any(p.get('name')=='dnp' for p in c.findall('property'))}
nets={n.get('name'):[(x.get('ref'),x.get('pin'),x.get('pintype')) for x in n.findall('node')] for n in t.find('nets')}
p2n={(r,p):n for n,l in nets.items() for r,p,_ in l}
def other(r,p):
    q='2' if p=='1' else '1'; return p2n.get((r,q))
def rv(v):
    m=re.match(r'([\d.]+)\s*([kKmMR]?)([\d]*)',v.replace(',','.'))
    if not m: return None
    x=float(m.group(1)); s=m.group(2)
    if m.group(3): x=float(m.group(1)+'.'+m.group(3))
    return x*{'k':1e3,'K':1e3,'M':1e6,'m':1e6}.get(s,1)
out=['# Power tree (from netlist; regulator Vout from feedback divider math)\n']
def divider(fbnet,outnet):
    top=[];bot=[]
    for r,p,_ in nets[fbnet]:
        if r.startswith('R'):
            o=other(r,p)
            if o==outnet: top.append(r)
            elif o=='GND': bot.append(r)
            else: top.append(f'{r}(->{o})')
    return top,bot
regs={'U4':('MIC5219 adj',1.242,'4','5'),'U9':('MIC5219 adj',1.242,'4','5'),'U12':('MIC5219 adj',1.242,'4','5'),'U13':('MIC5219 adj',1.242,'4','5'),'U14':('TPS62A02A',0.6,'5',None)}
for u,(kind,vref,fb,outp) in regs.items():
    fbn=p2n[(u,fb)]
    outn=p2n[(u,outp)] if outp else None
    if not outn:
        # buck: output after inductor L3
        outn=other('L3','1')
    out.append(f'\n## {u} {val[u]} ({kind}, Vref={vref} V per datasheet — VERIFY in Phase 1)\n- IN: `{p2n[(u,"1" if u!="U14" else "3")]}`  EN: `{p2n[(u,"3" if u!="U14" else "4")]}`  OUT net: `{outn}`  FB net: `{fbn}`')
    rs=[(r,val[r],other(r,p)) for r,p,_ in nets[fbn] if r.startswith('R') and r not in dnp]
    dn=[r for r,p,_ in nets[fbn] if r in dnp]
    out.append('- FB resistors (fitted): '+', '.join(f'{r}={v} (other end `{o}`)' for r,v,o in rs)+(f'; DNP: {dn}' if dn else ''))
    tops=[rv(v) for r,v,o in rs if o==outn and rv(v)]; bots=[rv(v) for r,v,o in rs if o=="GND" and rv(v)]
    if tops and bots:
        def par(l): return 1/sum(1/x for x in l)
        T,B=par(tops),par(bots)
        if kind.startswith('MIC5219'):
            # MIC5219.pdf p.17 Eq 4-14 / p.18 Fig 4-7: bandgap referenced to OUT; R1 = OUT->ADJ (T), R2 = ADJ->GND (B): Vout = 1.242*(R2/R1+1)
            out.append(f'- Vout = {vref}·(R2/R1+1) = {vref}·({B:.0f}/{T:.0f}+1) = **{vref*(1+B/T):.3f} V** (MIC5219 Eq 4-14: R1 = OUT→ADJ, R2 = ADJ→GND; only resistors with direct OUT/GND ends counted)')
        else:
            out.append(f'- Vout = {vref}·(1+{T:.0f}/{B:.0f}) = **{vref*(1+T/B):.3f} V** (only resistors with direct OUT/GND ends counted; others listed above)')
    loads=collections.Counter(r for r,p,_ in nets[outn])
    out.append(f'- Loads on `{outn}` ({len(nets[outn])} pins): '+', '.join(f'{r}×{n}' if n>1 else r for r,n in sorted(loads.items())))
out.append('\n## Other power nets\n')
for n,l in sorted(nets.items()):
    if re.match(r'^(\+|/?V|ISO|isoV|PG|/?VCC|/?VDD|VBUS)',n,re.I) and len(l)>1:
        out.append(f'- `{n}` ({len(l)} pins): sources {[f"{r}.{p}" for r,p,t in l if t=="power_out"]}; ICs: {sorted({r for r,p,t in l if not re.match(r"^[RC]\d",r)})}')
open(f'{R}/rails.md','w').write('\n'.join(out)+'\n')
