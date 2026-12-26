# moretrees.py <page in> <page out>: a longer tree list on phones. Over 240,000 trees, phones leave out those under 20 ft that stand within about 40 ft of a taller one, so they draw about as many as before and every tree on an open slope stays
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def r(a,b):
    global t
    assert t.count(a)==1,(t.count(a),a);t=t.replace(a,b)
r("cap=small?Math.min(1,945e3/raw.length):1;","const few=small&&raw.length>72e4,fw=(M.R.w/8|0)+3,tall=few?new Uint8Array(fw*((M.R.h/8|0)+3)):null,fc=i=>(raw[i+1]/80|0)*fw+fw+(raw[i]/80|0)+1;if(few)for(let i=0;i<raw.length;i+=3)if(raw[i+2]>=60)for(let c=fc(i)-fw,k=0;k<3;k++,c+=fw)tall[c-1]=tall[c]=tall[c+1]=1;cap=small&&!few?Math.min(1,945e3/raw.length):1;")
r("for(let i=0;i<raw.length;i+=3){const k=(raw[i]/2500|0)","for(let i=0;i<raw.length;i+=3){if(few&&raw[i+2]<60&&tall[fc(i)])continue;const k=(raw[i]/2500|0)")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('moretrees ok')
