"""UC stiffness with Elk (free, all-electron). Results: uc-calculation.csv, rule: hypothesis-uc-calculation.md.

Build Elk 11.2.3 (sourceforge.net/projects/elk) in ~/elk/elk-11.2.3 with gfortran, OpenBLAS and FFTW, using the
stub files for MPI, MKL, Libxc and Wannier90 in make.inc. Then: python uc_elk.py   (about 6 hours on 4 cores)
Needs numpy. The main method (spin-orbit + U) is not in the list: its stretched runs do not follow one state.
"""
import numpy as np, os, subprocess, shutil, sys, json
from concurrent.futures import ThreadPoolExecutor
ELK=os.path.expanduser('~/elk/elk-11.2.3'); A2B=1/0.529177210903; HA=27.211386; GPA=160.21766
ROOT=os.path.expanduser('~/elk/runs')
FCC=np.array([[0,.5,.5],[.5,0,.5],[.5,.5,0]])
def strain(kind,d):
    if kind=='V': return np.eye(3)
    if kind=='T': return np.diag([1+d,1+d,(1+d)**-2])          # E/V = 6 C' d^2
    if kind=='S': return np.array([[1,d/2,0],[d/2,1,0],[0,0,1/(1-d*d/4)]])  # E/V = C44 d^2/2
def inp(a,kind,d,soc=False,U=0,ng=12,rgk=8.0,sw=0.003675,nempty=6,extra=''):
    A=FCC@strain(kind,d)*a*A2B
    s="tasks\n 0\n\nxctype\n 20\n\navec\n"+"\n".join(" %.12f %.12f %.12f"%tuple(v) for v in A)
    s+="\n\nsppath\n './'\n\natoms\n 2\n 'U.in'\n 1\n 0 0 0 0 0 0\n 'C.in'\n 1\n .5 .5 .5 0 0 0\n"
    s+=f"\nngridk\n {ng} {ng} {ng}\n\nrgkmax\n {rgk}\n\ngmaxvr\n 18\n\nlmaxapw\n 9\n\nlmaxo\n 8\n\nstype\n 1\n\nswidth\n {sw}\n\nnempty\n {nempty}\n\nepsengy\n 1e-7\n\nepspot\n 1e-7\n\nmaxscl\n 400\n"
    if soc: s+="\nspinorb\n .true.\n"
    if U: s+=f"\ndft+u\n 1 1\n 1 3 {U/HA:.8f} 0.0\n\n"
    # Two spin channels, equal and without a moment: with one shared channel Elk 11.2.3 counts only half of the 5f-correction
    # energy, which made C11 35 GPa too low at 2 eV (found 25 December 2026). Spin-orbit runs always have both channels.
    if U and not soc: s+="\nspinpol\n .true.\n\n"
    return s+extra
def species():
    out={}
    for sp,r in (('U',2.60),('C',1.65)):
        L=open(f'{ELK}/species/{sp}.in').read().split('\n')
        for i,l in enumerate(L):
            if 'rminsp' in l:
                p=l.split(':')[0].split(); p[1]=str(r); L[i]='  '.join(p)+' : rminsp, rmt, rmaxsp, nrmt'
        t='\n'.join(L).replace(' 0.1500 ',' 0.4500 ')   # linearise near the Fermi level (0.56 Ha here), fixed so energies vary smoothly
        if sp=='U': t=t.replace('-1.7461   0  T','-1.0400   0  F').replace('-0.7688   0  T','-0.0900   0  F')
        else: t=t.replace('-0.5012   0  T',' 0.1500   0  F')
        assert ' T' not in t.split('nlorb')[1]
        out[sp]=t
    return out
SP=species()
def run(name,threads=1,start=None,keep=False,**k):
    d=f'{ROOT}/{name}'; os.makedirs(d,exist_ok=True); s=inp(**k)
    if start: s=s.replace('tasks\n 0','tasks\n 1')   # start from a saved solution of the same method: same electronic state, fewer loops
    if os.path.exists(d+'/done') and open(d+'/elk.in').read().replace('maxscl\n 150','maxscl\n 400')==s: return parse(d)
    for f in os.listdir(d): os.remove(d+'/'+f)
    open(d+'/elk.in','w').write(s)
    for sp in SP: open(f'{d}/{sp}.in','w').write(SP[sp])
    if start: shutil.copy(f'{ROOT}/{start}/STATE.OUT',d)
    env=dict(os.environ,OMP_NUM_THREADS=str(threads),OPENBLAS_NUM_THREADS='1',OMP_STACKSIZE='256M')
    r=subprocess.run(f'ulimit -s unlimited; {ELK}/src/elk > out 2>&1',shell=True,cwd=d,env=env)
    for f in os.listdir(d):
        if keep and f=='STATE.OUT': continue
        if f.startswith(('EVEC','EVALFV','STATE','DMATMT','OCC')): os.remove(d+'/'+f)
    ok='Convergence targets achieved' in open(d+'/INFO.OUT').read()
    if ok: open(d+'/done','w').write('')
    return parse(d)
def parse(d):
    I=open(d+'/INFO.OUT').read(); E=[float(l.split()[0]) for l in open(d+'/TOTENERGY.OUT')]
    return dict(E=E[-1]*HA,n=len(E),conv='Convergence targets achieved' in I,I=I)

def pmap(jobs,n=4):
    with ThreadPoolExecutor(n) as ex: return list(ex.map(lambda j:run(j[0],**j[1]),jobs))
def eos(tag,avs,**k):
    R=pmap([(f'{tag}/V{a:.3f}',dict(a=a,kind='V',d=0,**k)) for a in avs]); assert all(r['conv'] for r in R),tag
    E=np.array([r['E'] for r in R]); V=np.array(avs)**3/4; x=V**(-2/3)
    p=np.poly1d(np.polyfit(x,E-E.mean(),3)); res=(p(x)-(E-E.mean())).std()*1e3
    xr=[z.real for z in p.deriv().r if abs(z.imag)<1e-9 and p.deriv(2)(z.real)>0 and x.min()*.97<z.real<x.max()*1.03][0]
    V0=xr**-1.5; B=V0*(p.deriv(2)(xr)*(2/3*V0**(-5/3))**2)*GPA
    return (4*V0)**(1/3),B,res
def shear(tag,a,**k):
    V=a**3/4; J=[(f'{tag}/T{d:+.3f}',dict(a=a,kind='T',d=d,**k)) for d in (-.03,-.015,0,.015,.03)]+[(f'{tag}/S{d:+.3f}',dict(a=a,kind='S',d=d,**k)) for d in (.02,.04,.06)]
    R=pmap(J); assert all(r['conv'] for r in R),tag
    E=np.array([r['E'] for r in R]); d=np.array([-.03,-.015,0,.015,.03])
    ct=np.polyfit(d,E[:5]-E[2],4)[2]/V*GPA/6
    e=np.array([.02,.04,.06]); A=np.c_[e**2,e**4]; s,rs,_,_=np.linalg.lstsq(A,E[5:]-E[2],rcond=None)
    s0=((E[5:]-E[2])@e**2)/(e**4).sum()   # one-parameter fit: least sensitive to grid noise
    ct2=np.polyfit(d,E[:5]-E[2],3)[1]/V*GPA/6
    return ct2,s0/V*GPA*2,dict(Cp_quarticfit=ct,C44_quarticfit=s[0]/V*GPA*2,C44_each=list(np.round((E[5:]-E[2])/e**2/V*GPA*2,1)),dE_meV=list(np.round((E-E[2])*1e3,3)))
def full(tag,avs=(4.82,4.86,4.90,4.94,4.98,5.02,5.06),a=None,**k):
    a0,B,res=eos(tag,avs,**k); cp,c44,x=shear(tag,a or a0,**k)
    out=dict(tag=tag,a=round(a0,4),B=round(B,1),C11=round(B+4*cp/3,1),C12=round(B-2*cp/3,1),C44=round(c44,1),fit_meV=round(res,4),**x); print(json.dumps(out,default=float),flush=True); return out

if __name__=='__main__':
    SET=dict(ng=16,rgk=8.0,sw=0.00735)
    M={'pbe':{},'soc':dict(soc=True),'U':dict(U=2.0),'U125':dict(U=1.25),'soc_empty12':dict(soc=True,nempty=12)}
    for m,k in M.items():
        run(f'ref/{m}',threads=4,keep=True,a=4.94,kind='V',d=0,ng=8,**k)
        full(f'final/{m}',start=f'ref/{m}',**SET,**k)
    # stability of the main method: symmetric crystal, then a 3% stretch released to 0.05%
    b=dict(a=4.96,ng=8,rgk=8.0,sw=0.00735,soc=True,U=2.0,threads=4)
    run('ref/socU',keep=True,**{**b,'a':4.94},kind='V',d=0)
    c=run('mx/cub',start='ref/socU',kind='V',d=0,**b); run('mx/ord',start='ref/socU',keep=True,kind='T',d=-.03,**b)
    t=run('mx/tiny',start='mx/ord',kind='T',d=-.0005,**b); print('energy gained by breaking symmetry, meV:',(c['E']-t['E'])*1e3)
