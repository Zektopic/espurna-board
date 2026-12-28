"""Simulates the mains voltage sensor of ESPurna-H v2.0. Needs ngspice and numpy.
usage: voltage-sense-sim.py [case ...]   without a name it runs every case, writing its files to a temporary folder"""
import subprocess,sys,math,numpy as np,os
NG=os.environ.get('NGSPICE','ngspice')   # needs ngspice and numpy
def run(name,ca=100,cb=100,c2a=27,c2b=27,gnd='float',vrms=230,surge=0,r=4.7e6,bleed=None,f=50,leak=0,tend=2.5):
    net=f"""* {name}
VL L Nn SIN(0 {vrms*math.sqrt(2)} {f})
Rn Nn E 0.1
VE E 0 0
* supply module: bridge, bulk capacitor, load, Y capacitor to the low side
D1 L P DM
D2 Nn P DM
D3 M L DM
D4 M Nn DM
Cbulk P M 4.7u IC=300
Rload P M 90k
Cy M G 1n
{'Rg G 0 1' if gnd=='earth' else 'Rg G 0 100MEG'}
Cg G 0 {'1p' if gnd=='earth' else '30p'}
.model DM D(IS=1e-9 N=1.8 BV=1000 CJO=10p)
VCC V33 G 3.3
Cv V33 G 10u
* sensor
{'VS L Ls PULSE(0 '+str(surge)+' 2.0051 1.2u 50u 1u 1)' if surge else 'VS L Ls 0'}
CA Ls P1 {ca}p
CB Nn M1 {cb}p
{f'RA Ls P1 {bleed}' if bleed else ''}
{f'RB Nn M1 {bleed}' if bleed else ''}
C2A P1 G {c2a}n
R2A P1 VREF {r}
R1 V33 VREF 100k
R2 VREF G 100k
CR VREF G 1u
C2B M1 OUT {c2b}n
R2B M1 OUT {r}
.model BAV D(IS=3e-12 N=1.6 BV=85 IBV=1u CJO=2p RS=1)
DPa P1 V33 BAV
DPb G P1 BAV
DMa M1 V33 BAV
DMb G M1 BAV
RIa P1 IP 10k
RIb M1 IM 10k
CIa IP G 6p
CIb IM G 6p
{f'IL1 P1 G {leak}' if leak else ''}
* op amp, 1 MHz gain bandwidth, swings to 10 mV of the rails
G1 G X IP IM 1m
RX X G 100MEG
CX X G 159p
BO O2 G V=min(max(V(X,G)+0,0.01),3.29)
RO O2 OUT 300
RF OUT AD0 24k
RFB AD0 G 10k
VAD AD0 AD 0
CF AD G 10n
.options reltol=5e-4 method=gear abstol=1e-11 itl4=60
.tran 20u {tend} {tend-0.4} 20u UIC
.control
run
set wr_singlescale
set wr_vecnames
wrdata {name}.txt v(AD,G) v(Ls,Nn) v(P1,G) v(M1,G) v(G)
.endc
.end
"""
    open(name+'.cir','w').write(net); subprocess.run([NG,'-b',name+'.cir'],stdout=open(name+'.log','w'),stderr=subprocess.STDOUT,timeout=100)
    a=np.genfromtxt(name+'.txt',skip_header=1); t=a[:,0]; t0=t[-1]-0.2; tt=np.linspace(t0,t[-1],20000,endpoint=False)
    I=[np.interp(tt,t,a[:,k]) for k in range(1,6)]; ref=lambda x,h=1:2*np.mean(x*np.exp(-2j*math.pi*f*h*tt))
    o,v=ref(I[0]),ref(I[1]); th=math.sqrt(sum(abs(ref(I[0],h))**2 for h in range(2,14)))/abs(o)
    print(f"{name:26s} gain 1/{abs(v)/abs(o):7.1f} phase {math.degrees(np.angle(o/v)):+7.2f} mean {I[0].mean():.3f} V  out {I[0].min():.3f}..{I[0].max():.3f}  distortion {th*100:.2f}%  low side vs earth {np.abs(I[4]).max():.0f} Vpk",flush=True)
    return a
if __name__=='__main__':
    import tempfile; from concurrent.futures import ProcessPoolExecutor
    os.chdir(tempfile.mkdtemp())
    J={'nominal':{},'v300':dict(vrms=300),'earthed':dict(gnd='earth'),'capA_plus5':dict(ca=105,cb=95),'capA_plus5_earthed':dict(ca=105,cb=95,gnd='earth'),'c2_mismatch5':dict(c2a=27*1.05,c2b=27*.95),'bleed_2M2':dict(bleed=2.2e6),'leak_200nA':dict(leak=200e-9),'surge2500':dict(surge=2500),'hz60':dict(f=60)}
    K=sys.argv[1:] or list(J)
    with ProcessPoolExecutor() as p: [q.result() for q in [p.submit(run,k,**J[k]) for k in K]]
