import csv,json,glob,re,collections
exec(open('prep.py').read().split("rows=[]")[0])
B='/home/claude/sred/rega/quarterlies'
RCITY={'الرياض':'riyadh','جدة':'jeddah','جده':'jeddah','مكة المكرمة':'makkah','المدينة المنورة':'madinah','الدمام':'dammam','الخبر':'khobar'}
rent=[]
for f in sorted(glob.glob(B+'/rental/Rental-indicators-in-*')):
    if not re.search(r'(Riyadh|Makkah|Madinah|EP)-.*(2nd-Q-2025|3rd-Q-2025|4th-Q-2025|1st-Q-2026)',f): continue
    r=list(csv.reader(open(f,encoding='utf-8-sig')))
    for x in r[1:]:
        x=[v.strip() for v in x]
        if len(x)<10: continue
        c=RCITY.get(x[3])
        if not c or x[6]!='سكني': continue
        def num(v):
            try: return float(v.replace(',',''))
            except: return None
        y,q=int(x[0]),int(x[1])
        rent.append(dict(id=f'{c}-{x[4]}-{x[5]}-{y}Q{q}',city=c,district=x[4],district_key=norm(x[4]),year=y,quarter=q,unit_type=x[5],contracts=int(num(x[7]) or 0),avg_rent_yearly_sar=num(x[8]),rent_per_sqm_sar=num(x[9])))
# dedupe ids
rent=list({r['id']:r for r in rent}.values())
print('rent',len(rent),collections.Counter(r['city'] for r in rent), collections.Counter((r['year'],r['quarter']) for r in rent))
json.dump(rent,open('rent.json','w'),ensure_ascii=False)
# price index
pi=[]
for f in glob.glob(B+'/sales/Sales-transaction-indicators-in-*'):
    r=list(csv.reader(open(f,encoding='utf-8-sig')))
    h=[x.strip() for x in r[0]]
    if 'الحي' in h: continue
    for x in r[1:]:
        x=[v.strip() for v in x]
        if len(x)<10: continue
        c=RCITY.get(x[3])
        if not c or x[5]!='سكني': continue
        try: y=int(x[0]); q=int(x[1]) if x[1].isdigit() else None
        except: continue
        if not q: continue
        try: v=float(x[9])
        except: v=None
        try: d=int(float(x[6]))
        except: d=None
        if (y,q) < (2025,1): continue
        pi.append(dict(id=f'{c}-{x[4]}-{y}Q{q}',city=c,unit_type=x[4],year=y,quarter=q,deals=d,avg_price_per_sqm_sar=round(v,2) if v else None))
pi=list({r['id']:r for r in pi}.values())
print('price',len(pi),sorted(set((r['city'],r['year'],r['quarter']) for r in pi if r['unit_type']=='شقة')))
json.dump(pi,open('price.json','w'),ensure_ascii=False)
rules=[
 dict(id='madinah-high',city='madinah',area_type='High density (inside the 2nd ring road and north of Hijrah Rd)',base_floors=5,max_floors=9,min_plot_sqm=800,min_frontage_m=20,min_street_m=20,coverage_pct=50,setback_m=3,notes='5 floors; up to 9 with plot >= 800 m2, frontage >= 20 m, street >= 20 m',source='Madinah Amana floor limits (project doc madinah-zone-bounds.md)'),
 dict(id='madinah-low',city='madinah',area_type='Low density (rest of the city)',base_floors=3,max_floors=5,min_plot_sqm=800,min_frontage_m=20,min_street_m=30,coverage_pct=50,setback_m=3,notes='3 floors; up to 5 with plot >= 800 m2, frontage >= 20 m, street >= 30 m',source='Madinah Amana floor limits (project doc madinah-zone-bounds.md)'),
]
json.dump(rules,open('rules.json','w'),ensure_ascii=False)
import os
for f in ['sales.json','districts.json','rent.json','price.json','rules.json']: print(f, os.path.getsize(f)//1024,'KB')
