from pathlib import Path
import gzip,csv,json,datetime as dt,collections,concurrent.futures as cf,os,time
D=Path('C:/Users/PC/Documents')
S=D/'Datos Movilidad Malaga-Sevilla - MITMA 2024-2025'
P=D/'Movilidad Malaga-Sevilla - Datos minimos'
W=Path(__file__).resolve().parent
M=json.loads((S/'manifest.json').read_text())
Z={r['zona_mitma'].encode():r['provincia'] for r in csv.DictReader(open(P/'zonas.csv'))}
C={'29':b'29067','41':b'41091'}
# Conservamos hasta 24 decimales mediante sumas de enteros exactos.
# Guardamos los nuevos totales como texto decimal para distinguirlos
# de los archivos anteriores, que guardaban milesimas enteras.
SCALE=10**24
def exact(v):
 if v is None:return None
 return f'{v//SCALE}.{v%SCALE:024d}'.rstrip('0').rstrip('.')
def run(x):
 day=x['day']; f=S/(day+'_Viajes_municipios.csv.gz')
 assert x['url'].endswith('/'+f.name) and f.stat().st_size==x['size']
 out=W/(day+'.json')
 if out.exists():return day
 od=collections.defaultdict(int); exits=collections.defaultdict(int)
 n=0; tail=b''; prefix=day.encode()+b'|'
 with gzip.open(f) as g:
  h=g.readline().decode('utf-8-sig').strip().split('|')
  assert [h[i] for i in [0,2,3,13]]==['fecha','origen','destino','viajes']
  while True:
   b=g.read(2**21)
   if not b and not tail:break
   a=(tail+b).split(b'\n')
   tail=a.pop() if b else b''
   n+=len(a)
   for l in a:
    assert l.startswith(prefix)
    if l[12:14] not in (b'29',b'41') and l[9:12].endswith(b'|'):continue
    s=l.split(b'|',14);o,d=s[2:4]
    if o not in Z:
     assert not o.startswith((b'29',b'41')),o
     continue
    i,_,j=s[13].partition(b'.')
    if not i.isdigit() or (j and not j.isdigit()) or len(j)>24:
     raise ValueError(f'{day}: revisar viajes sin redondear {s[13]!r}')
    v=int(i)*SCALE+int(j.ljust(24,b'0'))
    if o!=d:exits[o]+=v
    if d in Z:od[o,d]+=v
 assert n and od and exits
 data=[n,[[o.decode(),d.decode(),exact(v)] for (o,d),v in sorted(od.items())],[[o.decode(),C[p].decode(),exact(od.get((o,C[p]))) if o!=C[p] else None,exact(exits.get(o))] for o,p in Z.items()]]
 tmp=out.with_suffix('.tmp');tmp.write_text(json.dumps(data,separators=(',',':')));tmp.replace(out)
 return day
if __name__=='__main__':
 assert len(set(x['day'] for x in M['files']))==360 and set(Z.values())==set(C) and all(z.startswith(p.encode()) for z,p in Z.items())
 with cf.ProcessPoolExecutor(5) as pool:
  for i,t in enumerate(pool.map(run,sorted(M['files'],key=lambda x:x['day'] not in ['20241205','20241206']))):
   print(i+1,t,time.ctime(),flush=True)
