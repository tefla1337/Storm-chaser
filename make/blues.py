# Blue-run areas by lift, plus wind, sun, trees, height and steepness for every run by itself. Run after fine.py; then rates.py --write.
# runs[i][4] = [pixels, tree %, [wind N..NW], [sun arrays for 4 dates], [low ft, high ft, median deg, steep deg]] for runs in an area.
import json,pickle,re,sys,numpy as np
from PIL import Image,ImageDraw
import subprocess
# Names of runs as on the map. Roads, traverses, access trails and parks are left out.
BL={
'copper':{'American Eagle blues':"Rhapsody|Bouncer|Frank's Fave|Main Vein|Foul Play|Fair Play|Bittersweet",'Super Bee blues':"Andy's Encore|Collage|West Encore|Copperopolis|Ptarmigan|Oh No|Home Run",'Timberline blues':"Clear Cut|Copperfield|Windsong|Tempo|Little Burn|Jacque's Pique|The Moz|Jackstraw Trees|American Flyer",'American Flyer blues':'I-Dropper|Liberty|Carefree|Lower Carefree|Union Gap'},
'winterpark':{'Winter Park side, easier runs':"Jabberwocky|March Hare|White Rabbit|Cheshire Cat|Over'N'Underwood|Larry Sale|Lower Hughes|Little Pierre|Butch's Breezeway|Lower Parkway|Dilly Dally Alley",'Looking Glass blues':'Tweedle Dum|Tweedle Dee|Rendezvous','Mary Jane, easier runs':'Mary Jane|Mary Jane Upper|Arrowhead Loop Lower|Rainbow Cut|Corona Way|Sleeper|Sleepy Hollow|Sidetrack|Rollins Ridge','Panoramic blues, lower Parsenn':'Juniper|Paintbrush|Forever Eva|Kinnikinnic|Calypso','Parsenn Bowl glades':'Lupin|Fireberry Glade|Sky Pilot'},
'abasin':{'Black Mountain blues':'Ramrod|High Noon|Noth Fork|Moose Hollow|Weasel Way','Lenawee lift blues':"Dercum's Gulch|Dragon|West Gullly|East Gully|Jamie's Face|Lenawee Parks|Gentry",'Lenawee glades':'TB Glade|Cabin Glades','Beavers and Zuma ridge blues':'Cornice Run|Knolls','Zuma Bowl blues':"Ned's Cache|Shining Light|Independence|Elk Meadows|Miner's Glade"},
'steamboat':{'Heavenly Daze side':"Heavenly Daze|Trick Roper|Big Foot|Lower Concentration|Vagabond Lower|Vagabond Upper|Betwixt|Between",'Lower mountain blues':"Vogue|Headwall|Sitz|Jess' Cut Off|Ski Daddle|Bear Claw",'Lower Sunshine blues':'Pup|Buckshot|Fawn|Sunshine Liftline Lower|Baby Powder|Ramrod|Spike|Daybreak|Lower High Noon|High Line','Storm Peak lower blues':"Buddy's Run Lower|Big Meadow|Skeeter's Run|Calf Roper|Flying Z Gulch|Wapiti|Meadow Lane|Tornado Lane|Rainbow Lower|Eclipse|Sunset|Dusk",'Burgess Creek blues':"Surprise|Blizzard|Norther|Skyline|Tower|Ego|Rudi's Run|Lightning",'Elkhead blues':"Sunnyside|Huffman's|Moonlight|Rowel|Velvet",'Pony Express, easier runs':'Chaps|Half Hitch|Lariat','Cowboy Coffee':'Cowboy Coffee'},
'snowmass':{'Elk Camp blues':"Sandy Park|Gunner's View|Bear Bottom|Grey Wolf|Bull Run|Bottoms Up|Drumstick|Funnel",'Long Shot':'Long Shot','Two Creeks blues':'East Branch|Cascade (Upper)|Cascade (Lower)|West Fork|Creekside (Upper)|Creekside (Lower)|Eddy Out','Alpine Springs blues':'Coffee Pot|Log Deck|Lodgepole|Lunkerville|Naked Lady|Slider|Turkey Trot|Granite|Galavant','Sheer Bliss blues':'Sheer Bliss|Green Cabin (Lower)|Trestle','Village side blues':"Blue Grouse|Velvet Falls (Lower)|Velvet Falls (Upper)|Hal's Hollow (Upper)|Moonshine|Ute Chute|Monkshood|Coney Glade|Lower Banzai|Hal's Hollow (Lower)|Cabin|Jack of Hearts|Pipeline"},
'highlands':{'Loge Peak blues':'Broadway|Hayden|Meadows|Wine Ridge|Heather-Bedlam','Exhibition blues':"Prospector|Prospector Gulch|Exibition|Red Onion|Nugget|Memory Lane|Riverside Dr.|Apple Strudel|Golden Barrel|Park Avenue|Midway|Grouse Grove",'Thunderbowl blues':'Golden Horn|Smuggler|Upper Jerome|Jerome|Thunderbowl'},
'altabird':{'Alta: Sugarloaf blues':"Devil's Elbow|Rollercoaster|Razor Back|Waldron's Way|Devil's Way",'Alta: Supreme blues':'Big Dipper|Sleepy Hollow|Three Bears','Alta: Collins blues':'Main Street|Meadow|Corkscrew|Strawberry|Lower Rustler|Race Course Saddle|Taint','Alta: Race Hill':'Race Hill','Snowbird: Mineral Basin blues':"Luckey Boy|Claim Jumper|Bird's Nest|Bassanova|Lupine Loop|Junior's Powder Paradise",'Snowbird: Peruvian blues':"Hubba Bubba|Middle Chip's Run|Chip's Bypass|Rothman Way|Lower Chip's|Who Dunnit",'Snowbird: Gadzoom blues':"Bicarbonate Gully|Regulator Gully|Fields Cut-Off|Lautrenoe|Upper Big Emma|Big Emma|Elbow Proper|Wilbere Ridge|Bryce's Run|Bluebell",'Snowbird: Bassackwards':'Upper Bassackwards|Middle Bassackwards|Lower Bassackwards|Lowest Bassackwards','Snowbird: Baby Thunder blues':"Lazy Susan|Tiny Tiger|Madam Annie's"},
'jackson':{'Casper blues':'Camp Ground|Croaky Point|Nez Perce|Sleeping Indian|Sundog|Easy Does It|Blacktail','Gondola blues':'Sundance|Upper Sundance|Lower Sundance|Gros Ventre|Slalom|Lander Bowl|Gannett|F.I.S. Cut|Tram Line','Teton lift blues':'Ashley Ridge|Werner|Wide Open|Kemmerer (Lower)','Apres Vous lower blues':'Hanna|Upper Hanna|Buck Run|Teewinot Gully','Amphitheater':'Amphitheater','Hanging Rock, Rendezvous Trail':'Hanging Rock|Rendezvous Trail'}}
RUN={'Grand Prix':'Grand Pr'};JOIN={'snowmass':{'Shear Bliss':'Sheer Bliss'}}   # one run under two spellings on the map
K='N NE E SE S SW W NW'.split()
def one(n):
    D=json.load(open('site/data.json'));m=D[n];X0,Y0,nx,ny,Z=json.load(open('meta.json'))[n];b=json.load(open('box.json'))[n];ox,oy=b[0]-X0,Y0-b[3]
    runs=pickle.load(open(n+'-osm.pkl','rb'))[0];g=np.load(n+'-g.npz');
    for x,y in JOIN.get(n,{}).items():
        runs[y]=runs[y]+runs[x];q=[r for r in m['runs'] if r[0]==x]
        for r in q:next(z for z in m['runs'] if z[0]==y)[1]+=r[1];m['runs'].remove(r)
    have={r[0] for r in m['runs']}
    for k,v in BL[n].items():
        v=v.split('|');bad=[x for x in v if x not in have];assert not bad,(n,k,bad)
        old=[a for a in m['areas'] if a['n']==k];a=old[0] if old else {'n':k};a['r']=v
        if not old:m['areas'].append(a)
    names=[r for r in dict.fromkeys(r for a in m['areas'] for r in a['r'])];mk={}
    for r in names:
        im=Image.new('L',(nx,ny));d=ImageDraw.Draw(im)
        for q,cl,_ in runs[RUN.get(r,r)]:
            if cl:d.polygon(q,fill=1)
            d.line(q,fill=1,width=4)
        mk[r]=np.array(im)>0
    H=np.array(Image.open(f'site/{n}-h.png')).astype('u4');h=((H[...,0]<<8)+H[...,1])*m['q']+m['lo'];sy=np.zeros_like(h);sx=np.zeros_like(h);sy[1:-1]=(h[2:]-h[:-2])/10;sx[:,1:-1]=(h[:,2:]-h[:,:-2])/10;SL=np.degrees(np.arctan(np.hypot(sx,sy)))
    P={r[0]:r[1] for r in m['runs']}
    def hgt(rs):
        im=Image.new('L',(m['nx'],m['ny']));dr=ImageDraw.Draw(im)
        for r in rs:
            for p in P[r].split('M')[1:]:
                Q=[tuple(float(v)/5 for v in x.split(' ')) for x in p.split('L')]
                if len(Q)>3 and Q[0]==Q[-1]:dr.polygon(Q,fill=1)
                dr.line(Q,fill=1,width=8)
        k=np.array(im)>0;return [int(round(float(np.percentile(h[k],p))*3.281/50)*50) for p in(3,97)]+[int(np.median(SL[k])),int(np.percentile(SL[k],90))]
    new=[a for a in m['areas'] if a['n'] in BL[n]];sets={'R'+r:mk[r] for r in names}|{'A'+a['n']:np.any([mk[r] for r in a['r']],0) for a in m['areas']}
    np.savez_compressed(f'/tmp/w/rv/{n}-sets.npz',**{str(i):v for i,v in enumerate(sets.values())});json.dump(list(sets),open(f'/tmp/w/rv/{n}-sets.json','w'))
    src=open('sun.py').read();i=src.index("    runs,_,_=pickle.load");j=src.index("    F=[];out={k:[] for k in AR}");e=src.index("    F=[np.where(TREE")
    src=src[:i]+f"    z_=np.load('/tmp/w/rv/{n}-sets.npz');AR=json.load(open('/tmp/w/rv/{n}-sets.json'));MK={{k:z_[str(q)][y0:y1,x0:x1] for q,k in enumerate(AR)}}\n"+src[j:e]+f"    json.dump(out,open('/tmp/w/rv/{n}-sun.json','w'))\n"
    src=src.replace("        F.append(np.digitize(tot,[1,2.5,4,5.5]).astype('u1'));F+=[np.digitize(hr[h],[40,250,500,750]).astype('u1') for h in range(8,17)]\n",'')
    subprocess.run([sys.executable,'-c',src,n],check=True);T=json.load(open(f'/tmp/w/rv/{n}-sun.json'))
    st=lambda q:(int(q.sum()),int(g['can'][q].mean()),[round(float(g['w'+k][q].mean()),2) for k in K])
    for r in m['runs']:
        r[4:]=[]
        if r[0] in mk:N,c,w=st(mk[r[0]]);r+=[[N,c,w,T['R'+r[0]],hgt([r[0]])]]
    dif=[]
    for a in m['areas']:
        q=sets['A'+a['n']];N,c,w=st(q)
        if a in new:
            y,x=np.nonzero(q);i=np.argmin((x-np.median(x))**2+(y-np.median(y))**2);a.update(x=int(x[i]*10+5-ox),y=int(y[i]*10+5-oy),c=c,w=w,t=T['A'+a['n']],e=hgt(a['r']))
        else:dif.append(max(abs(p-o) for p,o in zip(w,a['w'])));dif.append(abs(T['A'+a['n']][1][0]-a['t'][1][0]))
    json.dump(m,open(f'/tmp/w/rv/{n}-new.json','w'),separators=(',',':'));print(n,'new areas',len(new),'runs scored',len(names),'largest change to an old area',max(dif))
if __name__=='__main__':
    if sys.argv[1]=='merge':
        D=json.load(open('site/data.json'));[D.__setitem__(n,json.load(open(f'/tmp/w/rv/{n}-new.json'))) for n in (sys.argv[2:] or D)];json.dump(D,open('site/data.json','w'),separators=(',',':'))
    else:one(sys.argv[1])
