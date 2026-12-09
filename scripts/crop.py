import numpy as np, json, base64, io, sys
from PIL import Image
from scipy import ndimage
S='sheets/'
# name, sheet, cx, labelY (display px; x3 for original), halfwidth, top extent
L=[
("Papua New Guinea","oceania_silhouettes",1262,408),("New Zealand","oceania_silhouettes",1521,408),("Vanuatu","oceania_silhouettes",1781,408),
("Solomon Islands","oceania_silhouettes",1003,669),("Fiji","oceania_silhouettes",1262,669),("Samoa","oceania_silhouettes",1521,669),("Tonga","oceania_silhouettes",1781,669),
("Tuvalu","oceania_silhouettes",224,930),("Nauru","oceania_silhouettes",484,930),("Kiribati","oceania_silhouettes",743,930),("Palau","oceania_silhouettes",1003,930),("Micronesia","oceania_silhouettes",1262,930),("Marshall Islands","oceania_silhouettes",1531,930,128),
("Bahamas","america_silhouettes_01",743,669),("Cuba","america_silhouettes_01",1262,669),("Jamaica","america_silhouettes_01",1521,669),("Haiti","america_silhouettes_01",1781,669),
("Dominican Republic","america_silhouettes_01",224,930),
("Antigua and Barbuda","america_silhouettes_01",743,1191),("Saint Kitts and Nevis","america_silhouettes_01",1003,1191),("Dominica","america_silhouettes_01",1781,1191),
("Saint Lucia","america_silhouettes_01",484,1452),("Barbados","america_silhouettes_01",743,1452),("Saint Vincent and the Grenadines","america_silhouettes_01",1003,1452),("Grenada","america_silhouettes_01",1262,1452),
("Trinidad and Tobago","america_silhouettes_02",1781,669),
("Cape Verde","africa_silhouettes_01",224,930),
("São Tomé and Príncipe","africa_silhouettes_02",1781,408,125,230),("Madagascar","africa_silhouettes_02",1781,1191),("Mauritius","africa_silhouettes_02",224,1452),("Comoros","africa_silhouettes_02",484,1452),("Seychelles","africa_silhouettes_02",743,1452),
("Cyprus","asia_silhouettes_01",1003,408),("Bahrain","asia_silhouettes_01",224,1191),
("Sri Lanka","asia_silhouettes_02",1521,408),("Singapore","asia_silhouettes_02",743,930),("Brunei","asia_silhouettes_02",1262,930),("Indonesia","asia_silhouettes_02",1530,930,140),("East Timor","asia_silhouettes_02",1785,930,118),
("Philippines","asia_silhouettes_02",224,1191,100),("Taiwan","asia_silhouettes_02",398,1191,65),("Maldives","asia_silhouettes_02",546,1191,55),("Japan","asia_silhouettes_02",1781,1191),
("Iceland","europe_silhouettes_01",743,408),("United Kingdom","europe_silhouettes_01",1003,408,125,250),("Ireland","europe_silhouettes_01",1003,669),
("Malta","europe_silhouettes_02",1262,930),
("Australia","oceania_silhouettes",1003,408),("New Caledonia","oceania_silhouettes",1781,930),
("Guam","oceania_silhouettes",224,1191),("Northern Mariana Islands","oceania_silhouettes",484,1191),("American Samoa","oceania_silhouettes",743,1191),("Niue","oceania_silhouettes",1003,1191),("Wallis and Futuna","oceania_silhouettes",1262,1191),("Tokelau","oceania_silhouettes",1521,1191),("Cook Islands","oceania_silhouettes",1781,1191),
("Greenland","america_silhouettes_01",1781,408),("Turks and Caicos Islands","america_silhouettes_01",1003,669),
("Puerto Rico","america_silhouettes_01",484,930,125,160),("British Virgin Islands","america_silhouettes_01",743,930),("US Virgin Islands","america_silhouettes_01",1003,930),("Saint Barthélemy","america_silhouettes_01",1262,930),("Saint Martin","america_silhouettes_01",1521,930),("Anguilla","america_silhouettes_01",1781,930),
("Saba","america_silhouettes_01",224,1191),("Sint Eustatius","america_silhouettes_01",484,1191),("Montserrat","america_silhouettes_01",1262,1191),("Guadeloupe","america_silhouettes_01",1521,1191),
("Martinique","america_silhouettes_01",224,1452),("Bonaire","america_silhouettes_01",1521,1452),("Curaçao","america_silhouettes_01",1781,1452),
("Falkland Islands","america_silhouettes_02",1262,1199),("South Georgia","america_silhouettes_02",1521,1199),("Aruba","america_silhouettes_02",1781,1199),
("Madeira","africa_silhouettes_01",1262,1452),("Canary Islands","africa_silhouettes_01",1521,1452),
("Réunion","africa_silhouettes_02",1003,1452),("Mayotte","africa_silhouettes_02",1262,1452),
("Faroe Islands","europe_silhouettes_01",1262,669),
]
out={}
cache={}
for e in L:
    name,sheet,cx,ly=e[:4]; hw=e[4] if len(e)>4 else 125
    if sheet not in cache: cache[sheet]=np.asarray(Image.open(S+sheet+'.jpg').convert('L'))
    a=cache[sheet]
    x0,x1=(cx-hw)*3,(cx+hw)*3; top=e[5] if len(e)>5 else 235
    y0,y1=(ly-top)*3,(ly-25)*3
    c=a[y0:y1,x0:x1]
    m=c<170
    lab,n=ndimage.label(m)
    sizes=ndimage.sum(m,lab,range(1,n+1))
    keep=np.zeros_like(m)
    for i,s in enumerate(sizes):
        if s<6: continue
        sl=ndimage.find_objects((lab==i+1).astype(int))[0]
        if sl[0].start<=2 and (sl[0].stop-sl[0].start)<60: continue
        keep|=(lab==i+1)
    ys,xs=np.where(keep)
    if len(ys)==0: print('EMPTY',name); continue
    by0,by1,bx0,bx1=ys.min(),ys.max()+1,xs.min(),xs.max()+1
    sub=c[by0:by1,bx0:bx1].astype(float)
    alpha=np.clip((235-sub)/(235-95),0,1)
    alpha[~ndimage.binary_dilation(keep[by0:by1,bx0:bx1],iterations=3)]=0
    rgba=np.zeros(sub.shape+(4,),np.uint8); rgba[...,3]=(alpha*255).astype(np.uint8)
    im=Image.fromarray(rgba,'RGBA')
    pad=12; big=Image.new('RGBA',(im.width+2*pad,im.height+2*pad)); big.paste(im,(pad,pad))
    im=big; im.thumbnail((520,520),Image.LANCZOS)
    im.save(f'/tmp/work/crops/{name}.png',optimize=True)
    b=io.BytesIO(); im.save(b,'PNG',optimize=True); out[name]=base64.b64encode(b.getvalue()).decode()
    # warn if touching crop edge
    if by0<3 or bx0<3 or by1>c.shape[0]-3 or bx1>c.shape[1]-3: print('EDGE',name,by0,by1,bx0,bx1,c.shape)
json.dump(out,open('/tmp/work/outlines.json','w'))
print(len(out), sum(len(v) for v in out.values())//1024,'KB')
