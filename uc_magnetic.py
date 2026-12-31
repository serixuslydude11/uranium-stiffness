"""Magnetic UC: does the order hold, and what is C12? Rule: hypothesis-uc-magnetic.md, runs: uc-magnetic.csv.

python3 uc_magnetic.py --fit   recalculates the stiffness from uc-magnetic.csv (needs only numpy)
python3 uc_magnetic.py         repeats the Elk runs, about 20 hours on 4 cores (set up Elk first, see uc_elk.py)
python3 uc_magnetic.py --no-spin-orbit   repeats only the later check without spin-orbit coupling, about 1.5 hours
The cell has 4 atoms and two uranium layers along z. The moment flips from one layer to the next.
"""
import csv, os, re, sys
from concurrent.futures import ThreadPoolExecutor
import numpy as np
GPA = 160.21766; HERE = os.path.dirname(os.path.abspath(__file__))
CELL = np.array([[.5,.5,0],[-.5,.5,0],[0,0,1.]])   # cubic axes kept, so every Cij is in the cubic frame
FIELD = dict(across=((0,0,.05),(0,0,-.05)), parallel=((0,0,.05),(0,0,.05)), none=((0,0,0),(0,0,0)), edge=((.05,0,0),(-.05,0,0)),
             diagonal=((.035,.035,0),(-.035,-.035,0)), tilted=((.02,.01,.05),(.02,-.01,-.05)))   # small starting fields on the two U atoms
LINEAR = '\nmixtype\n 1\n\nbeta0\n 0.05\n\nbetamax\n 0.5\n'   # slow but smooth, for crystals with little symmetry
HOLD = '\nfsmtype\n -2\n\nmommtfix\n 1 1 1 1 0\n 1 2 -1 -1 0\n\n'   # keeps the moments on the diagonal; their size stays free

def stretch(kind, d):   # volume-conserving, applied at the relaxed shape
    if kind == 'O': return np.diag([1+d, 1/(1+d), 1])          # E/V = (C11-C12) d^2
    i,j,k = dict(XY=(0,1,2), XZ=(0,2,1))[kind]
    F = np.eye(3); F[i,j] = F[j,i] = d/2; F[k,k] = 1/(1-d*d/4); return F   # E/V = C66 or C44 d^2/2

def fit_shapes(a, c, E):
    """Energies per cell (eV) -> relaxed a, c and C11+C12, C13, C33 (GPa). Quadratic in log strain plus one cubic volume term."""
    x,z = np.log(np.array(a)/4.96), np.log(np.array(c)/4.96); E = np.array(E)
    p = np.linalg.lstsq(np.c_[np.ones_like(x),x,z,x*x,x*z,z*z,(2*x+z)**3], E-E.min(), rcond=None)[0]; X = np.zeros(2)
    for _ in range(60):
        v = 2*X[0]+X[1]
        g = np.array([p[1]+2*p[3]*X[0]+p[4]*X[1]+6*p[6]*v*v, p[2]+p[4]*X[0]+2*p[5]*X[1]+3*p[6]*v*v])
        H = np.array([[2*p[3]+24*p[6]*v, p[4]+12*p[6]*v],[p[4]+12*p[6]*v, 2*p[5]+6*p[6]*v]]); X = X-np.linalg.solve(H,g)
    a0,c0 = 4.96*np.exp(X); V = a0*a0*c0/2   # the cell holds two UC units, half of a*a*c
    return dict(a=a0, c=c0, sum=H[0,0]/2/V*GPA, C13=H[0,1]/2/V*GPA, C33=H[1,1]/V*GPA)

def curvature(kind, d, dE, V):   # one stretch size -> GPa
    e2 = np.log(1+d)**2 if kind == 'O' else 2*np.arctanh(d/2)**2
    return dE/e2/V*GPA

def combine(s, diff, c66, c44):
    C11,C12,C13,C33 = (s['sum']+diff)/2, (s['sum']-diff)/2, s['C13'], s['C33']
    r = dict(a=s['a'], c=s['c'], C11=C11, C33=C33, C12=C12, C13=C13, C44=c44, C66=c66,
             mean_C11=(2*C11+C33)/3, mean_C12=(C12+2*C13)/3, mean_C44=(2*c44+c66)/3)
    r['miss'] = abs(r['mean_C11']-317)+abs(r['mean_C12']-78)+abs(r['mean_C44']-65); return r

def fit(shapes='shapes, diagonal', stretched='direction held', more=()):
    R = list(csv.DictReader(open(HERE+'/uc-magnetic.csv'))); f = lambda r,k: float(r[k]); print(f'--- {shapes} / {stretched}')
    S = [r for r in R if r['set'] == shapes and f(r,'moment_size') > .5]; H = {(r['stretch'],f(r,'size')):r for r in R if r['set'] == stretched}
    ref = H[('none',0.)]; V = f(ref,'a')**2*f(ref,'c')/2; E0 = f(ref,'energy_eV_per_UC')
    k = lambda kind,d: curvature(kind, d, 2*(f(H[(kind,d)],'energy_eV_per_UC')-E0), V)
    each = {f'{q} {d:+.2f}': round(k(q,d)) for q,d in H if q != 'none'}; print('GPa from each stretch:', each)
    lsq = lambda q: (lambda D: np.average([k(q,d) for d in D], weights=[d**4 for d in D]) if D else np.nan)([d for x,d in H if x == q])   # least squares over every size
    out = []
    for name,keep in (('all shapes',lambda r:True), ('without the smallest crystals (a below 4.9)',lambda r:f(r,'a')>4.9), *more):
        T = [r for r in S if keep(r)]; s = fit_shapes([f(r,'a') for r in T],[f(r,'c') for r in T],[2*f(r,'energy_eV_per_UC') for r in T])
        r = combine(s, lsq('O'), lsq('XY'), lsq('XZ')); out.append(r)
        print(name, {q:(round(v,3) if q in 'ac' else round(v)) for q,v in r.items() if v == v})   # v == v: leave out what was not calculated
    return out

def selftest():   # made-up crystal in, same constants out; the volume comes from the lattice vectors, not from the fit's formula
    C = dict(C11=310,C12=60,C13=95,C33=280,C44=50,C66=70); a0,c0 = 4.97,4.93; V = abs(np.linalg.det(CELL@np.diag([a0,a0,c0])))
    M = np.diag([310,310,280,50,50,70.]); M[0,1]=M[1,0]=60; M[0,2]=M[2,0]=M[1,2]=M[2,1]=95
    def E(F):
        w,v = np.linalg.eigh(F.T@F); h = (v*np.log(w)/2)@v.T; e = np.array([h[0,0],h[1,1],h[2,2],2*h[1,2],2*h[0,2],2*h[0,1]])
        return V/GPA*(.5*e@M@e-150*e[:3].sum()**3)
    s = fit_shapes(*zip(*SHAPES), [E(np.diag([a/a0,a/a0,c/c0])) for a,c in SHAPES]); k = lambda q,d: curvature(q,d,E(stretch(q,d)),V)
    r = combine(s, k('O',.03), k('XY',.03), k('XZ',.04)); assert all(abs(r[q]-C[q]) < 1 for q in C), r

SHAPES = [(4.96*(1+x),4.96*(1+z)) for x,z in [(-.03,-.03),(-.02,-.02),(-.01,-.01),(0,0),(.01,.01),(.02,.02),(.03,.03),(.01,-.02),(-.01,.02),
          (.02,-.01),(-.02,.01),(.02,0),(-.02,0),(0,.025),(0,-.025),(.03,.01),(.01,.04),(.02,.04)]]   # the last three were added later

def elk_input(a, F=np.eye(3), order='diagonal', ng=(8,8,6), extra='', soc=True):
    s = fcc_input(a,'V',0,soc=soc,U=2.0,rgk=8.0,sw=0.00735,nempty=12 if soc else 8); f = lambda v:' '.join(f'{x:.12f}' for x in v)
    s = re.sub(r'avec\n(.*\n){3}', 'avec\n'+''.join(f' {f(v)}\n' for v in CELL@np.array(F,float)*a*uc_elk.A2B), s)
    b1,b2 = (' '.join(map(str,b)) for b in FIELD[order])
    s = re.sub(r"atoms\n(.*\n){7}", f"atoms\n 2\n 'U.in'\n 2\n 0 0 0 {b1}\n .5 .5 .5 {b2}\n 'C.in'\n 2\n .5 .5 0 0 0 0\n 0 0 .5 0 0 0\n", s)
    s = re.sub(r'ngridk\n.*\n', 'ngridk\n %d %d %d\n'%tuple(ng), s)
    s = s.replace('epsengy\n 1e-7','epsengy\n 2e-6').replace('epspot\n 1e-7','epspot\n 2e-6').replace('maxscl\n 400','maxscl\n 160')
    return s+'\nreducebf\n 0.5\n'+extra   # the starting field halves every round, so only a moment that holds itself survives

if __name__ == '__main__':
    selftest()
    if '--fit' in sys.argv: fit(); fit('shapes, no spin-orbit','stretched, no spin-orbit',
        more=[('without a or c below 4.9',lambda r:min(float(r['a']),float(r['c'])) > 4.9)]); sys.exit()
    import uc_elk
    fcc_input = uc_elk.inp; uc_elk.inp = elk_input
    def go(jobs):
        with ThreadPoolExecutor(4) as ex: return list(ex.map(lambda j: uc_elk.run(j[0],**j[1]), jobs))
    if '--no-spin-orbit' in sys.argv:   # moments across the layers; without spin-orbit coupling their direction does not matter
        go([('mag/ns',dict(a=4.95,order='across',soc=False,keep=True))]); n = dict(order='across',soc=False,start='mag/ns'); D = np.diag([1,1,5.0243/5.0359])
        go([(f'mag/ns-shape{a:.4f}_{c:.4f}',dict(a=a,F=np.diag([1,1,c/a]),**n)) for a,c in SHAPES])
        go([('mag/ns-ref',dict(a=5.0359,F=D,**n))]+[(f'mag/ns-{q}{d:+.2f}',dict(a=5.0359,F=D@stretch(q,d),extra=LINEAR if q == 'XZ' else '',**n))
            for q,d in (('O',.03),('XY',.03),('XY',.06),('XZ',.03),('XZ',.04))]); sys.exit()
    tiny = dict(a=4.96, ng=(6,6,4), keep=True); e = .0005
    go([(f'mag/{o}',dict(order=o,**tiny)) for o in ('across','diagonal','edge','parallel','none')])
    go([('mag/across-broken',dict(order='tilted',start='mag/across',F=[[1+e,e/2,e/2],[e/2,1-e,0],[e/2,0,1]],**tiny)),
        ('mag/diagonal-stretch',dict(start='mag/diagonal',F=np.diag([1+e,1-e,1]),extra=LINEAR,**tiny)),
        ('mag/diagonal-shear',dict(start='mag/diagonal',F=[[1,0,e/2],[0,1,0],[e/2,0,1]],extra=LINEAR,**tiny))])
    go([(f'mag/shape{a:.4f}_{c:.4f}',dict(a=a,F=np.diag([1,1,c/a]),start='mag/diagonal')) for a,c in SHAPES])
    D = np.diag([1,1,5.043/5.028])
    go([('mag/held-ref',dict(a=5.028,F=D,start='mag/diagonal'))]+[(f'mag/held-{q}{d:+.2f}',dict(a=5.028,F=D@stretch(q,d),start='mag/diagonal',extra=LINEAR+HOLD))
        for q,d in (('O',.03),('XY',.03),('XY',-.03),('XZ',.04),('XZ',.06))])
    # The energy still wobbles by about 0.001 eV after the density has settled, so uc-magnetic.csv holds the mean of the last 10 rounds.
