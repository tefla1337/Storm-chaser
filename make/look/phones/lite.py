# lite.py <map> <i_j> <target error in cm> <out.bin> [MAPS=the maps folder, WT=.03] : a lighter copy of one square's 3D rock for phones, in the same file format
import sys,gzip,json,struct,subprocess,os,numpy as np
from PIL import Image
from scipy import ndimage as nd
V=os.environ.get('MAPS','maps').rstrip('/')+'/'
def read(f):
    b=gzip.decompress(open(f,'rb').read());hl=struct.unpack('<I',b[:4])[0];h=json.loads(b[4:4+hl]);B=np.frombuffer(b,'u1');o=4+hl;k=-(-h['w']*h['h']//8);bits=B[o:o+2*k];o+=2*k;n=h['n'];P=[]
    for a in range(3):z=B[o:o+n].astype('i8')|B[o+n:o+2*n].astype('i8')<<8|B[o+2*n:o+3*n].astype('i8')<<16;P.append(np.cumsum((z>>1)^-(z&1)));o+=3*n
    C=[]
    for a in range(8):C.append(np.cumsum(B[o:o+n].astype('i8'))&255);o+=n
    m=h['f']*3;d=B[o:o+m].astype('i8')|B[o+m:o+2*m].astype('i8')<<8|B[o+2*m:o+3*m].astype('i8')<<16
    # v=hi-d ; hi grows when v==hi
    new=(d==0);hi=np.r_[0,np.cumsum(new)[:-1]];I=hi-d
    return h,bits,np.stack(P,1),np.stack(C,1),I.reshape(-1,3)
def write(f,h,bits,P,C,I):
    h=dict(h,n=len(P),f=len(I));hj=json.dumps(h).encode();o=[struct.pack('<I',len(hj)),hj,bits.tobytes()]
    three=lambda z:[(z&255).astype('u1').tobytes(),(z>>8&255).astype('u1').tobytes(),(z>>16&255).astype('u1').tobytes()]
    for a in range(3):d=np.diff(P[:,a],prepend=0);o+=three(np.where(d<0,-2*d-1,2*d))
    for a in range(C.shape[1]):o.append((np.diff(C[:,a],prepend=0)&255).astype('u1').tobytes())
    I=I.ravel();hi=np.r_[0,np.maximum.accumulate(I+1)[:-1]];o+=three(hi-I);open(f,'wb').write(gzip.compress(b''.join(o),9,mtime=0))
def drawn(m,k,h,bits):
    # where any snow depth shows rock, grown by 8 m: the page draws the faces only there
    W=h['w'];Hh=h['h'];kk=-(-W*Hh//8);a=np.unpackbits(bits[:kk])[:W*Hh].reshape(Hh,W);b=np.unpackbits(bits[kk:])[:W*Hh].reshape(Hh,W);u=np.zeros((Hh,W),bool)
    for d in['']+[x+'/' for x in sorted(os.listdir(V)) if x.startswith(m+'-d') and os.path.isdir(V+x)]:
        f=V+d+f'{m}-t{k}-rock.webp'
        if os.path.exists(f):u|=np.asarray(Image.open(f).convert('L').resize((W,Hh),Image.BILINEAR))>40
    return (u&(a>0))|(b>0)
if __name__=='__main__':
    m,k,err,out=sys.argv[1:5];err=float(err)
    h,bits,P,C,I=read(V+f'{m}-t{k}-cliff.bin')
    t=dict((f"{a[0]}_{a[1]}",a) for a in json.load(open(V+m+'-tiles.json'))['t'])[k];x0,y0=t[0]*768,t[1]*768
    D=drawn(m,k,h,bits);px=768/h['w'];R=nd.binary_dilation(D,iterations=int(np.ceil(8/px)))
    X=(h['lo'][0]+P[:,0]*h['st']-x0)/px;Y=(h['lo'][2]+P[:,1]*h['st']-y0)/px;inside=R[np.clip(Y.astype(int),0,h['h']-1),np.clip(X.astype(int),0,h['w']-1)]
    J=I[inside[I].any(1)]
    P.astype('f4').tofile(f'/tmp/{m}-{k}.p');C.astype('f4').tofile(f'/tmp/{m}-{k}.c');J.astype('u4').tofile(f'/tmp/{m}-{k}.i')
    r=json.loads(subprocess.check_output(['node',os.path.join(os.path.dirname(os.path.abspath(__file__)),'simp.mjs'),f'{m}-{k}',str(err/100/h['st'])]))
    J=np.fromfile(f'/tmp/{m}-{k}.o','u4').reshape(-1,3);mp=np.fromfile(f'/tmp/{m}-{k}.m','u4');nw=np.zeros(r['n'],int);ok=mp<4294967295;nw[mp[ok]]=np.nonzero(ok)[0]
    write(out,h,bits,P[nw],C[nw],J);a=read(out);assert (a[2]==P[nw]).all() and (a[4]==J).all()
    print(m,k,'corners',h['n'],'to',r['n'],'faces',h['f'],'drawn',len(I[inside[I].any(1)]),'to',len(J),'KB',os.path.getsize(V+f'{m}-t{k}-cliff.bin')//1000,'to',os.path.getsize(out)//1000,'err cm',round(r['e']*h['st']*100,1),flush=True)
