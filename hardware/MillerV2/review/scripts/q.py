#!/usr/bin/env python3
"""Netlist query helper.
  q.py net <NETNAME|regex>     -> every pin on matching nets, with part value/footprint
  q.py ref <REF> [REF...]      -> every pin of the part(s) with net and the other members of that net (values shown)
  q.py val <REF> [REF...]      -> value, footprint, lib, DNP, fields
"""
import sys, re, os, xml.etree.ElementTree as ET
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
t=ET.parse(f'{R}/netlist.xml').getroot()
C={}
for c in t.find('components'):
    props={p.get('name'):p.get('value') for p in c.findall('property')}
    C[c.get('ref')]=dict(value=c.findtext('value'),fp=c.findtext('footprint'),dnp='dnp' in props,
      fields={f.get('name'):(f.text or '') for f in c.iter('field') if f.text},lib=(c.find('libsource').get('part') if c.find('libsource') is not None else ''))
N={n.get('name'):[(x.get('ref'),x.get('pin'),x.get('pinfunction') or '',x.get('pintype') or '') for x in n.findall('node')] for n in t.find('nets')}
P={(r,p):n for n,l in N.items() for r,p,_,_ in l}
def d(r): c=C[r]; return f"{r}[{c['value']}{' DNP' if c['dnp'] else ''}]"
cmd=sys.argv[1]
if cmd=='net':
    pat=sys.argv[2]
    for n,l in N.items():
        if n==pat or re.fullmatch(pat,n):
            print(f"NET {n} ({len(l)} pins)")
            for r,p,f,ty in l: print(f"   {d(r)}.{p} {f} ({ty})")
elif cmd=='ref':
    for r in sys.argv[2:]:
        print(f"{d(r)} fp={C[r]['fp']}")
        for (rr,p),n in sorted(P.items()):
            if rr!=r: continue
            oth=[f"{d(a)}.{b}" for a,b,_,_ in N[n] if (a,b)!=(r,p)]
            if len(oth)>15: oth=oth[:15]+[f'…+{len(oth)-15}']
            print(f"  pin {p}: {n}  <- {', '.join(oth)}")
elif cmd=='val':
    for r in sys.argv[2:]: print(r,C[r])
