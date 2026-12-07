import os,re,glob,collections,sys
STRICT="--strict" in sys.argv
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
comp=''.join(open(f).read() for f in glob.glob(f'{R}/components/*.md'))
missing=collections.defaultdict(list); refs_missing=[]
for pf in sorted(glob.glob(f'{R}/pins/*.md')):
    ref=os.path.basename(pf)[:-3]
    if ref not in comp: refs_missing.append(ref); continue
    for l in open(pf):
        c=[x.strip() for x in l.split('|')]
        if len(c)<5 or c[1] in ('Pin','---') : continue
        pin=c[1]; net=c[4].strip('`')
        # a pin is covered if pin id appears in a table row with a status keyword, or the net is mentioned
        pat=re.compile(r'^\|\s*(%s\.)?%s\s*\|.*\b(OK|ERROR|WARNING|CHECK|NOTE|UNVERIFIED|NC)\b'%(re.escape(ref),re.escape(pin)),re.M)
        if not pat.search(comp) and (STRICT or net not in comp): missing[ref].append(pin)
print('refs with no component review:',refs_missing)
for r,l in missing.items(): print(r,len(l),l[:30])
