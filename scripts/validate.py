from build import *
import check
def validate(path,selection):
 db=connect(path,True)
 def rows(sql,args=[]):return db.execute(sql,args).fetchall()
 def count(sql):return rows('select count(*) from '+sql)[0][0]
 assert count('calendario')==365 and count('calendario where disponible')==360
 assert {d.strftime('%Y%m%d') for d, in rows('select fecha from calendario where not disponible')}==set(M['missing'])
 assert count('zonas')==len(Z)
 assert count('fuentes')==len(selection)
 assert count('capital_diaria where viajes_capital_estimados>salidas_totales_estimadas')==0
 assert count('dependencia where porcentaje<0 or porcentaje>100')==0
 assert count('capital_diaria')==len(selection)*len(Z)
 assert count('flujos_diarios')==rows('select sum(pares) from fuentes')[0][0]
 for day in selection:
  date=dt.date.fromisoformat(day);n,od,cap=daydata(day)
  assert rows('select filas_nacionales,url,bytes from fuentes where fecha=?',[date])==[(n,days[day]['url'],days[day]['size'])]
  for table,a,fields in [('flujos_diarios',od,'destino_mitma,viajes_estimados'),('capital_diaria',cap,'capital_mitma,viajes_capital_estimados,salidas_totales_estimadas')]:
   actual=rows('select origen_mitma,'+fields+' from '+table+' where fecha=? order by 1,2',[date])
   assert actual==sorted(map(tuple,a)),day
 for sql in ['flujos_principales','capital_diaria where viajes_capital_estimados>0','dependencia where porcentaje>0','ranking_capital where puesto=1','cambios_ranking where mejora<>0']:
  print(sql,count(sql),flush=True);assert count(sql)>0
 print(rows('select tipo_dia,disponible,count(*) from calendario group by all'))
 print(rows('select count(distinct fecha),count(*) from flujos_diarios'))
 print(rows('select count(distinct fecha),count(*),count(salidas_totales_estimadas),count(viajes_capital_estimados) from capital_diaria'))
 db.close()
 print('OK',path,path.stat().st_size,flush=True)
if 'test' in sys.argv:validate(W/'test2.db',['20241205','20241206'])
elif 'annual' in sys.argv:
 F.mkdir(exist_ok=True)
 pending=[d for d in days if not (W/(d+'.json')).exists()]
 if pending:raise SystemExit(f'Faltan {len(pending)} dias. Primero: {pending[0]}. Ejecuta python extract.py')
 # Validamos una copia nueva antes de sustituir la base parcial.
 candidate=W/f'anual_{time.time_ns()}.duckdb'
 build(candidate,sorted(days))
 validate(candidate,sorted(days))
 if Path(str(B)+'.wal').exists():raise SystemExit('Revisar WAL de la base anterior')
 if B.exists():
  import shutil
  shutil.copy2(B,W/f'anterior_{time.time_ns()}.duckdb')
 candidate.replace(B)
 print('Base final:',B)
