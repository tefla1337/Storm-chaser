# openlist.py <index.html in> <index.html out> : the ski plan always goes by the resort's newest open list, also for the days ahead, and says what it left out
import sys
s = open(sys.argv[1], encoding='utf8').read()


def sub(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:70])
    s = s.replace(a, b)


# an area's scores and runs, with (up) only the runs it says yes to
sub("function through(R,a){", "function through(R,a,up){")
sub("all=a.r.map(n=>rows(R).get(n)).filter(Boolean),q=k?all.filter(hit):all;", "own=a.r.map(n=>rows(R).get(n)).filter(Boolean),all=up?own.filter(r=>up(r[0])):own,q=k?all.filter(hit):all;")
sub("if(q.length==all.length)return{...a,q};", "if(q.length==own.length)return{...a,q};")
sub("/* Where to ski, and when. Each kind of day", """// What the plan leaves out. An area with nothing open is shut. One with some runs closed is scored on the others, and is called by what's left of its name ("Corbet's,
// Tensleep Bowl" is "Tensleep Bowl" while Corbet's is closed), or "Pallavicini area" when Pallavicini is all of its name. out: what to say is missing. F: the whole area, for its closed runs and the safety line.
// A run closed on the list but open in the week before it (status.json's seen), or on hold, may be back: wind, patrol and hike-to bowls open and close by the day. It stays in the plan and is
// named as such. Only a list read at 11 am or later settles the day it is for. may: those runs; now: the ones open on the list.
const back=(R,n)=>{const s=R.st;if(s?.r[n]!='c'||Date.parse(today())-Date.parse(s.d)>7*864e5)return false;if(s.at&&(X?X.d:today())<=s.d&&mtn(Date.parse(s.at))[1]>=11)return false;return!!s.wait?.includes(n)||lately(R,n)},lately=(R,n)=>{const s=R.st;return!!s.seen?.[n]&&Date.parse(s.d)-Date.parse(s.seen[n])<=7*864e5},
 lastOpen=(R,n)=>{const d=R.st.seen?.[n];return d?` (last open ${new Date(d+'T12:00').toLocaleDateString('en-US',{month:'short',day:'numeric'})})`:''};
function opened(R,b,use){const F=through(R,b);if(!F)return null;const S=n=>R.st?.r[n],q=F.q.map(r=>r[0]),on=q.filter(S),may=use?on.filter(n=>back(R,n)):[],now=on.filter(n=>S(n)!='c'),op=on.filter(n=>S(n)!='c'||may.includes(n)),shut=use&&!op.length,z={shut,op:now,may,hope:may.length>0&&!now.length,few:use&&now.length*3<=on.length,unl:on.length<q.length,F,out:[]};
 if(shut)return{...F,...z,out:q.length<3?q:[the({nm:short(F.n)})]};if(!use||op.length==on.length)return{...F,...z};
 const off=on.filter(n=>!op.includes(n)),a=through(R,b,n=>!off.includes(n));if(q.length<3)return{...a,...z,few:false,out:off};
 const f=t=>t.toLowerCase().replace(/[^a-z0-9]/g,''),gone=p=>{let m=q.filter(n=>f(n)==f(p));if(!m.length&&P.flat().length>1&&f(p).length>3)m=q.filter(n=>f(n).endsWith(f(p))||['bowl','chute','couloir','steep','johnson'].some(x=>f(n)==f(p)+x));return m.length&&m.every(n=>off.includes(n))},pre=b.n.match(/^[^,]*: /)?.[0]||'',P=b.n.slice(pre.length).split(', ').map(p=>p.split(' and ')),cut=P.flat().filter(gone);
 if(a.q.length<3)return{...a,...z,few:false,out:cut.length?cut:['the rest of '+the({nm:short(F.n)})]};if(!cut.length)return{...a,...z};
 const left=P.map(p=>p.filter(t=>!cut.includes(t)).join(' and ')).filter(Boolean).join(', ');return{...a,...z,n:/^the easier/.test(NM[b.n])?b.n:pre+(/^([A-Z]|the |lower )/.test(left)?cap(left):P[0].join(' and ')+' area'),out:cut}}
/* Where to ski, and when. Each kind of day""")
# the newest list counts for every day in the plan, unless it is more than a week old; grooming still counts only on its own day
sub("live=R.st&&R.st.d==today(),opens=a=>{const q=a.q.map(r=>r[0]),on=q.filter(n=>R.st?.r[n]),op=on.filter(n=>R.st.r[n]!='c');return{shut:!!live&&!op.length,op,few:!!live&&op.length*3<=on.length,unl:on.length<q.length}},",
    "live=R.st&&R.st.d==today(),use=!!R.st&&Date.parse(today())-Date.parse(R.st.d)<=7*864e5,at=use?when(R):'',")
sub("const a=through(R,b);return a&&{...a,i,v:wi(a),l:lev(a),h:hard(a),nm:short(a.n),...opens(a)}", "const a=opened(R,b,use);return a&&{...a,i,v:wi(a),l:lev(a),h:hard(a),nm:short(a.n)}")
sub("C.some(a=>a.unl)?'Closed or not listed today':'Closed today'", "`Closed ${C.some(a=>a.unl)?'or not listed ':''}${at}`")
sub("say=`The resort lists nothing ${picked(R)?'with that rating ':''}as open here today.", "say=`The resort ${live?'lists':'listed'} nothing ${picked(R)?'with that rating ':''}as open here ${at}.")
sub(" else if(lx=='flat'){const T1=", " else if(!sure)say=`The resort ${live?'lists':'listed'} nothing ${picked(R)?'with that rating ':''}as open here ${at}.`;\n else if(lx=='flat'){const T1=")
sub("if((lx=='am'||lx=='pm')&&all.length&&", "if((lx=='am'||lx=='pm')&&sure&&all.length&&")
sub("`The areas that sit out of the wind are closed${", "`The areas that sit out of the wind ${live?'are':'were'} closed${")
sub("?' or not listed':''} today, and no open one stands out`", "?' or not listed':''} ${at}, and no open one stands out`")
sub("` The resort lists only ${w} as open at ${the(f)} today.`:` Only ${w} ${f.op.length>1?'are':'is'} open at ${the(f)} today.`", "` The resort ${live?'lists':'listed'} only ${w} as open at ${the(f)} ${at}.`:` Only ${w} ${f.op.length>1?live?'are':'were':live?'is':'was'} open at ${the(f)} ${at}.`")
sub(" // Safety line: wind-loaded steep runs", """ if(y==2&&G0[0].length&&!G[0].length)say=say.replace('Most of this gets','Most of what’s open gets');
 // Which areas were closed on the list but may be back, and whether one of them would be the first pick. Then what the list took out
 if(C.length<all.length){const names=t=>{const q=[...new Set(t)],n=q.length>4?3:q.length-1,z=q.some(t=>/,| and /.test(t))?';':'';return n?q.slice(0,n).join(z?'; ':', ')+z+' and '+(q.length>4?q.length-3+' more':q[n]):q[0]},soon=live&&!(X&&X.d>today()),
  tell=(q,held)=>q.length?` ${soon?'May still open':'May be back'}: ${names(q.map(the))}, ${held?'on hold':'closed'} ${soon?'on this morning’s list':at}${held?'':' but open in the week before'}.`:'',
  H=all.filter(a=>a.hope),held=H.filter(a=>!a.may.some(n=>lately(R,n))),best=first(G0),q=all.flatMap(a=>a.out);
  say+=tell(H.filter(a=>!held.includes(a)),0)+tell(held,1);if(best?.hope&&(G0[0].includes(best)||y==3)&&(lx=='flat'||!(y==2&&X&&!X.sunny||!y&&!st.s)))say+=` If the resort opens ${nam(best)}, go there first.`;
  if(q.length)say+=` Left out: ${names(q)}, closed ${C.some(a=>a.unl)?'or not listed ':''}${at}.`}
 // Safety line: wind-loaded steep runs""")
# the first pick is always a place the list has open; the list below keeps the ones that may be back in their order
sub(" // One plain sentence on top: where to start, then the nearest place that keeps\n", """ // One plain sentence on top: where to start, then the nearest place that keeps. It names only places open on the list, unless there are none
 const G0=[...G],first=G=>lx=='flat'?G[0].find(a=>a.h<4&&a.m<5)||G[0][0]:y==2?G[0][0]:y==3?G[0][0]||G[1][0]||G[2][0]:G[0][0]||G[1][0],sure=G.some(q=>q.some(a=>!a.hope));if(sure)G.forEach((q,k)=>G[k]=q.filter(a=>!a.hope));
""")
sub("tq=[...all].filter(a=>seen(a)==2&&!a.shut&&", "tq=[...all].filter(a=>seen(a)==2&&!a.shut&&!a.hope&&")
sub("filter(a=>a!=A&&!a.shut&&a.h<4", "filter(a=>a!=A&&!a.shut&&!a.hope&&a.h<4")
# the safety line still looks at every steep run, open or not
i = s.index("const load=(X?y!=3:y<2)")
j = s.index(",care=y==3?", i)
t = s[i:j]
assert t.count("all.some(a=>") == 3
s = s[:i] + t.replace("all.some(a=>", "whole.some(a=>").replace("const load=", "const whole=all.map(a=>({...a.F,v:wi(a.F)})),load=") + s[j:]
# "Morningside" is one word, not a side; "Thunder side: Paintbrush" is still the Thunder side
sub("a.nm.replace(/^The /,'the ').split(',')[0].replace(/^(?!the )(.*(blues|glades|side))$/", "a.nm.replace(/^The /,'the ').split(/[,:]/)[0].replace(/^(?!the )(.* (blues|glades|side|area))$/")
sub("const NM={", "const NM={'Lower tram face':'the lower tram face','Collins side of the ridge':'the Collins side of the ridge',")
# a card says which closed runs may be back
sub("tail=(mx.length?", "mb=x.filter(n=>back(R,n)),tail=(mb.length?` <b>May be back:</b> ${some(mb.map(n=>rb(n)+(new Set(mb.map(n=>lastOpen(R,n))).size>1?lastOpen(R,n):'')),3)}${new Set(mb.map(n=>lastOpen(R,n))).size>1?'':lastOpen(R,mb[0])}.`:'')+(mx.length?")
# an area's card still lists its closed runs
sub("(snowcat(R,a))}${st.n?", "(snowcat(R,a.F))}${st.n?")
sub("A run groomed that day can be left alone after the next storm,", "The ski plan leaves out what the newest list shows as closed, if that list is from the past week. A run that was open in the week before it, or is on hold, stays in the plan, and the plan says it may be back. A run groomed that day can be left alone after the next storm,")
open(sys.argv[2], 'w', encoding='utf8').write(s)
