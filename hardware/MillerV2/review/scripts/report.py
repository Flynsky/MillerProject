#!/usr/bin/env python3
"""Generate REPORT.md and REPORT.tex from report.json (single source of truth).
report.json: {meta:{project,revision,date,kicad,verdict,verdict_reason}, summary:[str], top_risks:[str],
 findings:[{id,sev,refpin,net,problem,evidence,fix,verdict}], questions:[{id,q}], coverage:{parts:[[ref,part,ds,status]], datasheets:[[file,url,rev]], unverified:[str], notes:[str]},
 refuted:[{id,claim,reason}], erc:[[sev,type,count]], erc_notes:[str]}
"""
import json, sys, os, re
R=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
d=json.load(open(f'{R}/report.json'))
SEV=['ERROR','WARNING','CHECK','NOTE']
F=sorted(d['findings'],key=lambda f:(SEV.index(f['sev']),f['id']))
cnt={s:sum(1 for f in F if f['sev']==s) for s in SEV}
m=d['meta']
# ---------------- Markdown
def mdc(s): return s.replace('|','\\|').replace('\n','<br>')
EW=[f for f in F if f['sev'] in ('ERROR','WARNING')]
c=d['coverage']
L=[f"# {m['project']} — Schematic & Pinout Review\n",
   f"{m['revision']} · {m['date']} · KiCad {m['kicad']}\n",
   f"**Ready to order: {m['verdict']}** — {m['verdict_reason']}\n",
   "Findings: "+", ".join(f"{cnt[s]} {s.lower()}{'s' if cnt[s]!=1 else ''}" for s in SEV)+"\n",
   "**Top risks**\n"]+[f"{i+1}. {t}" for i,t in enumerate(d['top_risks'])]+[""]
L+=["## 1. Errors and warnings\n"]+([] if cnt['ERROR'] else ["No errors.\n"])
for f in EW:
    L+=[f"### {f['id']} {f['sev']} — {f['refpin']} ({f['net']})\n",f"{f['problem']}\n",f"**Fix:** {f['fix']}  ",f"*Evidence:* {f['evidence']} *({f['verdict']})*\n"]
L+=["## 2. Checks and notes (summary)\n"]
for topic,items in d['minor']:
    L+=[f"**{topic}**\n"]+[f"- **{i}** {t}" for i,t in items]+[""]
L+=["## 3. Appendix\n","### Method and scope\n"]+[f"- {s}" for s in d['summary']]+[""]
L+=["### Parts reviewed\n","| Ref | Part | Datasheet | Status |","|---|---|---|---|"]+[f"| {' | '.join(mdc(x) for x in p)} |" for p in c['parts']]
L+=["","### Datasheets used\n","| File | Source | Revision |","|---|---|---|"]+[f"| {' | '.join(mdc(x) for x in p)} |" for p in c['datasheets']]
L+=["","### Unverified\n"]+[f"- {u}" for u in c['unverified']+c.get('notes',[])]+[""]
L+=["### Refuted findings\n"]+[f"- **{r['id']}** {r['claim']} — {r['reason']}" for r in d['refuted']]+[""]
L+=["### ERC summary\n","| Severity | Type | Count |","|---|---|---|"]+[f"| {a} | {b} | {c_} |" for a,b,c_ in d['erc']]+[""]+[f"- {n}" for n in d['erc_notes']]
L+=["","### Full detail of checks and notes\n","| ID | Severity | Ref.Pin | Net | Problem | Evidence | Fix |","|---|---|---|---|---|---|---|"]
for f in F:
    if f['sev'] in ('CHECK','NOTE'): L.append("| "+" | ".join(mdc(f[k]) for k in ['id','sev','refpin','net','problem','evidence','fix'])+" |")
L+=["","## 4. Changes since the previous review\n","| ID | Was | How resolved |","|---|---|---|"]+[f"| {mdc(r['id'])} | {mdc(r['claim'])} | {mdc(r['how'])} |" for r in d.get('resolved',[])]
open(f'{R}/REPORT.md','w').write('\n'.join(L)+'\n')
# ---------------- LaTeX
def esc(s):
    s=str(s)
    out=[];i=0
    # KiCad overbar ~{X}
    parts=re.split(r'(~\{[^}]*\}|`[^`]*`|\*\*[^*]+\*\*)',s)
    def raw(t):
        rep={'\\':r'\textbackslash{}','&':r'\&','%':r'\%','$':r'\$','#':r'\#','_':r'\_','{':r'\{','}':r'\}','~':r'\textasciitilde{}','^':r'\textasciicircum{}','<':r'\textless{}','>':r'\textgreater{}','|':r'\textbar{}'}
        t=''.join(rep.get(ch,ch) for ch in t)
        t=t.replace('Ω',r'\ensuremath{\Omega}').replace('µ',r'\ensuremath{\mu}').replace('μ',r'\ensuremath{\mu}').replace('≤',r'\ensuremath{\le}').replace('≥',r'\ensuremath{\ge}').replace('→',r'\ensuremath{\rightarrow}').replace('←',r'\ensuremath{\leftarrow}').replace('±',r'\ensuremath{\pm}').replace('×',r'\ensuremath{\times}').replace('≈',r'\ensuremath{\approx}').replace('·',r'\ensuremath{\cdot}').replace('−','-').replace('–','--').replace('—','---').replace('‖',r'\ensuremath{\parallel}').replace('°',r'\ensuremath{^\circ}').replace('“','``').replace('”',"''").replace('’',"'").replace('…',r'\ldots{}').replace('Δ',r'\ensuremath{\Delta}').replace('θ',r'\ensuremath{\theta}').replace('≫',r'\ensuremath{\gg}').replace('≪',r'\ensuremath{\ll}')
        return t
    def brk(t):  # break opportunities for long tokens (no visible change)
        t=t.replace(',',r',\allowbreak{}').replace('/',r'/\allowbreak{}').replace(r'\_',r'\_\allowbreak{}')
        t=re.sub(r'([a-z])([A-Z])',r'\1\\allowbreak{}\2',t)
        return t
    def ov(t):  # inside overline text
        return raw(t)
    for p in parts:
        if p.startswith('~{') and p.endswith('}'): out.append(r'\ensuremath{\overline{\mbox{'+ov(p[2:-1])+'}}}')
        elif p.startswith('`') and p.endswith('`') and len(p)>1:
            inner=p[1:-1]
            sub=re.split(r'(~\{[^}]*\})',inner)
            out.append(r'\texttt{'+''.join((r'\ensuremath{\overline{\mbox{'+raw(x[2:-1])+'}}}') if x.startswith('~{') else brk(raw(x)).replace('.',r'.\allowbreak{}') for x in sub)+'}')
        elif p.startswith('**') and p.endswith('**'): out.append(r'\textbf{'+raw(p[2:-2])+'}')
        else: out.append(brk(raw(p)))
    return ''.join(out)
def tt(s): return esc('`'+s+'`') if s and '`' not in s else esc(s)
col={'ERROR':'sevE','WARNING':'sevW','CHECK':'sevC','NOTE':'sevN'}
def badge(s): return r'\colorbox{'+col[s]+r'}{\textcolor{white}{\scriptsize\bfseries '+s+'}}'
def lbl(i): return 'f:'+re.sub(r'[^A-Za-z0-9]','',i)
ok=not m['verdict'].lower().startswith('no')
T=[r"""\documentclass[a4paper,9pt]{extarticle}
\usepackage{fontspec}
\setmainfont{DejaVu Sans}[Scale=0.95]
\setmonofont{DejaVu Sans Mono}[Scale=0.85]
\usepackage[margin=13mm,top=15mm,headsep=4mm]{geometry}
\usepackage{longtable,array,booktabs,xcolor,colortbl,multicol}
\usepackage[hidelinks,colorlinks=true,linkcolor=blue!50!black,urlcolor=blue!50!black]{hyperref}
\usepackage{fancyhdr,titlesec,enumitem}
\usepackage[most]{tcolorbox}
\definecolor{sevE}{HTML}{C62828}\definecolor{sevW}{HTML}{E67E00}\definecolor{sevC}{HTML}{1565C0}\definecolor{sevN}{HTML}{757575}
\setlength{\emergencystretch}{3em}\tolerance=2000
\setlength{\parindent}{0pt}\setlength{\parskip}{2pt}
\setlength{\columnsep}{6mm}
\pagestyle{fancy}\fancyhf{}\lhead{\scriptsize """+esc(m['project'])+r""" schematic \& pinout review}\rhead{\scriptsize\thepage}\renewcommand{\headrulewidth}{0.3pt}
\titleformat{\section}{\large\bfseries}{\thesection}{0.6em}{}\titlespacing*{\section}{0pt}{8pt}{4pt}
\titleformat{\subsection}{\normalsize\bfseries}{\thesubsection}{0.5em}{}\titlespacing*{\subsection}{0pt}{6pt}{2pt}
\setlist{nosep,leftmargin=*}
\newcolumntype{P}[1]{>{\raggedright\arraybackslash}p{#1}}
\begin{document}
{\LARGE\bfseries """+esc(m['project'])+r""" --- Schematic \& Pinout Review\par}\vspace{1mm}
{\small """+esc(m['revision'])+r""" \textbar{} """+esc(m['date'])+r""" \textbar{} KiCad """+esc(m['kicad'])+r"""\par}\vspace{2mm}
\begin{tcolorbox}[colback="""+('green!6' if ok else 'red!6')+r""",colframe="""+('green!50!black' if ok else 'sevE')+r""",boxrule=0.6pt,arc=1mm,left=2mm,right=2mm,top=1mm,bottom=1mm]
{\large\bfseries Ready to order: \textcolor{"""+('green!40!black' if ok else 'sevE')+r"""}{"""+esc(m['verdict'].upper())+r"""}}\par\vspace{1mm}
"""+esc(m['verdict_reason'])+r"""\par\vspace{1mm}
"""+r' \quad '.join(badge(s)+f' {cnt[s]}' for s in SEV)+r"""
\end{tcolorbox}
\textbf{Top risks}
\begin{enumerate}
"""]
for t in d['top_risks']:
    t2=esc(t)
    for f in F:
        if f['sev'] in ('ERROR','WARNING') and re.search(r'\b'+re.escape(f['id'])+r'\b',t): t2=t2.replace(esc(f['id']),r'\hyperlink{'+lbl(f['id'])+'}{'+esc(f['id'])+'}')
    T.append(r'\item '+t2+'\n')
T.append(r"""\end{enumerate}
{\small\textbf{Contents:} 1~\hyperref[s:ew]{Errors and warnings} \textbar{} 2~\hyperref[s:min]{Checks and notes} \textbar{} 3~\hyperref[s:app]{Appendix (method, coverage, datasheets, ERC)} \textbar{} 4~\hyperref[s:chg]{Changes since the previous review}\par}
\section{Errors and warnings}\label{s:ew}
"""+('' if cnt['ERROR'] else r'{\small No errors.}\par'+'\n')+r"""\begin{multicols}{2}
""")
EW=[f for f in F if f['sev'] in ('ERROR','WARNING')]
for f in EW:
    T.append(r'\hypertarget{'+lbl(f['id'])+'}{}'+r'\begin{tcolorbox}[enhanced jigsaw,breakable,colback=white,colframe='+col[f['sev']]+r',boxrule=0.5pt,leftrule=2.5pt,arc=0.5mm,left=1.5mm,right=1.5mm,top=0.8mm,bottom=0.8mm,before skip=1mm,after skip=2mm]'+'\n'
             +badge(f['sev'])+r' \textbf{'+esc(f['id'])+r'} \quad{\footnotesize '+tt(f['refpin'])+r' \textbar{} '+tt(f['net'])+'}\\par\\vspace{0.5mm}\n'
             +r'{\small '+esc(f['problem'])+'}\\par\\vspace{0.5mm}\n'
             +r'{\small\textbf{Fix:} '+esc(f['fix'])+'}\\par\n'
             +r'{\scriptsize\color{black!60} '+esc(f['evidence'])+' ('+esc(f['verdict'])+')}\n\\end{tcolorbox}\n')
T.append(r"""\end{multicols}
\section{Checks and notes}\label{s:min}
{\footnotesize Items that need a designer decision (\textcolor{sevC}{\textbf{C}}) or are notes (\textcolor{sevN}{\textbf{N}}); related items are merged. Full text of each item is in \texttt{review/REPORT.md}.\par}
\begin{multicols}{2}\footnotesize
""")
def idc(ids):
    out=[]
    for x in [y.strip() for y in ids.split(',')]:
        cc='sevC' if x.startswith('C-') else ('sevN' if x.startswith('N-') else 'black')
        out.append(r'\textcolor{'+cc+r'}{\textbf{'+esc(x)+'}}')
    return ', '.join(out)
for topic,items in d['minor']:
    T.append(r'\textbf{'+esc(topic)+r'}'+'\n'+r'\begin{itemize}[topsep=1pt,itemsep=1pt]'+'\n'+''.join(r'\item '+idc(i)+': '+esc(t)+'\n' for i,t in items)+r'\end{itemize}\vspace{2pt}'+'\n')
T.append(r"""\end{multicols}
\section{Appendix}\label{s:app}
\begin{multicols}{2}\scriptsize
\textbf{Method and scope}
\begin{itemize}
"""+''.join(r'\item '+esc(s)+'\n' for s in d['summary'])+r"""\end{itemize}
\textbf{Unverified}
\begin{itemize}
"""+''.join(r'\item '+esc(u)+'\n' for u in c['unverified']+c.get('notes',[]))+r"""\end{itemize}
\textbf{Refuted findings}
\begin{itemize}
"""+''.join(r'\item \textbf{'+esc(r['id'])+'} '+esc(r['claim'])+r' \ensuremath{\rightarrow} '+esc(r['reason'])+'\n' for r in d['refuted'])+r"""\end{itemize}
\textbf{ERC summary} (kicad-cli): """+'; '.join(esc(a)+' '+tt(b)+f' {c_}' for a,b,c_ in d['erc'])+r""".
\begin{itemize}
"""+''.join(r'\item '+esc(n)+'\n' for n in d['erc_notes'])+r"""\end{itemize}
\end{multicols}
\subsection*{Parts reviewed}
{\scriptsize\begin{longtable}{P{2.8cm}P{4.4cm}P{4.8cm}P{4.4cm}}\toprule Ref & Part & Datasheet & Status\\\midrule\endhead
""")
for p in c['parts']: T.append(' & '.join(esc(x) for x in p)+'\\\\\n')
T.append(r"""\bottomrule\end{longtable}}
\subsection*{Datasheets used}
{\scriptsize\begin{longtable}{P{3.4cm}P{10.2cm}P{3.4cm}}\toprule File & Source & Revision\\\midrule\endhead
""")
for p in c['datasheets']: T.append(tt(p[0])+' & \\url{'+p[1].replace('%','\\%').replace('#','\\#')+'} & '+esc(p[2])+'\\\\\n' if p[1].startswith('http') else tt(p[0])+' & '+esc(p[1])+' & '+esc(p[2])+'\\\\\n')
T.append('\\bottomrule\\end{longtable}}\n')
T.append(r"""\section{Changes since the previous review}\label{s:chg}
{\footnotesize Newest first. Each item: what was wrong \ensuremath{\rightarrow} how it was resolved.\par}
\begin{multicols}{2}\scriptsize
\begin{itemize}[topsep=1pt,itemsep=2pt]
""")
for r in d.get('resolved',[]): T.append(r'\item \textbf{'+esc(r['id'])+'} '+esc(r['claim'])+r' \ensuremath{\rightarrow} \textit{'+esc(r['how'])+'}\n')
T.append(r"""\end{itemize}
\end{multicols}
\end{document}
""")
out=sys.argv[1] if len(sys.argv)>1 else f'{R}/REPORT.tex'
open(out,'w').write(''.join(T))
print('wrote REPORT.md and',out, cnt)
