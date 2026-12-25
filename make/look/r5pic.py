import numpy as np,json,scipy.ndimage as nd,sys
from PIL import Image,ImageDraw
m,X,Y,w,h,k,o=sys.argv[1],*map(float,sys.argv[2:7]),sys.argv[7]
q=np.load(f'/tmp/r5-{m}.npz');g=q['g'];gy,gx=np.gradient(nd.gaussian_filter(g,.6));n=np.sqrt(gx**2+gy**2+1);a,b=int(X-q['x']),int(Y-q['y']);im=Image.fromarray(np.clip((gx*.6+.65+gy*.5)/n*215,0,255).astype('u1')).convert('RGB').crop((a,b,a+int(w),b+int(h))).resize((int(w*k),int(h*k)));d=ImageDraw.Draw(im)
R=json.load(open('/root/w/sm/maps/data.json'))[m]['runs'];N=json.load(open(f'/root/w/runs/{m}.json'))
for i,r in enumerate(R):
    for p,c in((r[1],(220,30,30)),(N.get(str(i),''),(20,90,240))):
        for s in p.split('M'):
            if s:
                L=[tuple((float(v)-o_)*k for v,o_ in zip(t.replace('Z','').split(),(X,Y))) for t in s.replace('Z','').split('L')];d.line(L,fill=c,width=3)
                if c[0]==220:d.text((L[len(L)//2][0]+6,L[len(L)//2][1]),r[0],fill=(0,0,0))
im.save(o)
