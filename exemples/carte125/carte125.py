import json, math
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
FONT="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ANTON="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
def pol(f,t,w=None):
    p=ImageFont.truetype(f,t)
    if w:
        try: p.set_variation_by_name(w)
        except Exception: pass
    return p
# zones : PowerPyx (125, déc. 2026) ; positions : gtadb.org landmarks (médiane du quartier) ou repère cité par le guide
Z = {
 "Riquezas Keys":(1,-8083,-5419),"Permit Keys":(1,-5774,-6360),"Mile Zero":(2,-6956,-6403),"Abismo Key":(1,-5127,-7328),
 "Key Lento":(5,-2438,-5856),"Corsair Key":(1,-1254,-4533),"Grassrivers":(4,-3600,-4150),"Watson Bay":(6,-4990,-3285),
 "Capri":(6,-6849,193),"Belpoint":(10,-7928,-499),"Vice-Dale sud":(1,-2000,-3700),"Hamlet":(3,-2667,-3241),
 "Bluegrass":(1,-2517,-2423),"Peacock Bay":(2,-1202,-1884),"Southside":(3,-1773,-2057),"Catalan Key":(2,-286,-1977),
 "Gloriana Key":(1,571,-1497),"Tequesta":(1,-902,-1026),"Salton":(2,-1420,-577),"Vice-Dale ouest":(2,-2800,-900),
 "Little Cuba":(1,-1182,102),"Downtown":(1,-660,-147),"Balsero":(5,-2318,563),"Rockridge":(2,-1247,818),
 "Bayside":(1,-380,1024),"Crosstown":(2,-647,1169),"La Perle":(3,-907,1493),"Decor District":(1,-283,2127),
 "Ocean Beach":(3,1730,844),"Rialto Islands":(1,509,1252),"Washington Beach":(1,1842,1935),"Buckskin Swamp":(2,-3845,1432),
 "Draper Island":(1,-7166,4772),"Port Gellhorn":(10,-6480,3787),"Ambrosia":(6,-2957,4071),"Belville":(2,-1327,2877),
 "Waning Sands":(6,23,3667),"Lac Leonida":(1,-1950,5450),"Barebone Park":(2,-100,5941),"Little Hardin":(2,592,6374),
 "Mount Kalaga":(1,-3127,7479),"Grayson":(1,-5671,6788),"Moreau":(3,-3905,7915),"Saint Attaway":(2,-3157,8508),
 "Bonanza":(2,-4090,8580),"Featherstone":(8,-5400,8250),
}
assert sum(v[0] for v in Z.values())==125
S=0.074; X0=-8300; Y0=8800; OX=90; OY=452
def px(x,y): return OX+(x-X0)*S, OY+(Y0-y)*S
def rad(n): return 16+6.0*math.sqrt(n)
b=[dict(noms=[k],n=v[0],x=px(v[1],v[2])[0],y=px(v[1],v[2])[1]) for k,v in Z.items()]
while True:
    best=None
    for i in range(len(b)):
        for j in range(i+1,len(b)):
            d=math.dist((b[i]['x'],b[i]['y']),(b[j]['x'],b[j]['y']))
            ov=rad(b[i]['n'])+rad(b[j]['n'])+6-d
            if ov>0 and (best is None or ov>best[0]): best=(ov,i,j)
    if not best: break
    _,i,j=best; a,c=b[i],b[j]; n=a['n']+c['n']
    m=dict(noms=a['noms']+c['noms'],n=n,x=(a['x']*a['n']+c['x']*c['n'])/n,y=(a['y']*a['n']+c['y']*c['n'])/n)
    b=[x for k,x in enumerate(b) if k not in (i,j)]+[m]
for x in sorted(b,key=lambda x:-x['n']): print(x['n'], round(x['x']), round(x['y']), x['noms'])
json.dump(b,open('bulles.json','w'),ensure_ascii=False,indent=1)
# fond
ap=Image.open('/root/scans/gtadb_apercu_z3.jpg').convert('RGB')   # x -9784..2816, y 9784..-7816 à 0.25 px/m
k=S/0.25
ap=ap.resize((round(ap.width*k),round(ap.height*k)),Image.LANCZOS)
fx,fy=px(-9784,9784)
W,H=1080,1920
mer=ap.getpixel((5,5))
im=Image.new('RGB',(W,H),mer); im.paste(ap,(round(fx),round(fy)))
im=ImageEnhance.Brightness(im).enhance(0.72)
im.save('fond.jpg',quality=92)
print('mer',mer,'fond',fx,fy,ap.size)
