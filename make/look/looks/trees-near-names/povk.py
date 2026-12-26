from pov import *
from concurrent.futures import ProcessPoolExecutor as E
V=[(1222,3664,222,22),(1228,3668,228,20),(1234,3672,236,18),(1222,3656,212,20)]
def go(a):return view(a[0],a[1],1.6,a[2],a[3],sn=1.6,f=.75)
if __name__=='__main__':
    o=Image.new('RGB',(1290,730))
    with E(4) as p:R=list(p.map(go,V))
    for i,r in enumerate(R):o.paste(r,(645*(i%2),365*(i//2)))
    o.save('povk.png')
