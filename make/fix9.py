import subprocess,re,sys
H=dict(JHS=10450,AMB=11066,CAALP=11970,CAHPK=12392);src=open('/home/user/storm-chaser/pipeline/summit_wind.py').read();EL={k:int(e) for k,e in re.findall(r'"(\w+)": \("[^"]*", "[^"]*", (\d+),',src)};M=dict(JHR='JHS',JHBRG='JHS',JHTTP='JHS',ALT='AMB',CLN='AMB',HDP='AMB',CABRN='CAALP',CAELK='CAALP',CALOG='CAHPK')
import statistics as st
s=open('flowcheck.py').read().replace("for s,v in rows.items():","import pickle;pickle.dump(rows,open(f'/tmp/w/g/rows{int(NEW)}.pkl','wb'))\nfor s,v in rows.items():",1);open('/tmp/w/g/_fc.py','w').write(s)
import pickle;R={}
for a in([],['--new']):subprocess.run(['python3','_fc.py','/tmp/w/sw',*a],check=True,stdout=subprocess.DEVNULL);R|=pickle.load(open(f'rows{len(a)}.pkl','rb'))
dep={s:(EL[M[s]]-EL[s])*.3048 for s in R};rat={s:st.mean(r[2]/r[0] for r in v)/st.mean(r[5] for r in v) for s,v in R.items()}
A=[];B=[]
for s,v in R.items():
    k=st.median(rat[q] for q in R if M[q]!=M[s] and dep[q]>=150);f=1+(k-1)*min(1,max(0,dep[s]/150));a=st.mean(abs(r[0]*r[5]-r[2]) for r in v);b=st.mean(abs(r[0]*r[5]*f-r[2]) for r in v);A.append(a);B.append(b)
    print(f'{s:6} {dep[s]:4.0f} m below  measured/ours {rat[s]:.2f}  k from the others {k:.2f}  used {f:.2f}  missed {a:.1f} -> {b:.1f} mph')
print(f'all nine {st.mean(A):.1f} -> {st.mean(B):.1f} ({st.mean(B)/st.mean(A)-1:+.0%})','USED' if st.mean(B)<=.75*st.mean(A) else 'not used','; k from all',round(st.median(rat[q] for q in R if dep[q]>=150),2))
