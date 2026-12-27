# height.py <storm maps page in> <page out> [--test]: new snow by height from measured heights (new-snow-height/RULE.md). Every edit must match exactly once.
import sys
s=open(sys.argv[1],encoding='utf-8').read();test='--test' in sys.argv
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
O='OLDH?{...BD.maps[st.m],curve:0}:BD.maps[st.m]' if test else 'BD.maps[st.m]'
r('E=ft=>Math.min(1.6,Math.max(.4,1+B.g*(ft-B.ref)/1000)),avg=','E=rise(B),avg=')
r('// Inches everywhere = the model','''// Snow at a height against the rest of the mountain: straight lines between measured heights and flat above the last (curve); elsewhere a steady rate
const rise=B=>{const c=B.curve;if(!c)return ft=>Math.min(1.6,Math.max(.4,1+B.g*(ft-B.ref)/1000));return ft=>{let i=1;while(i<c.length-1&&ft>c[i][0])i++;const[a,p]=c[i-1],[b,q]=c[i];return Math.max(.2,p+(q-p)*(Math.min(ft,c[c.length-1][0])-a)/(b-a))}};
// Inches everywhere = the model''')
r('about 29% more per 1,000 feet at Jackson, 14% at Alta. Copper’s rate, 5%, is the shakiest, because height explains little there.','about 14% more per 1,000 feet at Alta. Copper’s rate, 5%, is the shakiest, because height explains little there. Jackson follows its own four snow stakes instead: over 26 winters the middle of the mountain got 83% of Rendezvous Bowl’s snow and the base 35%.')
r("None of it has been checked against snow measured here.'","'+(st.m=='jackson'?'The spread by height comes from four snow stakes on this mountain; one storm can differ a lot.':'None of it has been checked against snow measured here.')")
if test:
    r('const F_=F,SV=','let OLDH=0;const F_=F,SV=')
    r("{w,h,z,q}=G,B=BD.maps[st.m],n=w*h","{w,h,z,q}=G,B="+O+",n=w*h")
    r("BD.ends[k],BD.made].join()","BD.ends[k],BD.made,OLDH].join()")
    r("Date.parse(BD.ends[k])>Date.now()&&","")
    r("old=(Date.now()-Date.parse(BD.made))/36e5","old=0")
    r("' No wind counted: nothing here to say when that day’s snow falls.'","' Wind is left out here, so height is the only difference.'")
    r('<div class="tools ps" id="snc" hidden>','<div class="tools ps" id="snc" hidden><div><span class="lb">Snow by height</span><div class="seg" id="hsw"></div></div>')
    r("bar('sday',","bar('hsw',[[1,'On the live map'],[0,'Proposed']],OLDH,v=>OLDH=+v);bar('sday',")
open(sys.argv[2],'w',encoding='utf-8').write(s)
