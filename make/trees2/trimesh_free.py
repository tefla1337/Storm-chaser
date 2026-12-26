import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
class Scene:
    def __init__(s,V,T): s.s=rs.EmbreeScene(); s.m=TriangleMesh(s.s,V.astype(np.float32),T.astype(np.int32))
    def hit(s,O,D):
        r=s.s.run(O.astype(np.float32),D.astype(np.float32),output=1); return np.where(r['primID']>=0,r['tfar'],1e9),r['primID']
    def blocked(s,O,D,far): return s.s.run(O.astype(np.float32),D.astype(np.float32),query='OCCLUDED')>=0
