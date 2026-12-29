import glob,os,numpy as np
os.makedirs('one',exist_ok=True)
for f in sorted(glob.glob('pts/*-*.npz')):
    k=os.path.basename(f)[:-4]
    if glob.glob(f'one/{k}@*'):continue
    z=np.load(f);A=z['a'];nm=list(z['names'])
    for i,n in enumerate(nm):
        a=A[A[:,7]==i][:,:4]
        if len(a)>3000:np.save(f'one/{k}@{n}.npy',a.astype('f4'))
    print(k,len(A),flush=True)
