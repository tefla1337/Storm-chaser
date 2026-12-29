# Where an area's name is drawn. The area's own point (x, y) is the middle of all its runs, so a name such as "High Rustler, Eagle's Nest" could sit in the woods between them.
# Rule: a name that starts with a run or bowl on the map, and whose point is over 100 m from every run the name gives, is drawn on the first of them: halfway down a line, or well inside an outline.
# Names that mean a whole side or a lift (Wildcat, Supreme, the Hobacks, Heavenly Daze side) stay in the middle of their runs, and so does Devil's Castle, whose point is on its main face (Castle Apron).
# Adds areas[i].lb = [x, y, run] for those. x and y stay as they are: the ski-day words pick the next area by them. Run after blues.py: python3 make/names.py maps/data.json maps/data.json
import json,re,sys,numpy as np
from PIL import Image,ImageDraw
from scipy import ndimage as nd
FIRST={'copper':{'Upper Enchanted Forest':'Upper Enchanted Forest'},
'winterpark':{'Long Haul, Short Haul':'Long Haul|Short Haul'},
'abasin':{'North Pole, the Notches':'North Pole|1st Notch|2nd Notch','Pallavicini':'Pali Main Street','Lenawee and Norway face':'Lenawee Face|Norway Face','West Wall, Slalom Slope':'West Wall|Slalom Slope','The Beavers':'Beaver Bowl'},
'steamboat':{'Christmas Tree Bowl, chutes':'Christmas Tree Bowl','East Face, North St Pats':'East Face|North St Pats','Shadows, Closets trees':'Shadows|Closets','Cowboy Coffee':'Cowboy Coffee'},
'highlands':{},
'altabird':{'Alta: Ballroom':'Ballroom','Alta: Baldy Chutes':'Baldy Chutes','Alta: Sunspot, Collins side of the ridge':'Sunspot',"Alta: High Rustler, Eagle's Nest":"Alf's High Rustler|Eagle's Nest",'Alta: Greeley, East Greeley':'Greeley Bowl|High Greeley|East Greeley|Greeley Hill','Alta: Race Hill':'Race Hill','Snowbird: Cirque':'Middle Cirque|Upper Cirque|Lower Cirque','Snowbird: Mineral Basin, Bookends':'Bookends Bowl','Snowbird: Gad Chutes, Barry Barry':'Gad Chutes|Barry Barry Steep','Snowbird: Pipeline, Twin Peaks side':'Pipeline Bowl','Snowbird: Bassackwards':'Middle Bassackwards'},
'jackson':{'Rendezvous Bowl':'Rendezvous Bowl',"Corbet's, Tensleep Bowl":"Corbet's Couloir|Tensleep Bowl",'Cirque and lower tram face':'Cirque|Cirque Bowl','Thunder side: Tower Three, Paintbrush':'Tower Three Chute|Paint Brush','Alta Chutes':'Alta Chute 2','Cheyenne and Laramie, Sublette':'Cheyenne Bowl|Laramie','Crags Run':'Crags Run','Amphitheater':'Amphitheater','Hanging Rock, Rendezvous Trail':'Hanging Rock|Rendezvous Trail'}}
def rings(p): return [np.array([v.split(' ') for v in s.rstrip('Zz').split('L')],float).reshape(-1,2) for s in p.split('M')[1:]]
def d(p,l): a,b=l[:-1],l[1:]; v=b-a; t=np.clip(((p-a)*v).sum(1)/np.maximum((v*v).sum(1),1e-9),0,1); return np.hypot(*(a+v*t[:,None]-p).T).min()
closed=lambda l:len(l)>3 and np.allclose(l[0],l[-1])
def inside(p,l):
    x,y=l[:-1].T; X,Y=l[1:].T; k=(y>p[1])!=(Y>p[1]); return int((p[0]<(X-x)[k]*(p[1]-y[k])/(Y-y)[k]+x[k]).sum())%2==1
def spot(L):       # an outline: the point farthest from its edge; a line: halfway down its longest piece
    O=[l for l in L if closed(l)]
    if O:
        l=max(O,key=lambda l:abs(np.dot(l[:-1,0],l[1:,1])-np.dot(l[:-1,1],l[1:,0]))); o=l.min(0)-10; w=((l.max(0)-o)/5+3).astype(int); im=Image.new('L',tuple(w)); ImageDraw.Draw(im).polygon([tuple(q) for q in (l-o)/5],fill=1)
        D=nd.distance_transform_edt(np.array(im)); j,i=np.unravel_index(D.argmax(),D.shape); return o+np.array([i,j])*5
    l=max(L,key=lambda l:np.hypot(*np.diff(l,axis=0).T).sum()); s=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; return np.array([np.interp(s[-1]/2,s,l[:,k]) for k in (0,1)])
if __name__=='__main__':
    f=sys.argv[1]; T=open(f,encoding='utf8').read(); A=json.loads(T)
    for k,F in FIRST.items():
        R={}
        for q in A[k]['runs']: R.setdefault(q[0],[]).extend(rings(q[1]))
        names={z['n'] for z in A[k]['areas']}; assert set(F)<=names,set(F)-names
        for z in A[k]['areas']:
            z.pop('lb',None); r=F.get(z['n'])
            if not r: continue
            r=r.split('|'); assert set(r)<=set(z['r']),r
            p=np.array([z['x'],z['y']],float); far=min(0 if any(closed(l) and inside(p,l) for l in R[q]) else min(d(p,l) for l in R[q]) for q in r); r=r[0]; s=spot(R[r])
            if far>100: z['lb']=[int(round(v)) for v in s]+[r]
            print(('MOVE ' if far>100 else 'keep '),k,z['n'],'->',r,'was',round(far),'m off; moves',round(float(np.hypot(*(s-p)))),'m')
    if len(sys.argv)>2: open(sys.argv[2],'w',encoding='utf8',newline='').write(json.dumps(A,separators=(',',':'),ensure_ascii='\\u' in T))
