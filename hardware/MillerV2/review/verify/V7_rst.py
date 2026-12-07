# Nodal model of PG_Core (P) / ~RST_FPGA (N) with R84 = 10k (was 100k). Same assumptions as verify/V1.md.
import itertools
def solve(V5,R84,IEN,Vr,pressed,rp2040_up,clamp=None):
    # unknowns P,N ; iterate (LED / clamp nonlinear)
    P,N=2.0,2.0
    for _ in range(2000):
        # conductances into N
        G=[(1/10e3,P)]                        # R76 from P
        G.append((1/50e3,Vr))                 # GateMate RST_N pull-up ~50k to VDD_CLK(+2V5)
        if rp2040_up: G.append((1/65e3,Vr))   # RP2040 RUN pull-up 50-80k
        if pressed: G.append((1/1e3,0.0))     # R1 + button
        if Vr>1 and N<0.7: G.append((1/2e3,0.7))  # red LED path
        if clamp is not None and N>clamp: G.append((1/50.0,clamp))  # ESD clamp to rail (stiff)
        Nn=sum(g*v for g,v in G)/sum(g for g,_ in G)
        Pn=(V5/R84+Nn/10e3-IEN)/(1/R84+1/10e3)
        P,N=0.5*P+0.5*Pn,0.5*N+0.5*Nn
    return P,N
for V5 in (4.25,5.0):
  for IEN in (0,10e-6,50e-6):
    a=solve(V5,10e3,IEN,2.5,True,True); c=solve(V5,10e3,IEN,2.5,False,True); b=solve(V5,10e3,IEN,0.0,False,False)
    cc=solve(V5,10e3,IEN,2.5,False,True,clamp=2.5+0.6)
    inj=( (cc[0]-cc[1])/10e3 - (cc[1]-2.5)/50e3 - (cc[1]-2.5)/65e3 )
    print(f"+5V={V5} IEN={IEN*1e6:.0f}uA | pressed: P={a[0]:.2f} N={a[1]:.2f} | power-up(+2V5=0): P={b[0]:.2f} N={b[1]:.2f} | idle: P={c[0]:.2f} N={c[1]:.2f} (clamped N=3.1V -> inject {inj*1e6:.0f} uA)")
