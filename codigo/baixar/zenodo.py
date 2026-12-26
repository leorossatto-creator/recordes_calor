"""Baixa do Zenodo só o que o estudo usa: a média municipal de cada dia.

Uso: python zenodo.py PASTA        grava em PASTA/base (cerca de 2,2 GB transferidos)

Os arquivos grandes estão em ordem fixa: blocos de 500 dias, dentro deles cinco estatísticas, e em cada uma os municípios
em ordem de código. O programa lê o índice do arquivo e pede só os trechos da estatística 'mean'."""
import os, io, sys, time, pathlib, urllib.request, urllib.error, numpy as np, pyarrow.parquet as pq, pyarrow as pa
from concurrent.futures import ThreadPoolExecutor
Z='https://zenodo.org/api/records/%s/files/%s/content'
def rng(u,a,b):
    err=None
    for t in range(14):
        try:
            r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':f'bytes={a}-{b-1}'}),timeout=180); d=r.read(); assert len(d)==b-a,(len(d),b-a); return d
        except Exception as e:
            err=e; time.sleep(min(60,5*(t+1)))
    raise err
class F(io.RawIOBase):
    """arquivo remoto com blocos em cache"""
    def __init__(s,u,n,foot):
        s.u,s.n=u,n; s.b=[foot]; s.p=0
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.p
    def seek(s,o,w=0): s.p={0:o,1:s.p+o,2:s.n+o}[w]; return s.p
    def read(s,k=-1):
        if k<0: k=s.n-s.p
        for a,d in s.b:
            if a<=s.p and s.p+k<=a+len(d): r=d[s.p-a:s.p-a+k]; s.p+=k; return r
        d=rng(s.u,s.p,s.p+k); s.p+=k; return d
def abre(rec,f):
    u=Z%(rec,f); r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-3'}),timeout=60); n=int(r.headers['Content-Range'].split('/')[1])
    k=min(n,12_000_000); foot=(n-k,rng(u,n-k,n)); return u,n,foot

import datetime as dt, threading
C=pathlib.Path(sys.argv[1]); B=C/'base'; B.mkdir(parents=True,exist_ok=True); lk=threading.Lock()
def log(*a):
    with lk: open(C/'zenodo.log','a').write(time.strftime('%H:%M:%S ')+' '.join(map(str,a))+'\n')
def inicio(md,g):
    r=md.row_group(g); return min((r.column(i).dictionary_page_offset or r.column(i).data_page_offset) for i in range(r.num_columns))
def fim(md,g):
    c=md.row_group(g).column(3); return (c.dictionary_page_offset or c.data_page_offset)+c.total_compressed_size
def grande(rec,f,nome,d0,nmun,ndias,passo=500):
    if (B/(nome+'.npy')).exists(): return
    u,n,foot=abre(rec,f); md=pq.read_metadata(F(u,n,foot)); tot=md.num_rows
    assert tot%(5)==0, tot
    ini=np.r_[0,np.cumsum([md.row_group(g).num_rows for g in range(md.num_row_groups)])]
    out=np.lib.format.open_memmap(B/(nome+'.part.npy'),'w+','f4',(nmun,ndias)); cods=[None]*(ndias//passo+1)
    def bloco(k):
        dd=min(passo,ndias-k*passo)
        if dd<=0: return
        a=k*passo*nmun*5; b=a+dd*nmun
        g0=np.searchsorted(ini,a,'right')-1; g1=np.searchsorted(ini,b,'left')-1
        x=inicio(md,g0); y=fim(md,g1); ff=F(u,n,foot); ff.b.append((x,rng(u,x,y)))
        t=pq.ParquetFile(ff,metadata=md).read_row_groups(list(range(g0,g1+1))).slice(a-ini[g0],b-a)
        nm=t['name'].unique().to_pylist(); assert len(nm)==1 and nm[0].endswith('mean'),nm
        cod=t['code_muni'].to_numpy().reshape(nmun,dd); da=t['date'].to_numpy().reshape(nmun,dd)
        assert (cod==cod[:,:1]).all() and (da==np.datetime64(d0)+np.arange(k*passo,k*passo+dd)).all()
        cods[k]=cod[:,0].copy(); out[:,k*passo:k*passo+dd]=t['value'].to_numpy().reshape(nmun,dd); log(nome,'bloco',k,round((y-x)/1e6,1),'MB')
    with ThreadPoolExecutor(3) as ex: list(ex.map(bloco,range(ndias//passo+1)))
    cs=[c for c in cods if c is not None]; assert all((c==cs[0]).all() for c in cs)
    out.flush(); del out; np.save(B/(nome+'_cod.npy'),cs[0]); os.rename(B/(nome+'.part.npy'),B/(nome+'.npy')); log(nome,'PRONTO')
def inteiro(rec,f,nome):
    o=B/nome
    if o.exists(): return
    u=Z%(rec,f); r=urllib.request.urlopen(urllib.request.Request(u,headers={'Range':'bytes=0-3'}),timeout=60); n=int(r.headers['Content-Range'].split('/')[1])
    d=b''.join(rng(u,a,min(n,a+12_000_000)) for a in range(0,n,12_000_000)); (B/(nome+'.p')).write_bytes(d); os.rename(B/(nome+'.p'),o); log(nome,'PRONTO',n/1e6)
def t(f,*a):
    try: f(*a)
    except Exception as e: log('ERRO',a,type(e).__name__,str(e)[:300])
d=lambda a,b:(dt.date.fromisoformat(b)-dt.date.fromisoformat(a)).days+1
with ThreadPoolExecutor(3) as ex:
    fs=[ex.submit(t,grande,'10036212','2m_temperature_max.parquet','era_tmax','1950-01-01',5567,d('1950-01-01','2022-12-31'))]
    for rec,y in (('10947952',2023),('15748125',2024),('18257037',2025)):
        fs.append(ex.submit(t,inteiro,rec,'2m_temperature_max.parquet',f'era_tmax_{y}.parquet'))
    fs.append(ex.submit(t,inteiro,'17634937','CONV_DATABASE.zip','CONV_DATABASE.zip'))
    fs.append(ex.submit(t,grande,'10036212','2m_temperature_min.parquet','era_tmin','1950-01-01',5567,d('1950-01-01','2022-12-31')))
    for rec,y in (('10947952',2023),('15748125',2024),('18257037',2025)):
        fs.append(ex.submit(t,inteiro,rec,'2m_temperature_min.parquet',f'era_tmin_{y}.parquet'))
    fs.append(ex.submit(t,grande,'13906834','Tmax_3.2.3.parquet','br_tmax','1961-01-01',5567,d('1961-01-01','2024-03-20')))
    [x.result() for x in fs]
log('FIM')
