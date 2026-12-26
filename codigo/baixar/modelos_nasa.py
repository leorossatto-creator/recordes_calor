"""Baixa a máxima diária de 12 modelos do NEX-GDDP-CMIP6 (NASA) no recorte do Brasil e guarda a média de cada município.

Uso: python modelos_nasa.py PASTA CONEXOES      lê PASTA/pesos.npz (de pesos.py) e grava PASTA/nex, 1.836 arquivos de 4 MB, em centésimos de °C.
Com 14 conexões leva cerca de uma hora. Pode ser interrompido e retomado."""
import json,sys,os,time,urllib.request,threading,pathlib
import numpy as np, netCDF4
from scipy.sparse import csr_matrix
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0,str(pathlib.Path(__file__).parent.parent)); from comum import MODELOS,CENARIOS
C=pathlib.Path(sys.argv[1]); NT=int(sys.argv[2]); D=C/'nex'; D.mkdir(parents=True,exist_ok=True)
MEMBRO={'CNRM-ESM2-1':('r1i1p1f2','gr'),'GISS-E2-1-G':('r1i1p1f2','gn'),'FGOALS-g3':('r3i1p1f1','gn'),'GFDL-ESM4':('r1i1p1f1','gr1')}
def arquivo(m,x,y): r,g=MEMBRO.get(m,('r1i1p1f1','gn')); return f'AMES/NEX/GDDP-CMIP6/{m}/{x}/{r}/tasmax/tasmax_day_{m}_{x}_{r}_{g}_{y}_v2.0.nc'
J=[(m,x,y,arquivo(m,x,y)) for m in MODELOS for x,ys in (('historical',range(1970,2015)),*((c,range(2015,2051)) for c in CENARIOS)) for y in ys]
w=np.load(C/'pesos.npz'); GA,GO=w['glat'],w['glon']; NM=len(w['MU']); W={}
st={'ok':0,'err':0}; T0=time.time(); lk=threading.Lock(); hl=threading.Lock(); L=open(C/'nex.log','a',buffering=1)
def matriz(mask,la,lo):
    """pesos município x célula válida; sem célula válida, a mais próxima"""
    key=(mask.tobytes(),la[0],lo[0])
    if key in W: return W[key]
    i=np.round((GA[w['c']//len(GO)]-la[0])/(la[1]-la[0])).astype(int); j=np.round((GO[w['c']%len(GO)]-lo[0])/(lo[1]-lo[0])).astype(int)
    assert abs(la[i]-GA[w['c']//len(GO)]).max()<.01 and abs(lo[j]-GO[w['c']%len(GO)]).max()<.01
    ok=mask[i,j]; idx=np.full(mask.shape,-1); idx[mask]=np.arange(mask.sum()); vi,vj=np.nonzero(mask)
    m=w['m'][ok]; c=idx[i[ok],j[ok]]; p=w['w'][ok]; s=np.bincount(m,p,NM); falta=[k for k in np.unique(w['m']) if s[k]==0]
    p=p/s[m]; e=0
    for k in falta:
        q=np.flatnonzero(w['m']==k)[0]; d=(vi-i[q])**2+(vj-j[q])**2; z=int(d.argmin()); e=max(e,d[z]**.5); m=np.r_[m,k]; c=np.r_[c,z]; p=np.r_[p,1.]
    M=csr_matrix((p,(m,c)),shape=(NM,int(mask.sum()))); L.write('mascara nova: %d celulas, %d municipios sem celula, distancia max %.1f\n'%(mask.sum(),len(falta),e)); W[key]=M; return M
def one(j):
    m,x,y,p=j; f=D/f'{m}_{x}_{y}.npy'
    if f.exists(): return
    u='https://ds.nccs.nasa.gov/thredds/ncss/grid/'+p+'?var=tasmax&north=5.5&south=-34&west=-74&east=-34.5&horizStride=1&temporal=all&accept=netcdf4-classic'
    for k in range(14):
        try:
            b=urllib.request.urlopen(u,timeout=300).read()
            if len(b)<1000000 or b[:4]!=b'\x89HDF': raise IOError('curto %d %r'%(len(b),b[:80]))
            with hl:
                ds=netCDF4.Dataset('x',memory=b); a=np.ma.filled(ds['tasmax'][:],np.nan).astype('f4'); la=np.array(ds['lat'][:]); lo=np.array(ds['lon'][:]); ds.close()
                if lo.max()>180: lo=lo-360*(lo>180)
                mk=~np.isnan(a[0]); assert a.shape[0] in (360,365,366),a.shape
                M=matriz(mk,la,lo); v=(M@(a[:,mk].T-273.15)).T
                assert np.isfinite(v).all() and v.max()<60 and v.min()>-15,(np.nanmin(v),np.nanmax(v))
                v=np.round(v*100).astype('<i2')
            t=str(f)+'.part'
            with open(t,'wb') as h: np.save(h,v)
            os.rename(t,f)
            with lk:
                st['ok']+=1
                if st['ok']%20==0: L.write('%s ok=%d err=%d %.0fs\n'%(time.strftime('%H:%M:%S'),st['ok'],st['err'],time.time()-T0))
            return
        except Exception as e:
            if k in (0,3,8): L.write('%s %s %s\n'%(f.name,type(e).__name__,str(e)[:160]))
            time.sleep(min(60,4*(k+1)))
    with lk: st['err']+=1
    L.write('FALHOU '+f.name+'\n')
with ThreadPoolExecutor(NT) as ex: list(ex.map(one,J))
L.write('FIM %s\n'%st)
