from get import *
for n,i in(('altabird',3),('jackson',1)):
    w,s,e,nn,z=R[n];mx,my=(w+e)/2,(s+nn)/2;a,b,c,d=[(w,s,mx,my),(mx,s,e,my),(w,my,mx,nn),(mx,my,e,nn)][i]
    for j in range(4):
        x=(a+c)/2;y=(b+d)/2;q=[(a,b,x,y),(x,b,c,y),(a,y,x,d),(x,y,c,d)][j];get('https://api.openstreetmap.org/api/0.6/map?bbox=%s,%s,%s,%s'%q,f'{n}-{4+j}.osm')
