import json, statistics, re
lm=json.load(open('/root/scans/gtadb/map/data/6/landmarks.json'))
zones = {"Riquezas Keys":1,"Permit Keys":1,"Mile Zero Air Station":2,"Abismo Key":1,"Key Lento":5,"Corsair Key":1,
"Grassrivers":4,"Watson Bay":6,"Capri":6,"Belpoint":10,"South Vice-Dale County":1,"Hamlet":3,"Bluegrass":1,
"Peacock Bay":2,"Southside":3,"Catalan Key":2,"Gloriana Key":1,"Tequesta":1,"Salton":2,"West Vice-Dale County":2,
"Little Cuba":1,"Downtown":1,"Balsero":5,"Rockridge":2,"Bayside":1,"Crosstown":2,"La Perle":3,"Decor District":1,
"Ocean Beach":3,"Rialto Islands":1,"Washington Beach":1,"Buckskin Swamp":2,"Draper Island":1,"Port Gellhorn":10,
"Ambrosia":6,"Belville":2,"Waning Sands":6,"North Leonard County":1,"Richard Barebone State Park":2,
"Little Hardin Island":2,"Mount Kalaga National Park":1,"Grayson":1,"Moreau":3,"Saint Attaway Islands":2,
"Bonanza":2,"Featherstone Islands":8}
assert sum(zones.values())==125, sum(zones.values())
norm=lambda s: re.sub(r'[^a-z]','',s.lower())
res={}
for z,n in zones.items():
    hits=[]
    for k,v in lm.items():
        parts=[norm(p) for p in v[0].split(',')]
        if norm(z) in parts and isinstance(v[1],list) and len(v[1])==2: hits.append((k,v[0],v[1]))
    if hits:
        xs=[h[2][0] for h in hits]; ys=[h[2][1] for h in hits]
        res[z]=dict(n=n,hits=len(hits),x=statistics.median(xs),y=statistics.median(ys),
                    xr=(min(xs),max(xs)),yr=(min(ys),max(ys)))
    else:
        # partial match
        part=[(k,v[0],v[1]) for k,v in lm.items() if norm(z) in norm(v[0])]
        res[z]=dict(n=n,hits=0,partial=[p[1] for p in part[:5]])
for z,r in res.items(): print(z, r)
json.dump(res,open('zones_auto.json','w'),indent=1,ensure_ascii=False)
