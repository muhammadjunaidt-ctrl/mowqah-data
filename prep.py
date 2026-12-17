import csv, json, re, glob, math, collections
MOJ='/home/claude/sred/moj/sales'
CITY={'الرياض':'riyadh','جده':'jeddah','جدة':'jeddah','المدينة المنورة':'madinah','مكة المكرمة':'makkah','الدمام':'dammam','الخبر':'khobar'}
def norm(s):
    s=s.strip()
    s=re.sub(r'[ً-ْـ]','',s)
    s=s.replace('أ','ا').replace('إ','ا').replace('آ','ا').replace('ة','ه').replace('ى','ي')
    s=re.sub(r'^حي\s+','',s)
    s=re.sub(r'\s+(ب|في|فى|ف)?\s*منطقه.*$','',s)
    s=re.sub(r'\s+بمنطقه.*$','',s)
    s=re.sub(r'\s+مخطط.*$','',s)
    s=re.sub(r'\s+(الجديده|الجديد|المعدل.*|القديم|الشماليه|الجنوبيه|شمال.*|رقم.*|\d+.*)$','',s)
    s=re.sub(r'\s+[\u0621-\u064A]$','',s)
    s=re.sub(r'\s+(هـ|ه|ج|ش|غ|ق)$','',s)
    s=re.sub(r'^ضاحيه\s+','',s)
    s=s.replace(' ','')
    return s
rows=[]; seen=set()
for q in ['2025-Q1','2025-Q3','2025-Q4','2026-Q1']:
    for r in csv.DictReader(open(f'{MOJ}/MOJ-Sales-{q}.csv',encoding='utf-8-sig')):
        c=CITY.get(r['المدينة'].strip())
        if not c: continue
        ref=r['الرقم المرجعي للصفقة'].strip()
        if not ref or ref in seen: continue
        try:
            p=float(r['السعر'].replace(',','')); a=float(r['المساحة'].replace(',',''))
        except: continue
        if p<=0 or a<=0: continue
        d=r['المدينة / الحي'].split('/')[-1].strip()
        dt=r['تاريخ الصفقة ميلادي'].strip().replace('/','-')
        if not re.match(r'\d{4}-\d{2}-\d{2}',dt) or not ('2025-01-01'<=dt<='2026-03-31'): continue
        try: u=int(float(r['عدد العقارات'] or 1))
        except: u=1
        seen.add(ref)
        rows.append(dict(ref=ref,city=c,district=d,district_key=norm(d),deal_date=dt,classification=r['تصنيف العقار'].strip(),units=u,price_sar=round(p,2),area_sqm=round(a,2)))
print('sales',len(rows), collections.Counter(r['city'] for r in rows))
json.dump(rows,open('sales.json','w'),ensure_ascii=False)
# districts
D=json.load(open('/home/claude/sadist/json/districts.json'))
CID={'3':'riyadh','6':'makkah','13':'dammam','14':'madinah','18':'jeddah','31':'khobar'}
def simplify(pts,tol):
    if len(pts)<5: return pts
    # RDP
    def rdp(p):
        if len(p)<3: return p
        a,b=p[0],p[-1]; dmax=0; idx=0
        for i in range(1,len(p)-1):
            x,y=p[i]
            ax,ay=a; bx,by=b
            dx,dy=bx-ax,by-ay
            n=math.hypot(dx,dy) or 1e-12
            d=abs(dy*x-dx*y+bx*ay-by*ax)/n
            if d>dmax: dmax=d; idx=i
        if dmax>tol: return rdp(p[:idx+1])[:-1]+rdp(p[idx:])
        return [a,b]
    if pts[0]==pts[-1]: pts=pts[:-1]
    if len(pts)<5: return pts
    i=max(range(len(pts)),key=lambda k:(pts[k][0]-pts[0][0])**2+(pts[k][1]-pts[0][1])**2)
    return rdp(pts[:i+1])[:-1]+rdp(pts[i:]+[pts[0]])[:-1]
out=[]
for d in D:
    c=CID.get(str(d['city_id']))
    if not c: continue
    b=d['boundaries']
    rings=json.loads(b) if isinstance(b,str) else b
    # may be multipolygon nesting
    def flat(r):
        if r and isinstance(r[0][0],(int,float)): return [r]
        res=[]
        for x in r: res+=flat(x)
        return res
    rs=[ [[round(p[0],5),round(p[1],5)] for p in simplify(r,0.0001)] for r in flat(rings)]
    rs=[r for r in rs if len(r)>=3]
    if not rs: continue
    allp=[p for r in rs for p in r]
    lat=[p[0] for p in allp]; lng=[p[1] for p in allp]
    out.append(dict(id=str(d['district_id']),city=c,name_ar=d['name_ar'],name_en=d.get('name_en'),district_key=norm(d['name_ar']),centroid_lat=round(sum(lat)/len(lat),6),centroid_lng=round(sum(lng)/len(lng),6),bbox=[min(lat),min(lng),max(lat),max(lng)],boundary=rs))
print('districts',len(out),collections.Counter(x['city'] for x in out), sum(len(json.dumps(x['boundary'])) for x in out)//1024,'KB')
json.dump(out,open('districts.json','w'),ensure_ascii=False)
# match rate
keys=collections.defaultdict(set)
for x in out: keys[x['city']].add(x['district_key'])
m=collections.Counter(); t=collections.Counter()
for r in rows:
    t[r['city']]+=1
    if r['district_key'] in keys[r['city']]: m[r['city']]+=1
print({c:round(m[c]/t[c]*100) for c in t})
