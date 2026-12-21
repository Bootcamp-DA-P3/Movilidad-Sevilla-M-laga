from extract import *
import sys,hashlib
sys.path.insert(0,str(W/'lib'))
import duckdb
F=D/'Movilidad Malaga-Sevilla - Base final'
B=F/'movilidad_malaga_sevilla.duckdb'
days={x['day']:x for x in M['files']}
start=dt.date(2024,7,1)
assert set(days).isdisjoint(M['missing']) and len(days)==360 and len(M['missing'])==5
assert set(days)|set(M['missing'])=={(start+dt.timedelta(days=i)).strftime('%Y%m%d') for i in range(365)}
from decimal import Decimal
def daydata(day):
 n,od,cap=json.loads((W/(day+'.json')).read_text())
 # Convertimos las milesimas anteriores y los nuevos textos sin usar flotantes.
 for group in (od,cap):
  for row in group:
   for i in range(2,len(row)):
    x=row[i]
    if x is not None:row[i]=Decimal(x).scaleb(-3) if isinstance(x,int) else Decimal(x)
 return n,od,cap
def connect(path,ro=False):
 db=duckdb.connect(str(path),read_only=ro)
 db.execute("set threads=2; set memory_limit='600MB'")
 return db
def build(path,selection):
 assert not path.exists()
 db=connect(path);q=db.execute
 q("""create table zonas as select *,case provincia when '29' then '29067' else '41091' end capital_mitma from read_csv(?,all_varchar=true)""",[str(P/'zonas.csv')])
 q("""create table calendario as select fecha::date fecha,tipo_dia,archivo_publicado_segun_auditoria::boolean disponible,isodow(fecha::date)>=6 fin_de_semana,tipo_dia='festivo_comun' festivo_comun,NULL::boolean festivo_local from read_csv(?,all_varchar=true)""",[str(P/'calendario_base.csv')])
 q("""create table fuentes(fecha date,url varchar,bytes bigint,etag varchar,filas_nacionales bigint,pares bigint);
 create table flujos_diarios(fecha date,origen_mitma varchar,destino_mitma varchar,viajes_estimados decimal(38,24));
 create table capital_diaria(fecha date,origen_mitma varchar,capital_mitma varchar,viajes_capital_estimados decimal(38,24),salidas_totales_estimadas decimal(38,24));
 create table metadatos(clave varchar,valor varchar)""")
 meta={'periodo':'2024-07-01 a 2025-06-30','cobertura':'360 de 365. Sin archivo: '+', '.join(M['missing']),'origen':str(S/'manifest.json'),'sha256_manifest':hashlib.sha256((S/'manifest.json').read_bytes()).hexdigest(),'piloto':str(P),'informe_piloto':(P/'resultado_piloto.json').read_text(),'flujos':'Suma diaria exacta por par dirigido de zonas 29 y 41. Incluye intrazonales. Sin reparto por municipio INE.','capital':'Capital de la provincia de origen. Salidas a cualquier destino excepto la propia zona. Capital como origen: solo salidas, dependencia no aplicable. Ausencia de observacion = NULL.','calendario':'Calendario base del piloto. Sin festivos locales documentados (NULL significa desconocido). Los dias sin archivo no generan observaciones.','seleccion':'Cinco preguntas, estacionalidad y validacion temporal. Se conserva fecha, OD y viajes. Destinos externos solo en salidas. Se agregan horas, distancia, actividades, estudios, residencia, renta, edad y sexo. Se omiten viajes_km.','ranking':'Por provincia y tipo de dia, media diaria de viajes a capital en dias observados. Empates comparten puesto. Cambio positivo indica mejora en festivos.'}
 db.executemany('insert into metadatos values (?,?)',list(meta.items()))
 for day in selection:
  x=days[day];date=dt.date.fromisoformat(day);n,od,cap=daydata(day)
  q('insert into fuentes values (?,?,?,?,?,?)',[date,x['url'],x['size'],x['etag'],n,len(od)])
  for name,rows in [('flujos_diarios',od),('capital_diaria',cap)]:
   cols=','.join(f'r[{i}]::decimal(38,24)' for i in range(3,len(rows[0])+1))
   q(f"insert into {name} select ?,r[1],r[2],{cols} from unnest(?::varchar[][]) t(r)",[date,[[str(v) if v is not None else None for v in row] for row in rows]])
 q("""create view dependencia as select c.*,z.provincia,k.tipo_dia,100.0*viajes_capital_estimados/nullif(salidas_totales_estimadas,0) porcentaje from capital_diaria c join zonas z on z.zona_mitma=c.origen_mitma join calendario k using(fecha) where c.origen_mitma<>c.capital_mitma;
 create view ranking_capital as select provincia,tipo_dia,origen_mitma,count(viajes_capital_estimados) dias_observados,avg(viajes_capital_estimados) media_diaria,rank() over(partition by provincia,tipo_dia order by avg(viajes_capital_estimados) desc) puesto from dependencia group by provincia,tipo_dia,origen_mitma having count(viajes_capital_estimados)>0;
 create view cambios_ranking as select provincia,origen_mitma,l.puesto puesto_laborable,f.puesto puesto_festivo,l.puesto-f.puesto mejora,l.media_diaria media_laborable,f.media_diaria media_festivo from (select * from ranking_capital where tipo_dia='laborable_base') l full join (select * from ranking_capital where tipo_dia='festivo_comun') f using(provincia,origen_mitma);
 create view flujos_principales as select origen_mitma,destino_mitma,sum(viajes_estimados) viajes,count(*) dias_observados from flujos_diarios where origen_mitma<>destino_mitma group by all order by viajes desc;
 checkpoint""")
 db.close()
if __name__=='__main__' and 'test' in sys.argv:build(W/'test2.db',['20241205','20241206'])

