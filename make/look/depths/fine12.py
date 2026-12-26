# half-meter heights on steep ground for one mountain and depth. fine12.py <map> <state> <part> <parts>. Same steps as desktop/mkfine.py, the snow from light12.py
import sys,os;os.environ['OMP_NUM_THREADS']='1';sys.path[:0]=['/root/w/src','/mnt/project-files/sharper-terrain/desktop-ground'];import lib;from lib import *;from PIL import ImageDraw
m,v,k,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]);F=f'/root/w/dd/{m}-{v}/';os.environ['STATE']=v;R0='/root/w/';s=open(R0+'src/light12.py').read()
d=dict(np=np,nd=nd,os=os,json=json,math=math,m=m,R0=R0,cut=cut,Image=Image,ImageDraw=ImageDraw,z=np.load(R0+f'all/{m}-z.npy',mmap_mode='r'),__file__=R0+'src/light12.py');exec(s[s.index('import sys as _s'):s.index('L=open(R0+')],d)
fn=lambda a:np.pad(a[:-1,:-1],((0,-(a.shape[0]-1)%32),(0,-(a.shape[1]-1)%32)));block=lambda a,B,f:(lambda h,w:f(a.reshape(h//B,B,w//B,B),(1,3)))(*a.shape)
for i,j in sorted(TL(m))[k::n]:
    x=json.load(open(F+f'{m}-t{i}_{j}-x.json'));w,h,lo=x['w'],x['h'],x['lo'];g=np.load(f'/root/w/gd/{m}-{i}_{j}.npy');B0=(i*768-60,j*768-60,i*768-60+w+120,j*768-60+h+120);g=d['debush'](g,*B0)[0] if m in('highlands','snowmass') else g;f=g+d['lay'](g,*B0)[0];a=np.asarray(Image.open(F+f'{m}-t{i}_{j}-h.png')).astype('f8');L=((a[...,0]*256+a[...,1])*.02+lo).astype('f4')
    mine=nd.uniform_filter(f,4,origin=0)[M:M+h*2+1:4,M:M+w*2+1:4];k2=nd.uniform_filter(f,2,origin=0)[M:M+h*2+1,M:M+w*2+1];U=up(L,4);r=k2-up(mine-L,4)-U;H,W=r.shape;print(m,v,i,j,'off %.3f'%abs(mine-L).max(),end=' ')
    B=64;on=np.pad(np.abs(r[:-1,:-1])>.25,((0,-(H-1)%B),(0,-(W-1)%B)));on=block(on.astype('f4'),B,np.mean)>.003;on=np.repeat(np.repeat(on,B,0),B,1);on=np.pad(on,((0,1),(0,1)),'edge')[:H,:W];q=nd.gaussian_filter(nd.binary_erosion(on,iterations=6,border_value=1).astype('f4'),3);q[q<.01]=0
    if not on.any():print('nothing steep');continue
    c=np.clip(np.rint(r*q/.05)+128,0,255).astype('u1');fi=U+(c.astype('f4')-128)*.05;e4=np.abs(fi-up(fi[::4,::4],4));e2=np.abs(fi-up(fi[::2,::2],2));b4=block(fn(e4),32,lambda x,a:np.percentile(x,99,axis=a));b2=block(fn(e2),32,lambda x,a:np.percentile(x,99,axis=a));s=np.where(b4<.12,4,np.where(b2<.12,2,1));t=''.join(map(str,s.ravel()))
    if len(t)-t.count('4')<12:print('too few');continue
    Image.fromarray(c).convert('RGB').save(F+f'{m}-t{i}_{j}-fine.webp',lossless=True,quality=60,method=3);json.dump(t,open(F+f'{m}-f{i}_{j}.json','w'));print('fine',(s==1).sum(),(s==2).sum(),flush=True)
