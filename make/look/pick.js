const{chromium}=require('playwright');(async()=>{const tags=['old','p6','p8','p10'],K=['copper','winterpark','abasin','steamboat','snowmass','highlands','altabird:Alta','altabird:Snowbird','jackson'];
const b=await chromium.launch({args:['--disable-gpu','--disable-3d-apis','--disable-software-rasterizer']});const out={};
await Promise.all(tags.map(async t=>{const p=await b.newPage();p.on('pageerror',e=>console.log(t,'ERR',e.message));await p.clock.setFixedTime(new Date('2026-12-24T19:30:00Z'));await p.route(/lit-|trees\.bin|\.jpg/,r=>r.request().url().includes('jpg')||r.request().url().includes('lit-')?r.continue():r.abort());
for(const k of K){await p.goto(`http://localhost:8150/${t}/maps/?m=${k}`);await p.waitForSelector('#fc button',{state:'attached',timeout:30000});await p.waitForTimeout(700);
for(const d of['2026-12-24','2026-12-25']){const r=await p.evaluate(d=>{const q=document.querySelector(`#fc [data-d="${d}"]`);if(!q)return null;q.click();return[hd.textContent,sum.textContent]},d);(out[k+' '+d]??={})[t]=r}
// made-up days: kinds 1-3 x 4 months
await p.evaluate(()=>document.querySelector('#fc [data-d="hand"]').click());
const h=await p.evaluate(()=>{const o={};const D=window.DBG;for(let y=1;y<4;y++)for(let mo=0;mo<4;mo++){D(`st.y=${y};st.s=0;st.mo=${mo};draw()`);o[y+'-'+mo]=sum.textContent}return o});for(const x in h)(out[k+' made '+x]??={})[t]=h[x]}}));
require('fs').writeFileSync('pick.json',JSON.stringify(out,null,1));await b.close()})()
