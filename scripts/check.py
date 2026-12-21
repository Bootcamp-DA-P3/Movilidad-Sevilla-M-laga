import csv
import json
from build import P, daydata
from decimal import Decimal
for day in ['20241205','20241206']:
 # Usamos la misma conversión que en DuckDB para leer tanto milésimas antiguas como decimales nuevos.
 n,od,cap=daydata(day)
 assert n==json.loads((P/'resultado_piloto.json').read_text())['muestra'][day]['filas_leidas']
 for name,rows in [('flujos',od),('capital',[r for r in cap if r[0]!=r[1] and r[3]!=None])]:
  a=list(csv.reader(open(P/(name+'_'+day+'.csv'))))[1:]
  expected=[[o,d,*[Decimal(x) if x else None for x in v]] for date,o,d,*v in a]
  print(day,name,len(rows),rows==expected)
  assert rows==expected
