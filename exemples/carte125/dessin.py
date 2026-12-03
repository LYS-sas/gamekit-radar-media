import json, math
from PIL import Image, ImageDraw, ImageFont
FONT="/usr/share/fonts/truetype/google-fonts/ofl/montserrat/Montserrat[wght].ttf"
ANTON="/usr/share/fonts/truetype/google-fonts/ofl/anton/Anton-Regular.ttf"
def pol(f,t,w=None):
    p=ImageFont.truetype(f,t)
    if w: p.set_variation_by_name(w)
    return p
def rad(n): return 16+6.0*math.sqrt(n)
b=json.load(open('bulles.json'))
im=Image.open('fond.jpg').convert('RGBA')
# dégradé sombre en haut pour le titre
g=Image.new('RGBA',im.size,(0,0,0,0)); dg=ImageDraw.Draw(g)
for y in range(0,470):
    a=int(215*min(1,(470-y)/170)); dg.line([(0,y),(1080,y)],fill=(7,11,20,a))
im=Image.alpha_composite(im,g)
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
ROSE=(255,47,146,255)
for x in sorted(b,key=lambda x:x['n']):
    r=rad(x['n']); cx,cy=x['x'],x['y']
    d.ellipse((cx-r+3,cy-r+5,cx+r+3,cy+r+5),fill=(7,11,20,120))
    d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=ROSE,outline=(255,255,255,255),width=4)
    f=pol(ANTON,int(r*1.12)); t=str(x['n'])
    bb=d.textbbox((0,0),t,font=f); w,h=bb[2]-bb[0],bb[3]-bb[1]
    d.text((cx-w/2-bb[0],cy-h/2-bb[1]),t,font=f,fill='white')
im=Image.alpha_composite(im,ov)
# étiquettes : (nom affiché, bulle de référence, position)
pos={b_['noms'][0]:(b_['x'],b_['y'],rad(b_['n'])) for b_ in b}
L=[("Belpoint","Belpoint","bas"),("Capri","Capri","droite"),("Port Gellhorn","Port Gellhorn","bas"),
   ("Featherstone","Featherstone","gauche"),("Ambrosia","Ambrosia","bas"),("Waning Sands","Waning Sands","droite"),
   ("Watson Bay","Watson Bay","gauche"),("Key Lento","Key Lento","bas"),("Grassrivers","Grassrivers","basgauche"),
   ("VICE CITY","Ocean Beach","basvc")]
ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov); fl=pol(FONT,25,"ExtraBold")
for nom,ref,p in L:
    cx,cy,r=pos[ref]; bb=d.textbbox((0,0),nom,font=fl); w,h=bb[2]-bb[0],bb[3]-bb[1]
    if p=="bas": x0,y0=cx-w/2,cy+r+8
    elif p=="droite": x0,y0=cx+r+10,cy-h/2
    elif p=="gauche": x0,y0=cx-r-10-w-20,cy-h/2
    elif p=="basgauche": x0,y0=cx-r-w-6,cy+r-4
    elif p=="basvc": x0,y0=cx-w/2-60,cy+r+10
    col=(255,214,0,255) if nom=="VICE CITY" else (255,255,255,255)
    d.rounded_rectangle((x0-10,y0-7,x0+w+10,y0+h+11),radius=10,fill=(7,11,20,215))
    d.text((x0-bb[0],y0-bb[1]+2),nom,font=fl,fill=col)
im=Image.alpha_composite(im,ov).convert('RGB')
# crédit carte
d=ImageDraw.Draw(im); fc=pol(FONT,17,"SemiBold")
d.text((90,1662),"Carte : Rockstar Games · gtadb.org (CC BY 4.0) · zones : PowerPyx",font=fc,fill=(255,255,255))
im.save('carte125.jpg',quality=93)
# aperçu avec zones TikTok
c=im.convert('RGBA'); o=Image.new('RGBA',c.size,(0,0,0,0)); dd=ImageDraw.Draw(o)
for box in [(0,0,1080,231),(0,1690,1080,1920),(925,1170,1080,1690)]: dd.rectangle(box,fill=(255,0,0,90))
Image.alpha_composite(c,o).convert('RGB').resize((540,960)).save('/tmp/carte125_ctrl.jpg',quality=88)
