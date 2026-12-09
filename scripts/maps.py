import json, math
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union, transform
from shapely import affinity
W,H=800,500
ne10=json.load(open('/tmp/ne/ne10.geojson'))['features']
ne50=json.load(open('/tmp/ne/ne50.geojson'))['features']
QUIZ={ # quiz name -> (NE ADMIN names, region)
"Papua New Guinea":(["Papua New Guinea"],"Pacific"),"New Zealand":(["New Zealand"],"Pacific"),"Vanuatu":(["Vanuatu"],"Pacific"),
"Solomon Islands":(["Solomon Islands"],"Pacific"),"Fiji":(["Fiji"],"Pacific"),"Samoa":(["Samoa"],"Pacific"),"Tonga":(["Tonga"],"Pacific"),
"Tuvalu":(["Tuvalu"],"Pacific"),"Nauru":(["Nauru"],"Pacific"),"Kiribati":(["Kiribati"],"Pacific"),"Palau":(["Palau"],"Pacific"),
"Micronesia":(["Federated States of Micronesia"],"Pacific"),"Marshall Islands":(["Marshall Islands"],"Pacific"),
"Bahamas":(["The Bahamas"],"Caribbean"),"Cuba":(["Cuba"],"Caribbean"),"Jamaica":(["Jamaica"],"Caribbean"),"Haiti":(["Haiti"],"Caribbean"),
"Dominican Republic":(["Dominican Republic"],"Caribbean"),"Antigua and Barbuda":(["Antigua and Barbuda"],"Caribbean"),
"Saint Kitts and Nevis":(["Saint Kitts and Nevis"],"Caribbean"),"Dominica":(["Dominica"],"Caribbean"),"Saint Lucia":(["Saint Lucia"],"Caribbean"),
"Barbados":(["Barbados"],"Caribbean"),"Saint Vincent and the Grenadines":(["Saint Vincent and the Grenadines"],"Caribbean"),"Grenada":(["Grenada"],"Caribbean"),
"Trinidad and Tobago":(["Trinidad and Tobago"],"Caribbean"),
"Cape Verde":(["Cabo Verde"],"Africa & Indian Ocean"),"São Tomé and Príncipe":(["São Tomé and Principe"],"Africa & Indian Ocean"),
"Madagascar":(["Madagascar"],"Africa & Indian Ocean"),"Mauritius":(["Mauritius"],"Africa & Indian Ocean"),"Comoros":(["Comoros"],"Africa & Indian Ocean"),
"Seychelles":(["Seychelles"],"Africa & Indian Ocean"),"Maldives":(["Maldives"],"Africa & Indian Ocean"),"Sri Lanka":(["Sri Lanka"],"Asia"),
"Cyprus":(["Cyprus","Northern Cyprus","Cyprus No Mans Area"],"Europe & Mediterranean"),"Bahrain":(["Bahrain"],"Asia"),
"Singapore":(["Singapore"],"Asia"),"Brunei":(["Brunei"],"Asia"),"Indonesia":(["Indonesia"],"Asia"),"East Timor":(["East Timor"],"Asia"),
"Philippines":(["Philippines"],"Asia"),"Taiwan":(["Taiwan"],"Asia"),"Japan":(["Japan"],"Asia"),
"Iceland":(["Iceland"],"Europe & Mediterranean"),"United Kingdom":(["United Kingdom"],"Europe & Mediterranean"),"Ireland":(["Ireland"],"Europe & Mediterranean"),
"Malta":(["Malta"],"Europe & Mediterranean"),
}

EXTRA={ # name: (NE names, region, owner, clip box)
"Australia":(["Australia"],"Pacific",None,None),
"New Caledonia":(["New Caledonia"],"Pacific","France",None),
"Guam":(["Guam"],"Pacific","USA",None),"Northern Mariana Islands":(["Northern Mariana Islands"],"Pacific","USA",None),
"American Samoa":(["American Samoa"],"Pacific","USA",None),"Niue":(["Niue"],"Pacific","New Zealand",None),
"Wallis and Futuna":(["Wallis and Futuna"],"Pacific","France",None),"Tokelau":(["New Zealand"],"Pacific","New Zealand",(-173,-10,-171,-8)),
"Cook Islands":(["Cook Islands"],"Pacific","New Zealand",None),
"Greenland":(["Greenland"],"Atlantic","Denmark",None),"Turks and Caicos Islands":(["Turks and Caicos Islands"],"Caribbean","UK",None),
"Puerto Rico":(["Puerto Rico"],"Caribbean","USA",None),"British Virgin Islands":(["British Virgin Islands"],"Caribbean","UK",None),
"US Virgin Islands":(["United States Virgin Islands"],"Caribbean","USA",None),"Saint Barthélemy":(["Saint Barthelemy"],"Caribbean","France",None),
"Saint Martin":(["Saint Martin","Sint Maarten"],"Caribbean","France / Netherlands",None),"Anguilla":(["Anguilla"],"Caribbean","UK",None),
"Saba":(["Netherlands"],"Caribbean","Netherlands",(-63.3,17.58,-63.2,17.68)),"Sint Eustatius":(["Netherlands"],"Caribbean","Netherlands",(-63.02,17.45,-62.92,17.55)),
"Montserrat":(["Montserrat"],"Caribbean","UK",None),"Guadeloupe":(["France"],"Caribbean","France",(-61.9,15.8,-61.0,16.6)),
"Martinique":(["France"],"Caribbean","France",(-61.3,14.3,-60.7,14.95)),"Bonaire":(["Netherlands"],"Caribbean","Netherlands",(-68.5,11.9,-68.1,12.35)),
"Curaçao":(["Curaçao"],"Caribbean","Netherlands",None),"Aruba":(["Aruba"],"Caribbean","Netherlands",None),
"Falkland Islands":(["Falkland Islands"],"Atlantic","UK",None),"South Georgia":(["South Georgia and the Islands"],"Atlantic","UK",(-39,-56,-34,-53.5)),
"Madeira":(["Portugal"],"Atlantic","Portugal",(-17.4,32.3,-16.2,33.2)),"Canary Islands":(["Spain"],"Atlantic","Spain",(-18.3,27.5,-13.3,29.5)),
"Réunion":(["France"],"Africa & Indian Ocean","France",(55.1,-21.5,55.9,-20.8)),"Mayotte":(["France"],"Africa & Indian Ocean","France",(44.9,-13.1,45.4,-12.6)),
"Faroe Islands":(["Faroe Islands"],"Atlantic","Denmark",None),
"Bermuda":(["Bermuda"],"Atlantic","UK",None),
"Cayman Islands":(["Cayman Islands"],"Caribbean","UK",None),
"French Polynesia":(["French Polynesia"],"Pacific","France",None),
"Pitcairn Islands":(["Pitcairn Islands"],"Pacific","UK",None),
"Norfolk Island":(["Norfolk Island"],"Pacific","Australia",None),
"Jersey":(["Jersey"],"Europe & Mediterranean","UK (Crown Dependency)",None),
"Guernsey":(["Guernsey"],"Europe & Mediterranean","UK (Crown Dependency)",None),
"Isle of Man":(["Isle of Man"],"Europe & Mediterranean","UK (Crown Dependency)",None),
"Åland Islands":(["Aland"],"Europe & Mediterranean","Finland",None),
"Saint Pierre and Miquelon":(["Saint Pierre and Miquelon"],"Atlantic","France",None),
"Saint Helena":(["Saint Helena"],"Atlantic","UK",(-5.9,-16.1,-5.5,-15.8)),
"Christmas Island":(["Indian Ocean Territories"],"Africa & Indian Ocean","Australia",(105.5,-10.7,105.8,-10.3)),
"Cocos (Keeling) Islands":(["Indian Ocean Territories"],"Africa & Indian Ocean","Australia",(96.7,-12.3,97.0,-11.7)),
"British Indian Ocean Territory":(["British Indian Ocean Territory"],"Africa & Indian Ocean","UK",None),
}
QUIZ={k:(v[0],v[1],None,None) for k,v in QUIZ.items()}
QUIZ.update(EXTRA)
def geom(feats,names): return unary_union([shape(f['geometry']) for f in feats if f['properties']['ADMIN'] in names])
def merc(lon,lat):
    lat=max(min(lat,85),-85)
    return math.radians(lon), math.log(math.tan(math.pi/4+math.radians(lat)/2))
def inv(x,y): return math.degrees(x), math.degrees(2*math.atan(math.exp(y))-math.pi/2)
def shiftlon(g,clon):
    # move polygons by 360 to be near clon
    polys=list(g.geoms) if isinstance(g,MultiPolygon) else [g]
    out=[]
    for p in polys:
        c=p.centroid.x
        if c-clon>180: p=affinity.translate(p,-360)
        elif clon-c>180: p=affinity.translate(p,360)
        out.append(p)
    return out
def ring_path(coords,tf):
    pts=[tf(x,y) for x,y in coords]
    s='M'+'L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'Z'
    return s,pts
def area(pts):
    return abs(sum(pts[i][0]*pts[i-1][1]-pts[i-1][0]*pts[i][1] for i in range(len(pts))))/2
def poly_path(polys,tf,minA):
    out=[]
    for p in polys:
        if p.is_empty: continue
        for pp in (p.geoms if hasattr(p,'geoms') else [p]):
            if pp.geom_type!='Polygon': continue
            s,pts=ring_path(pp.exterior.coords,tf)
            if area(pts)<minA: continue
            out.append(s)
            for r in pp.interiors:
                s2,p2=ring_path(r.coords,tf)
                if area(p2)>=minA: out.append(s2)
    return ''.join(out)
res={}
allnames10=[f['properties']['ADMIN'] for f in ne10]
for q,(adm,region,owner,clip) in QUIZ.items():
    for a in adm: assert a in allnames10,a
    t=geom(ne10,adm)
    if clip: t=t.intersection(box(*clip))
    excl=set() if clip else set(adm)
    polys=list(t.geoms) if isinstance(t,MultiPolygon) else [t]
    lons=[p.centroid.x for p in polys]
    shift = (max(lons)-min(lons))>180
    if shift:
        polys=[affinity.translate(p,360) if p.centroid.x<0 else p for p in polys]
    tg=unary_union(polys)
    minx,miny,maxx,maxy=tg.bounds
    clon=(minx+maxx)/2
    x0,y0=merc(minx,miny); x1,y1=merc(maxx,maxy)
    bw,bh=(x1-x0),(y1-y0)
    vw=max(bw*2.4, bh*2.4*W/H, math.radians({"Pacific":50,"Africa & Indian Ocean":30}.get(region,24)))
    if bw>math.radians(25) or bh>math.radians(15): vw=max(bw*1.45,bh*1.45*W/H)
    SP={"Bermuda":42,"French Polynesia":75,"Pitcairn Islands":80,"Saint Helena":55,"British Indian Ocean Territory":50,"Cocos (Keeling) Islands":45,"Christmas Island":40,"Norfolk Island":50}
    if q in SP: vw=max(vw,math.radians(SP[q]))
    vh=vw*H/W
    cx=(x0+x1)/2; cy=(y0+y1)/2
    k=W/vw
    tf=lambda X,Y:((merc(X,Y)[0]-cx)*k+W/2, H/2-(merc(X,Y)[1]-cy)*k)
    lon0,lat0=inv(cx-vw/2,cy-vh/2); lon1,lat1=inv(cx+vw/2,cy+vh/2)
    lon0+=0; 
    vb=box(lon0-1,lat0-1,lon1+1,lat1+1)
    span=lon1-lon0
    tol=span/W*0.6
    ctx_src = ne10 if span<40 else ne50
    land=[]; labels=[]
    for f in ctx_src:
        if f['properties']['ADMIN'] in excl: continue
        g=shape(f['geometry'])
        for p in shiftlon(g,clon):
            if not p.intersects(vb): continue
            c=p.intersection(vb).simplify(tol,preserve_topology=False)
            if not c.is_empty: land.append(c)
    # labels from ne50 props
    cand=[]
    for f in ne50:
        P=f['properties']
        if P['ADMIN'] in adm: continue
        lx,ly=P['LABEL_X'],P['LABEL_Y']
        if lx-clon>180: lx-=360
        elif clon-lx>180: lx+=360
        X,Y=tf(lx,ly)
        g=shape(f['geometry']).simplify(tol)
        parts=shiftlon(g,clon)
        if not (30<X<W-30 and 20<Y<H-20):
            inner=box(*inv(cx-vw/2+vw*0.06,cy-vh/2+vh*0.06),*inv(cx+vw/2-vw*0.06,cy+vh/2-vh*0.06))
            vis=[p.intersection(inner) for p in parts if p.intersects(inner)]
            vis=[v for v in vis if not v.is_empty]
            if not vis: continue
            big=max(vis,key=lambda v:v.area)
            bb_=big.bounds; (p1,p2),(p3,p4)=tf(bb_[0],bb_[1]),tf(bb_[2],bb_[3])
            if abs(p3-p1)*abs(p4-p2)<4000: continue
            rp=big.representative_point(); X,Y=tf(rp.x,rp.y)
        if True:
            a=0
            for p in parts:
                if p.intersects(vb):
                    b=p.intersection(vb).bounds
                    (ax,ay),(bx,by)=tf(b[0],b[1]),tf(b[2],b[3])
                    a+=abs(bx-ax)*abs(by-ay)
            cand.append((a,X,Y,P['NAME']))
    cand.sort(reverse=True)
    (q0,q1),(q2,q3)=tf(minx,miny),tf(maxx,maxy)
    boxes=[(min(q0,q2)-16,min(q1,q3)-16,max(q0,q2)+16,max(q1,q3)+16)] if max(abs(q2-q0),abs(q3-q1))<60 else []
    for a,X,Y,n in cand:
        if a<(2 if region=="Pacific" else 60): continue
        fs=13 if a>20000 else 12 if a>3000 else 11
        w=len(n)*fs*0.56; h=fs+2
        bb=(X-w/2,Y-h/2,X+w/2,Y+h/2)
        if any(not(bb[2]<o[0] or bb[0]>o[2] or bb[3]<o[1] or bb[1]>o[3]) for o in boxes): continue
        boxes.append(bb); labels.append([round(X),round(Y),n,fs])
        if len(labels)>=14: break
    tparts=[p.simplify(tol*0.5,preserve_topology=True) for p in polys]
    tpath=poly_path(tparts,tf,0.0)
    lpath=poly_path(land,tf,0.4)
    (bx0,by0),(bx1,by1)=tf(minx,miny),tf(maxx,maxy)
    tw,th=abs(bx1-bx0),abs(by1-by0)
    mk=None
    if max(tw,th)<60:
        mk=[[round((bx0+bx1)/2,1),round((by0+by1)/2,1),round(max(tw,th)/2+14,1)]]
    else:
        # ring each small, separate cluster of islands so scattered atolls show up
        pts=[]
        for p in polys:
            b=p.bounds; (a1,a2),(b1,b2)=tf(b[0],b[1]),tf(b[2],b[3])
            if max(abs(b1-a1),abs(b2-a2))<5: pts.append(((a1+b1)/2,(a2+b2)/2))
        cl=[]
        for x,y in pts:
            for c in cl:
                if (c[0]-x)**2+(c[1]-y)**2<18**2: break
            else: cl.append((x,y))
        if cl: mk=[[round(x,1),round(y,1),7] for x,y in cl]
    res[q]=dict(region=region,owner=owner,land=lpath,target=tpath,labels=labels,marker=mk,
                rect=[round(lon0,2),round(lat0,2),round(lon1,2),round(lat1,2)])
    print(q, len(lpath)//1024,'KB', len(labels), round(span))
json.dump(res,open('/tmp/work/maps.json','w'),ensure_ascii=False,separators=(',',':'))
# world inset
wl=json.load(open('/tmp/ne/ne110.geojson'))['features']
paths=[]
for f in wl:
    g=shape(f['geometry']).simplify(0.6)
    for p in (g.geoms if hasattr(g,'geoms') else [g]):
        pts=[((x+180)/360*360, (90-y)/180*180) for x,y in p.exterior.coords]
        if len(pts)<4: continue
        paths.append('M'+'L'.join(f'{x:.0f},{y:.0f}' for x,y in pts)+'Z')
open('/tmp/work/world.txt','w').write(''.join(paths))
import os; print(os.path.getsize('/tmp/work/maps.json')//1024,'KB maps;', os.path.getsize('/tmp/work/world.txt')//1024,'KB world')
