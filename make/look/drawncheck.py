# drawn squares: do heights agree along shared edges, how much rock changed. drawncheck.py <new> <old> <map>...
import sys,json,glob,os,numpy as np
from PIL import Image
new,old,*ms=sys.argv[1:]
for m in ms:
    H={};R=[]
    for f in glob.glob(f'{new}/{m}-t*-x.json'):
        d=json.load(open(f));p=f[:-6];a=np.asarray(Image.open(p+'h.png')).astype(int);H[d['i'],d['j']]=(a[...,0]*256+a[...,1])*.02+d['lo']
        k=lambda q:np.asarray(Image.open(q)).astype('f4')/255>.5 if os.path.exists(q) else np.zeros((1,1),bool)
        o=p.replace(new,old);x=k(p+'rock.webp') if d['r'] else k('');y=k(o+'rock.webp') if json.load(open(o+'x.json'))['r'] else k('');R.append((x.mean(),y.mean()))
    e=[np.abs(h[:,-1]-H[i+1,j][:,0]).max() for (i,j),h in H.items() if (i+1,j) in H and h.shape[0]==H[i+1,j].shape[0]]+[np.abs(h[-1]-H[i,j+1][0]).max() for (i,j),h in H.items() if (i,j+1) in H and h.shape[1]==H[i,j+1].shape[1]]
    R=np.array(R);print(m,len(H),'squares, worst edge step %.2f m, middle %.2f;'%(max(e),np.median(e)),'rock share new %.4f old %.4f'%tuple(R.mean(0)),'largest change in a square %.4f'%np.abs(R[:,0]-R[:,1]).max())
