import json, math, sys
from shapely.geometry import shape, box
from shapely.ops import unary_union
from shapely import affinity
from PIL import Image, ImageDraw
d=json.load(open('/tmp/ne/ne10.geojson'))['features']
ITEMS={"cayman-islands":(["Cayman Islands"],None),"french-polynesia":(["French Polynesia"],None),"pitcairn-islands":(["Pitcairn Islands"],None),
"norfolk-island":(["Norfolk Island"],None),"jersey":(["Jersey"],None),"guernsey":(["Guernsey"],None),"isle-of-man":(["Isle of Man"],None),
"aland-islands":(["Aland"],None),"saint-pierre-and-miquelon":(["Saint Pierre and Miquelon"],None),"saint-helena":(["Saint Helena"],(-5.9,-16.1,-5.5,-15.8)),
"christmas-island":(["Indian Ocean Territories"],(105.5,-10.7,105.8,-10.3)),"cocos-keeling-islands":(["Indian Ocean Territories"],(96.7,-12.3,97.0,-11.7)),
"british-indian-ocean-territory":(["British Indian Ocean Territory"],None),"bermuda":(["Bermuda"],None)}
for slug,(names,clip) in ITEMS.items():
    g=unary_union([shape(f['geometry']) for f in d if f['properties']['ADMIN'] in names])
    if clip: g=g.intersection(box(*clip))
    polys=list(g.geoms) if hasattr(g,'geoms') else [g]
    if max(p.bounds[2] for p in polys)-min(p.bounds[0] for p in polys)>180:
        polys=[affinity.translate(p,360) if p.centroid.x<0 else p for p in polys]
    minx=min(p.bounds[0] for p in polys);maxx=max(p.bounds[2] for p in polys);miny=min(p.bounds[1] for p in polys);maxy=max(p.bounds[3] for p in polys)
    c=math.cos(math.radians((miny+maxy)/2)); S=2000; pad=40
    w=(maxx-minx)*c; h=(maxy-miny); k=(S-2*pad)/max(w,h)
    W_,H_=int(w*k+2*pad),int(h*k+2*pad)
    im=Image.new('L',(W_,H_),0); dr=ImageDraw.Draw(im)
    for p in polys:
        if p.geom_type!='Polygon': continue
        pts=[((x-minx)*c*k+pad,(maxy-y)*k+pad) for x,y in p.exterior.coords]
        xs=[q[0] for q in pts];ys=[q[1] for q in pts]
        if max(max(xs)-min(xs),max(ys)-min(ys))<36:
            cx_,cy_=(max(xs)+min(xs))/2,(max(ys)+min(ys))/2
            dr.ellipse([cx_-16,cy_-16,cx_+16,cy_+16],outline=255,width=7)
        else: dr.polygon(pts,fill=255,outline=255,width=10)
        for r in p.interiors: dr.polygon([((x-minx)*c*k+pad,(maxy-y)*k+pad) for x,y in r.coords],fill=0)
    im=im.resize((max(1,W_//4),max(1,H_//4)),Image.LANCZOS)
    out=Image.new('RGBA',im.size,(0,0,0,0)); out.putalpha(im)
    out.save(f'img/{slug}.png',optimize=True); print(slug,out.size)
