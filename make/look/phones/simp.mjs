import fs from 'fs';import{createRequire}from'module';const{MeshoptSimplifier:S,MeshoptEncoder:E}=await import('meshoptimizer');await S.ready;await E.ready;
const[,,k,e]=process.argv,wt=+(process.env.WT||.03),f=x=>{const b=fs.readFileSync(`/tmp/${k}.${x}`);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)};
const P=new Float32Array(f('p')),C=new Float32Array(f('c')),I=new Uint32Array(f('i'));const n=P.length/3;
// sun and sky at each corner count a little, so shadow edges on the rock stay put
const A=new Float32Array(n*4);for(let i=0;i<n;i++)for(let a=0;a<4;a++)A[i*4+a]=(C[i*8+4+a]>>4)/15;
const[J,er]=S.simplifyWithAttributes(I,P,3,A,4,[+e*wt,+e*wt,+e*wt,+e*wt].map(v=>v/1),null,0,+e,['ErrorAbsolute','LockBorder']);
const j=new Uint32Array(J),[m,u]=E.reorderMesh(j,true,true);fs.writeFileSync(`/tmp/${k}.o`,Buffer.from(j.buffer));fs.writeFileSync(`/tmp/${k}.m`,Buffer.from(m.buffer));console.log(JSON.stringify({n:u,e:er}));
