#!/usr/bin/env python3
"""Phase 0 extraction: parts.md, pins/<REF>.md, nets.md, pcb_parity.md, erc.md from kicad-cli exports + .kicad_pcb."""
import xml.etree.ElementTree as ET, json, collections, re, os, sys
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PROJ=os.path.dirname(R)
t=ET.parse(f'{R}/netlist.xml').getroot()
def fld(c,name):
    for f in c.iter('field'):
        if f.get('name')==name: return (f.text or '').strip()
    return ''
comps={}
for c in t.find('components'):
    ref=c.get('ref'); ls=c.find('libsource')
    props={p.get('name'):p.get('value') for p in c.findall('property')}
    comps[ref]=dict(ref=ref,value=(c.findtext('value') or ''),fp=(c.findtext('footprint') or ''),
        ds=(c.findtext('datasheet') or ''),lib=f"{ls.get('lib')}:{ls.get('part')}" if ls is not None else '',
        mpn=fld(c,'Manufacturer_Part_Number') or fld(c,'Mouser Part Number') or fld(c,'LCSC'),
        mfr=fld(c,'Manufacturer_Name'),desc=fld(c,'Description'),
        dnp='dnp' in props, exclbom='exclude_from_board' in props or 'exclude_from_bom' in props,
        sheet=(c.find('sheetpath').get('names') if c.find('sheetpath') is not None else ''))
# lib pin types
libpins={}
for lp in t.find('libparts'):
    key=f"{lp.get('lib')}:{lp.get('part')}"
    libpins[key]={p.get('num'):(p.get('name'),p.get('type')) for p in lp.iter('pin')}
nets={}; pin2net={}
for n in t.find('nets'):
    name=n.get('name'); nodes=[]
    for nd in n.findall('node'):
        r,p=nd.get('ref'),nd.get('pin')
        nodes.append((r,p,nd.get('pinfunction') or '',nd.get('pintype') or ''))
        pin2net[(r,p)]=name
    nets[name]=nodes
# --- PCB parse
pcb=open(f'{PROJ}/MillerV2.kicad_pcb').read()
def sexp_blocks(s,head):
    i=0;out=[]
    pat='('+head+' '
    while True:
        i=s.find(pat,i)
        if i<0:break
        d=0;j=i
        while True:
            ch=s[j]
            if ch=='"':
                j+=1
                while s[j]!='"':
                    if s[j]=='\\':j+=1
                    j+=1
            elif ch=='(':d+=1
            elif ch==')':
                d-=1
                if d==0:break
            j+=1
        out.append(s[i:j+1]);i=j+1
    return out
pcbfp={}
for fb in sexp_blocks(pcb,'footprint'):
    m=re.search(r'\(property "Reference" "([^"]*)"',fb); ref=m.group(1) if m else '?'
    lib=re.match(r'\(footprint "([^"]*)"',fb).group(1)
    pads=[]
    for pb in sexp_blocks(fb,'pad'):
        pm=re.match(r'\(pad "([^"]*)" (\S+)',pb)
        nm=re.search(r'\(net (?:\d+ )?"([^"]*)"\)',pb)
        pads.append((pm.group(1),pm.group(2),nm.group(1) if nm else ''))
    pcbfp.setdefault(ref,[]).append((lib,pads))
# --- parts.md
passive=re.compile(r'^(R|C|L|MH|FB|TP)\d')
def is_passive(r): return bool(passive.match(r))
with open(f'{R}/parts.md','w') as f:
    f.write('# Parts inventory (from netlist.xml)\n\n| Ref | Value | Lib symbol | MPN | Mfr | Footprint | DNP | Datasheet field | Sheet |\n|---|---|---|---|---|---|---|---|---|\n')
    def k(r): m=re.match(r'([A-Za-z]+)(\d*)',r); return (m.group(1),int(m.group(2) or 0))
    for r in sorted(comps,key=k):
        c=comps[r]; f.write(f"| {r} | {c['value']} | {c['lib']} | {c['mpn']} | {c['mfr']} | {c['fp']} | {'DNP' if c['dnp'] else ''} | {c['ds'] if c['ds'] not in ('','~') else '—'} | {c['sheet']} |\n")
# --- pins
for r,c in comps.items():
    if is_passive(r): continue
    lp=libpins.get(c['lib'],{})
    pads={}
    for lib,pl in pcbfp.get(r,[]):
        for num,typ,net in pl: pads.setdefault(num,[]).append(net)
    with open(f'{R}/pins/{r}.md','w') as f:
        f.write(f"# {r} — {c['value']} ({c['lib']})\n\nFootprint: `{c['fp']}`  MPN: {c['mpn']}  Datasheet: {c['ds']}\n\n| Pin | Name | Type | Net | Other pins on net | PCB pad | PCB pad net |\n|---|---|---|---|---|---|---|\n")
        def pk(x):
            m=re.match(r'([A-Z]*)(\d*)',x); return (m.group(1),int(m.group(2) or 0),x)
        for num in sorted(lp,key=pk):
            name,typ=lp[num]; net=pin2net.get((r,num),'(unconnected)')
            others=[f"{a}.{b}" for a,b,_,_ in nets.get(net,[]) if not (a==r and b==num)]
            o=', '.join(others[:12])+(f' … (+{len(others)-12})' if len(others)>12 else '')
            pn=pads.get(num)
            f.write(f"| {num} | {name} | {typ} | `{net}` | {o} | {'y' if pn else 'NO'} | {', '.join(set(pn)) if pn else ''} |\n")
        extra=[p for p in pads if p not in lp and p!='']
        if extra: f.write(f"\nPCB pads with no symbol pin: {extra} nets={[pads[p] for p in extra]}\n")
# --- nets.md
drv={'output','power_out','tri_state','bidirectional'}
with open(f'{R}/nets.md','w') as f:
    f.write('# Net analysis\n\n## Single-pin nets\n')
    for n,nd in sorted(nets.items()):
        if len(nd)==1: f.write(f"- `{n}`: {nd[0][0]}.{nd[0][1]} ({nd[0][2]}, {nd[0][3]})\n")
    f.write('\n## Nets with power_in pins but no power_out driver (often fine if a regulator symbol lacks power_out)\n')
    for n,nd in sorted(nets.items()):
        types={x[3] for x in nd}
        if 'power_in' in types and 'power_out' not in types: f.write(f"- `{n}` ({len(nd)} pins)\n")
    f.write('\n## Nets with multiple power_out / output drivers\n')
    for n,nd in sorted(nets.items()):
        po=[f"{a}.{b}({ty})" for a,b,_,ty in nd if ty in ('power_out','output')]
        if len(po)>1: f.write(f"- `{n}`: {', '.join(po)}\n")
    f.write('\n## Nets of only passive pins (no IC pin)\n')
    for n,nd in sorted(nets.items()):
        if all(is_passive(a) for a,_,_,_ in nd): f.write(f"- `{n}`: {', '.join(a+'.'+b for a,b,_,_ in nd)}\n")
    f.write('\n## All nets\n\n| Net | #pins | Pins |\n|---|---|---|\n')
    for n,nd in sorted(nets.items()):
        f.write(f"| `{n}` | {len(nd)} | {', '.join(a+'.'+b for a,b,_,_ in nd)} |\n")
# --- pcb parity
with open(f'{R}/pcb_parity.md','w') as f:
    f.write('# Schematic ↔ PCB parity\n\n')
    sref=set(comps); pref=set(pcbfp)
    f.write(f"In schematic not on PCB: {sorted(sref-pref)}\n\nOn PCB not in schematic: {sorted(pref-sref)}\n\n")
    f.write('## Footprint library mismatch\n')
    for r in sorted(sref&pref):
        for lib,_ in pcbfp[r]:
            if lib!=comps[r]['fp']: f.write(f"- {r}: sch `{comps[r]['fp']}` pcb `{lib}`\n")
    f.write('\n## Pad/net mismatches\n')
    for r in sorted(sref&pref):
        for lib,pl in pcbfp[r]:
            symp={p for (a,p) in pin2net if a==r}
            libp=set(libpins.get(comps[r]['lib'],{}))
            for num,typ,net in pl:
                if num=='' : continue
                sn=pin2net.get((r,num))
                if sn is None:
                    if net and not net.startswith('unconnected-'): f.write(f"- {r} pad {num}: PCB net `{net}`, no symbol pin/net\n")
                    elif num not in libp: f.write(f"- {r} pad {num} ({typ}): no symbol pin (PCB net `{net}`)\n")
                elif sn!=net and not (sn.startswith('unconnected-') and net.startswith('unconnected-')):
                    f.write(f"- {r} pad {num}: sch `{sn}` vs pcb `{net}`\n")
            padnums={p[0] for p in pl}
            for p in sorted(libp-padnums): f.write(f"- {r} symbol pin {p} has NO footprint pad (net `{pin2net.get((r,p))}`)\n")
# --- ERC
e=json.load(open(f'{R}/erc.json'))
with open(f'{R}/erc.md','w') as f:
    cnt=collections.Counter(); items=collections.defaultdict(list)
    for s in e['sheets']:
        for v in s['violations']:
            cnt[(v['severity'],v['type'])]+=1
            items[v['type']].append((s['path'],v['description'],'; '.join(i['description'] for i in v['items'])))
    f.write(f"# ERC summary (KiCad {e['kicad_version']})\n\n| Severity | Type | Count |\n|---|---|---|\n")
    for (sv,ty),n in cnt.most_common(): f.write(f"| {sv} | {ty} | {n} |\n")
    for ty,l in items.items():
        f.write(f"\n## {ty}\n")
        seen=collections.Counter()
        for p,d,i in l: seen[(p,d,i)]+=1
        for (p,d,i),n in seen.items(): f.write(f"- [{p}] {d}: {i}" + (f" (x{n})" if n>1 else '') + "\n")
print('done',len(comps),'comps',len(nets),'nets')
