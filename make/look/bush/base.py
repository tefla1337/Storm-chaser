# shared: the live 2 m heights round Copper's bush jump, Sierra's cable and the trees, in map meters
import sys,os,json,numpy as np
from PIL import Image
import scipy.ndimage as nd
M=os.environ.get('MAPS',os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../maps'))+'/'
def sq(i=1,j=4,d=''):
    T={(t[0],t[1]):t for t in json.load(open(M+d+'copper-tiles.json'))['t']}[(i,j)]
    p=np.array(Image.open(M+d+f'copper-t{i}_{j}-h.png').convert('RGB')).astype(float);return T[4]+(p[...,0]*256+p[...,1])*.02
def area(d=''):  # 2x2 squares
    A=[[sq(i,j,d) for i in (1,2)] for j in (4,5)]
    return np.block([[A[0][0][:-1,:-1],A[0][1][:-1,:]],[A[1][0][:,:-1],A[1][1]]])
H=area();X0,Y0=768,3072
def z(x,y,H=H):
    x,y=np.broadcast_arrays(np.asarray(x,float),np.asarray(y,float));return nd.map_coordinates(H,[np.atleast_1d((y-Y0)/2),np.atleast_1d((x-X0)/2)],order=1,mode='nearest').reshape(x.shape)
L=[l for l in json.load(open(M+'data.json'))['copper']['lifts'] if l[0]=='Sierra'][0][3]
T=np.fromfile(M+'copper-trees.bin','<u2').reshape(-1,3)/10.
