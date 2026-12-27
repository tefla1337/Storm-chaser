// ROCK: does this phone draw the half-meter ground and the real 3D rock? Yes, unless it has little memory or it couldn't keep up with it before.
// While the finer ground is on screen a time is kept in the browser's storage every few seconds, and taken away when the page is left or hidden. If one is
// still there when the page opens, the page was closed for it, which phones do when memory runs out. Once, moments ago (the phone opens the page again by itself),
// or a second time with no five good minutes in between, or a lost drawing context, turns the detail off for 30 days, with a button to turn it back on
const ROCK=(()=>{const small=matchMedia('(pointer:coarse)').matches,K='rock3d',now=()=>Date.now(),get=()=>{try{return JSON.parse(localStorage.getItem(K))||{}}catch(e){return{}}},put=v=>{try{localStorage.setItem(K,JSON.stringify(v))}catch(e){}};
 const able=small&&!!window.DecompressionStream&&!(navigator.deviceMemory<4);const T=(()=>{try{return sessionStorage.rk3t||=String(Math.random())}catch(e){return''}})();let r=get(),beat=0,shown=now(),at=null,was=0;
 // another tab still open leaves a fresh time too; it isn't this tab's, so it doesn't count
 if(r.live&&(r.t===T||now()-r.live>=6e3)){const quick=now()-r.live<20e3,n=(r.n||0)+1;r=quick||n>1?{off:now()}:{n};put(r)}
 if(r.off&&now()-r.off>30*864e5){r={};put(r)}
 const R={able,on:able&&!r.off,
  live(){if(beat||!R.on)return;const b=()=>{if(!document.hidden)put({n:r.n,t:T,live:now()})};b();beat=setInterval(b,4000)},
  rest(){if(beat)put(r.off?{off:r.off}:{n:r.n})},
  stop(){R.rest();clearInterval(beat);beat=0},
  // a phone may drop the drawing of a page that was in the background, so only a loss while in use counts
  lost(){if(!R.on||!beat||document.hidden||now()-shown<8000)return;clearInterval(beat);beat=0;R.on=false;r={off:now()};put(r);R.note(at,1)},
  note(m,has){at=m;$('rkB').hidden=!(able&&!R.on&&m&&has)}};
 $('rkO').onclick=()=>{r={};put(r);R.on=able;$('rkB').hidden=true;FINE.open()};
 if(small){document.addEventListener('visibilitychange',()=>{if(document.hidden)R.rest();else{shown=now();if(beat)put({n:r.n,t:T,live:now()})}});addEventListener('pagehide',()=>{was=beat;R.stop()});addEventListener('pageshow',e=>{if(e.persisted){shown=now();if(was)R.live()}});
  // five good minutes clear an old mark
  setInterval(()=>{if(beat&&!document.hidden&&r.n&&(R.good=(R.good||0)+1)>4)r={}},60e3)}
 return R})();window.ROCK=ROCK;
