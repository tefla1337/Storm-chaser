# even.py <in> <out> : the half-meter heights come in 5 cm steps, which shows as a faint weave in low light. Each height may move by half a step, so the steps are smoothed out within what they could really have been
import sys
t=open(sys.argv[1],encoding='utf-8').read()
def sub(a,b,n=1):
    global t
    assert t.count(a)==n,(t.count(a),a[:100]);t=t.replace(a,b)
sub("+(D[(j*n+i)*4]-128)*.05}}\n","+(D[(j*n+i)*4]-128)*.05}}\n  {const O=H.slice();for(let p=0;p<4;p++){if(!await ok())return;const f=p&1;for(let y=1;y<m-1;y++){const j=f?m-1-y:y;for(let x=1,k=j*n+(f?n-2:1),s=f?-1:1;x<n-1;x++,k+=s){const v=H[k]*.2+(H[k-1]+H[k+1]+H[k-n]+H[k+n])*.2,o=O[k];H[k]=v>o+.026?o+.026:v<o-.026?o-.026:v}}}}\n")
open(sys.argv[2],'w',encoding='utf-8').write(t);print('even ok')
