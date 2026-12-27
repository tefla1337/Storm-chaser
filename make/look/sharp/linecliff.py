# linecliff.py <index.html in> <index.html out> : a run's line is striped orange and black where the ground under it falls 20 ft or more within about 16 ft of line, and its name says how far it falls there
import sys
s = open(sys.argv[1], encoding='utf8').read()


def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:60])
    s = s.replace(a, b)


sub("const LINES=(()=>{", """// Where a run's line goes over a cliff or a very steep pitch: the ground under it falls 6.1 m (20 ft) or more within 5.2 m of line. Points [x, height, z] about 1.5 m apart; gives each point the whole fall, in feet, of the steep stretch it is on, or 0
const DROP=Y=>{const n=Y.length,o=new Float32Array(n);for(let i=0;i<n;i++)for(let j=i+1,d=0;j<n;j++){d+=Math.hypot(Y[j][0]-Y[j-1][0],Y[j][2]-Y[j-1][2]);if(d>5.2)break;if(Math.abs(Y[j][1]-Y[i][1])>=6.1)o.fill(1,i,j+1)}for(let i=0;i<n;i++)if(o[i]){let j=i,lo=1e9,hi=-1e9;for(;j<n&&o[j];j++){lo=Math.min(lo,Y[j][1]);hi=Math.max(hi,Y[j][1])}o.fill((hi-lo)*3.28,i,j);i=j}return o};
// Said after a run's name, on hover and on a tap, once the squares its striped part lies on have loaded
const fallNote=i=>{const w=LINES.worst(i);return w?`, striped where the ground falls 20 ft or more at once (up to about ${Math.max(20,Math.round(w/5)*5)} ft in view)`:''};
const LINES=(()=>{""")
# measured on the true ground, not on the phones' lifted ribbon, and kept with the square so the words and the stripes always agree
# each square's piece remembers its place on the whole line, so a drop on the edge of two squares is seen from both
sub("a.push({id,p:c})", "a.push({id,p:c,r,k:i?i-1:0})")
sub("I=[],rated=LY().c==3;", "I=[],rated=LY().c==3,W=new Map;")
sub("+.08,p[1]]);const n0=P.length/3;Y.forEach((y,i)=>{", "+.08,p[1]]),a0=Math.max(0,q.k-5),hot=q.id>=0?DROP(q.r.slice(a0,q.k+q.p.length+5).map(p=>[p[0],ease(p[0],p[1],hAt(p[0],p[1])),p[1]])).slice(q.k-a0,q.k-a0+q.p.length):[];for(const f of hot)if(f>(W.get(q.id)||0))W.set(q.id,f);const n0=P.length/3;Y.forEach((y,i)=>{const c1=hot[i]?C(i&2?'#14100c':'#ff7a00'):c,w1=hot[i]?Math.max(wd,1.7):wd;")
sub("K.push(...c,...c);S.push(-1,wd,1,wd);", "K.push(...c1,...c1);S.push(-1,w1,1,w1);")
sub("GR.set(F,{m,k:key(F)})}", "GR.set(F,{m,k:key(F),W})}")
sub(" return{pre(){if(on)try{run()}", " const worst=id=>Math.max(0,...[...GR.values()].map(o=>o.W.get(id)||0));\n return{worst,pre(){if(on)try{run()}")
sub("tell(h[0],h[1],i<0?'':named(R.runs[i]))", "tell(h[0],h[1],i<0?'':named(R.runs[i])+fallNote(i))")
sub("n=i<0?'':named(M.R.runs[i]);", "n=i<0?'':named(M.R.runs[i])+fallNote(i);")
sub(" A dashed outline is a zone,", " Up close, parts of a run line are striped orange and black where the ground under it falls about 20 feet or more within about 15 feet of line, at the snow depth you picked: a cliff or a very steep pitch. Lines are drawn by hand and can be off by some 60 feet, so the run may go around it, and a line with no stripes can still have cliffs on or near it. A dashed outline is a zone,")
sub("a few run lines are shifted up to 50 feet to follow the chute beside them", "some run lines are shifted up to 65 feet to follow the chute, or the way around, beside them")
open(sys.argv[2], 'w', encoding='utf8').write(s)
