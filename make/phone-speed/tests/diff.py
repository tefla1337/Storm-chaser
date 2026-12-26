import sys,glob,os
from PIL import Image,ImageChops,ImageStat
import numpy as np
a,b=sys.argv[1:3]
for f in sorted(glob.glob(f'out/pic-{a}/*.png')):
    g=f'out/pic-{b}/'+os.path.basename(f)
    if not os.path.exists(g):continue
    A=np.asarray(Image.open(f).convert('RGB')).astype(int);B=np.asarray(Image.open(g).convert('RGB')).astype(int)
    if A.shape!=B.shape:print(f,A.shape,B.shape);continue
    d=np.abs(A-B).max(2);print(f'{os.path.basename(f):24s} mean {d.mean():.3f}  over 8: {100*(d>8).mean():.2f}%  over 40: {100*(d>40).mean():.3f}%')
