import json,statistics,collections
rows=json.load(open('sales.json'))
def q(d):
    y,m=int(d[:4]),int(d[5:7]); return y,(m-1)//3+1
g=collections.defaultdict(list)
for r in rows:
    if r['classification']!='سكني' or r['area_sqm']<50 or r['price_sar']<10000: continue
    ppm=r['price_sar']/r['area_sqm']
    if not (100<=ppm<=60000): continue
    y,qq=q(r['deal_date'])
    g[(r['city'],r['district_key'],0,0)].append(ppm)
    g[(r['city'],r['district_key'],y,qq)].append(ppm)
out=[]
for (c,k,y,qq),v in g.items():
    if len(v)<3: continue
    out.append(dict(id=f'ds-{c}-{k}-{y}Q{qq}',city=c,unit_type='district:'+k,year=y,quarter=qq,deals=len(v),avg_price_per_sqm_sar=round(statistics.median(v),2)))
print(len(out), [o for o in out if o['unit_type']=='district:الرانوناء' and o['city']=='madinah'])
json.dump(out,open('/home/claude/mq_dstats.json','w'),ensure_ascii=False,separators=(',',':'))
import os; print(os.path.getsize('/home/claude/mq_dstats.json')//1024)
