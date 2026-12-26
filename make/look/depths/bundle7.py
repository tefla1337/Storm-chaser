# what changed in maps/ against the branch: a tar of new and replaced files, lists, sha256
import os,filecmp,tarfile,hashlib,json,collections
A='/root/w/live/maps';B='/root/w/live7/maps';O='/mnt/project-files/snow-depths/seven/';os.makedirs(O,exist_ok=True)
w=lambda R:{os.path.relpath(os.path.join(r,f),R) for r,_,q in os.walk(R) for f in q};a,b=w(A),w(B)
new=sorted(b-a);gone=sorted(a-b);rep=sorted(f for f in a&b if not os.path.samefile(f'{A}/{f}',f'{B}/{f}') and not filecmp.cmp(f'{A}/{f}',f'{B}/{f}',False))
with tarfile.open(O+'maps.tar','w') as t:
    for f in new+rep:t.add(f'{B}/{f}','maps/'+f)
s=lambda q,R=B:sum(os.path.getsize(f'{R}/{f}') for f in q)/1e6
h=hashlib.sha256(open(O+'maps.tar','rb').read()).hexdigest();json.dump(dict(base='c99cd26',sha256=h,new=new,replaced=rep,removed=gone),open(O+'manifest.json','w'),indent=0)
print('new',len(new),'%.0f MB'%s(new),'replaced',len(rep),'%.0f MB'%s(rep),'was %.0f'%s(rep,A),'removed',gone,'tar',h);print([f for f in rep if '-t' not in f],collections.Counter(f.split('/')[0] for f in new));print('folder total %.0f MB, was %.0f'%(s(b),s(a,A)))
