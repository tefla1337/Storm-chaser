// run the page's own cliffs() over real files with stubbed DOM/THREE
const fs=require('fs'),zlib=require('zlib');const page=fs.readFileSync(process.argv[2],'utf8');
const s=page.indexOf(' async function cliffs(F,ok){'),e=page.indexOf("// one square's ground, rock or photo",s);const src=page.slice(s,e);
(async()=>{let OUT=0,TOT=0,NF=0,bad=0,N=0,maxn=0,maxf=0;
for(const fn of fs.readdirSync('/root/w/site5').filter(f=>f.endsWith('-cliff.bin'))){
 const [,m,i,j]=fn.match(/(\w+)-t(\d+)_(\d+)-cliff/);const raw=zlib.gunzipSync(fs.readFileSync('/root/w/site5/'+fn));
 const hl=raw.readUInt32LE(0),hd=JSON.parse(raw.subarray(4,4+hl));const exp=4+hl+Math.ceil(hd.w*hd.h/8)*2+hd.n*9+hd.n*8+hd.f*9;
 let G;class BA{constructor(a,s){this.array=a;this.itemSize=s}onUpload(){}}
 const THREE={BufferGeometry:class{constructor(){this.a={};G=this}setAttribute(k,v){this.a[k]=v}setIndex(v){this.index=v}},BufferAttribute:BA,DataTexture:class{},Vector3:class{constructor(x,y,z){this.x=x;this.y=y;this.z=z}set(){}},Sphere:class{constructor(c,r){this.c=c;this.r=r}},Vector4:class{},Vector2:class{},ShaderMaterial:class{constructor(o){Object.assign(this,o)}clone(){return new THREE.ShaderMaterial({...this})}},Mesh:class{}};
 const M={R:{w:1e4,h:1e4}},w=hd.w,h=hd.h;const F={i:+i,j:+j,x:i*768,y:j*768,w,h,rk:{width:w*2,height:h*2,getContext:()=>({getImageData:()=>({data:new Uint8Array(w*h*16)})})},cb:new Uint8Array(fs.readFileSync('/root/w/site5/'+fn)).buffer,H5:new Float32Array((w*2+1)*(h*2+1)),fm:{},mat:{uniforms:{}}};
 const f=new Function('S','M','THREE','fetch','window','hBase','mat','scene','hour','ask','oncliff',src+'return cliffs');
 await f({m},M,THREE,async()=>({ok:true,arrayBuffer:async()=>fs.readFileSync('/root/w/site5/'+fn).buffer.slice(0)}),{DecompressionStream},()=>3,{vertexShader:'{}',fragmentShader:''},{add(){}},()=>{},()=>{},null)(F,async()=>true);
 const I=G.index.array,P=G.a.position.array,n=hd.n;{const b=G.boundingSphere;let o=0,far=0;for(let k=0;k<n;k++){for(const e of[0,3]){const d=Math.hypot(hd.lo[0]+P[k*4]*hd.st-b.c.x,hd.lo[1]+P[k*4+2]*hd.st+e-b.c.y,hd.lo[2]+P[k*4+1]*hd.st-b.c.z);if(d>b.r+.01){o++;break}}}OUT+=o;TOT+=n;if(o)NF++}let mx=0;for(const v of I)if(v>mx)mx=v;let x0=1e9,x1=-1e9,z0=1e9,z1=-1e9;for(let k=0;k<n;k++){const x=hd.lo[0]+P[k*4]*hd.st-F.x,z=hd.lo[2]+P[k*4+1]*hd.st-F.y;x0=Math.min(x0,x);x1=Math.max(x1,x);z0=Math.min(z0,z);z1=Math.max(z1,z)}
 N++;maxn=Math.max(maxn,n);maxf=Math.max(maxf,hd.f);
 if(raw.length!=exp||mx!=n-1||x0<-10||z0<-10||x1>w+10||z1>h+10){bad++;console.log(fn,raw.length-exp,mx,n,x0,x1,z0,z1,w,h)}
}console.log('files',N,'bad',bad,'maxn',maxn,'maxf',maxf,'| vertices outside their limit',OUT,'of',TOT,'in files',NF)})();
