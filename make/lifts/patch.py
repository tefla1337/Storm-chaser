# patch.py <index.html> : lifts hang on their own measured cables (data.json, a lift's 4th field) instead of a rope pulled tight over the ground. Run once
import sys
f=sys.argv[1];t=open(f,encoding='utf8',newline='').read()
def cut(a,b,new):
    global t;i=t.index(a);assert t.count(a)==1,a[:60];j=t.index(b,i);t=t[:i]+new+t[j:]
cut(" // Jackson's towers and stations stand where"," const low=l=>",""" // A lift's 4th field in data.json is its own cable: [[x, height, z, r], ...], a tower or station each, the span up to it hanging as a rope of curve radius r (make/lifts: read from the laser scans, all in meters).
 // A lift without it is drawn from its line on the ground, 30 feet up (gondolas 40), so that a new one is never hung from hill to hill. TINY: small base lifts left out of the snowfall view
""")
cut("const lp=LP[li]=[],tw=TOWERS[M.m]?.[l[0]];if(tw){","\n  const g=new THREE.BufferGeometry;g.setAttribute('position'","""const lp=LP[li]=[],foot=p=>seg([p[0],hBase(p[0],p[2])-2,p[2]],[p[0],p[1],p[2]]);let T=l[3];
   if(!T){const q=l[1].match(/-?[\\d.]+/g).map(Number),up=/gondola/i.test(l[2])?12:/bar|platter/i.test(l[2])?6:9;T=[];for(let i=0;i<q.length;i+=2){const n=i?Math.max(1,Math.round(Math.hypot(q[i]-q[i-2],q[i+1]-q[i-1])/60)):1;for(let j=1;j<=n;j++){const x=i?q[i-2]+(q[i]-q[i-2])*j/n:q[0],z=i?q[i-1]+(q[i+1]-q[i-1])*j/n:q[1];T.push([x,hBase(x,z)+up,z,1500])}}}
   T.forEach((b,i)=>{foot(b);if(!i){lp.push(b.slice(0,3));return}const a=T[i-1],L=Math.hypot(b[0]-a[0],b[2]-a[2]),n=Math.max(1,Math.ceil(L/12));for(let j=1;j<=n;j++){const u=j/n,p=[a[0]+(b[0]-a[0])*u,a[1]+(b[1]-a[1])*u-L*L/2/b[3]*u*(1-u),a[2]+(b[2]-a[2])*u];seg(lp[lp.length-1],p);lp.push(p)}})}""")
open(f,'w',encoding='utf8',newline='').write(t);print('patched')
