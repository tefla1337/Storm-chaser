# Drop cliffs misread as trees (Aybars, Dec 24 2026: "i dont think the east wall at abasin has any trees on it"). trees3.py <map> -> out3/
# On steep rock the tallest return sits above the averaged ground by about the drop inside the same few meters. So a tree must stand clearly taller than the ground's own drop within 2 m.
import sys,json,os,numpy as np,scipy.ndimage as nd
from PIL import Image
m=sys.argv[1];os.makedirs('/root/w/out3',exist_ok=True);z=np.load(f'/root/w/all/{m}-z.npy');A=np.load(f'/root/w/all/{m}-can.npy');H,W=z.shape
T=np.fromfile(f'/root/w/sm/maps/{m}-trees.bin','u2').reshape(-1,3)/10;i=T[:,0].astype(int).clip(0,W-1);j=T[:,1].astype(int).clip(0,H-1)
P=np.load(f'/root/w/all/{m}-photo.npy').astype('f4');N=nd.uniform_filter(np.asarray(Image.fromarray((P[3]-P[0])/(P[3]+P[0]+1)).resize((W,H),1)),5)
rel=np.maximum(nd.maximum_filter(z,5)-nd.minimum_filter(z,5),.3);r=T[:,2]/rel[j,i];g=N[j,i];lo=np.percentile(g,25)
drop=(r<.9)|((r<1.6)&(g<lo));k=T[~drop];(np.round(k*10).astype('<u2')).tofile(f'/root/w/out3/{m}-trees.bin')
B=np.zeros((H,W),bool);B[j[drop],i[drop]]=1;K=np.zeros((H,W),bool);K[j[~drop],i[~drop]]=1
far=nd.distance_transform_edt(~B)<nd.distance_transform_edt(~K);A=np.where(far|((A<.9*rel)&(A>0)),0,A);np.save(f'/root/w/all/{m}-can3.npy',A)
D=json.load(open('/root/w/sm/maps/data.json'))[m];rp={x[0]:x[1] for x in D['runs']}
print(m,len(T),'dropped',int(drop.sum()),'%.1f%%'%(100*drop.mean()),'cover >=3 m %.3f -> %.3f'%((np.load(f'/root/w/all/{m}-can.npy',mmap_mode='r')>=3).mean(),(A>=3).mean()));np.save(f'/root/w/out3/{m}-drop.npy',drop)
