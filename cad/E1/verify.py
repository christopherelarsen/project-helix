from pathlib import Path
import struct,collections
import numpy as np
for p in sorted(Path('.').glob('E1_*.stl')):
 b=p.read_bytes(); n=struct.unpack_from('<I',b,80)[0]; assert len(b)==84+50*n,(p,len(b),n)
 dt=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')]); v=np.frombuffer(b,dt,offset=84,count=n)['v'].astype(float)
 # Exact STL vertices, which are shared by CGAL mesh export.
 points, idx=np.unique(v.reshape(-1,3),axis=0,return_inverse=True); faces=idx.reshape(-1,3)
 edges=collections.Counter(); oriented=collections.Counter(); parent=list(range(len(points)))
 def root(i):
  while parent[i]!=i: parent[i]=parent[parent[i]];i=parent[i]
  return i
 for f in faces:
  for i,j in zip(f,np.roll(f,-1)):
   i,j=int(i),int(j); edges[tuple(sorted((i,j)))]+=1;oriented[(i,j)]+=1;parent[root(i)]=root(j)
 bad=sum(k!=2 for k in edges.values()); winding=sum(oriented[(i,j)]!=oriented[(j,i)] for i,j in edges)
 area=np.linalg.norm(np.cross(v[:,1]-v[:,0],v[:,2]-v[:,0]),axis=1)/2
 vol=np.einsum('ij,ij->i',v[:,0],np.cross(v[:,1],v[:,2])).sum()/6
 print(p.name,'bbox mm',np.round(np.ptp(points,axis=0),3),'mm3',round(vol,2),'faces',n,'edges nonmanifold',bad,'inconsistent winding',winding,'zero area',sum(area<1e-12),'components',len({root(i) for i in range(len(points))}))
 assert bad==0 and winding==0 and all(area>1e-12) and vol>0 and len({root(i) for i in range(len(points))})==1
