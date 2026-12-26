from pov import *
from concurrent.futures import ProcessPoolExecutor as E
V=[(5902.5,2047.2),(5903.5,2047.6),(5904.5,2048),(5905.5,2048.6)]
def go(a):return view(a[0],a[1],1.6,299,-26,sn=1.6,f=.5)
if __name__=='__main__':
    o=Image.new('RGB',(1290,1090));o.paste(Image.open('/mnt/user-data/uploads/1dc1bd02-image.png').convert('RGB').resize((640,366)),(0,0))
    with E(4) as p:R=list(p.map(go,V))
    for i,r in enumerate(R):o.paste(r,(645*((i+1)%2),365*((i+1)//2)))
    o.save('pov2.png')
