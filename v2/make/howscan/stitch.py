# the live map's own sunlit winter picture and wide picture, cut to a box
import os,json,numpy as np
from PIL import Image
M='maps/';T=json.load(open(M+'copper-tiles.json'))['t']
def cut(x0,x1,y0,y1,kind='lit-10',res=2):
    O=np.zeros(((y1-y0)*res,(x1-x0)*res,3),'u1')
    for q in T:
        i,j=q[:2];tx,ty=i*768,j*768
        if tx>=x1 or tx+768<=x0 or ty>=y1 or ty+768<=y0:continue
        im=Image.open(f'{M}copper-t{i}_{j}-{kind}.webp').convert('RGB');n=im.width/768;A=np.array(im)
        ys=np.arange(max(y0,ty)*res,min(y1,ty+768)*res);xs=np.arange(max(x0,tx)*res,min(x1,tx+768)*res)
        O[np.ix_(ys-y0*res,xs-x0*res)]=A[np.ix_(np.clip(((ys+.5)/res-ty)*n,0,A.shape[0]-1).astype(int),np.clip(((xs+.5)/res-tx)*n,0,A.shape[1]-1).astype(int))]
    return O
if __name__=='__main__':
    Image.fromarray(cut(1120,1760,3320,3960)).save('lit.png');im=Image.open(M+'copper-lit-10.webp');print(im.size,Image.open(M+'copper-photo.jpg').size)
