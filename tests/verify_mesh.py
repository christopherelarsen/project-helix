import struct, collections, numpy as np
from pathlib import Path
import sys
p=Path(sys.argv[1])
raw=p.read_bytes(); n=struct.unpack_from('<I',raw,80)[0]
assert len(raw)==84+50*n
dtype=np.dtype([('normal','<f4',(3,)),('v','<f4',(3,3)),('attr','<u2')])
tri=np.frombuffer(raw, dtype=dtype,offset=84,count=n)['v'].astype(float)
verts, idx=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
faces=idx.reshape(-1,3)
edges=collections.Counter()
directed=collections.Counter()
neighbors=collections.defaultdict(set)
for a,b,c in faces:
    for u,v in [(a,b),(b,c),(c,a)]:
        edges[tuple(sorted((u,v)))]+=1; directed[(u,v)]+=1
        neighbors[u].add(v);neighbors[v].add(u)
assert all(v==2 for v in edges.values())
assert all(directed[(u,v)]==directed[(v,u)]==1 for u,v in edges)
cross=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0])
assert np.min(np.linalg.norm(cross,axis=1))>0
vol=np.sum(np.einsum('ij,ij->i',tri[:,0],np.cross(tri[:,1],tri[:,2])))/6
assert vol>0
seen=set(); todo=[0]
while todo:
    a=todo.pop()
    if a in seen:continue
    seen.add(a);todo.extend(neighbors[a]-seen)
assert len(seen)==len(verts)
# Check each vertex neighborhood is a single cycle (no pinched/disconnected fans).
links=[collections.defaultdict(set) for _ in verts]
for a,b,c in faces:
    for u,v,w in [(a,b,c),(b,c,a),(c,a,b)]:
        links[u][v].add(w);links[u][w].add(v)
for link in links:
    assert all(len(ns)==2 for ns in link.values())
    visited=set();todo=[next(iter(link))]
    while todo:
        a=todo.pop()
        if a in visited:continue
        visited.add(a);todo.extend(link[a]-visited)
    assert len(visited)==len(link)
top=faces[np.all(np.isclose(verts[faces,2],6.35),axis=1)]
te=collections.Counter(tuple(sorted((u,v))) for a,b,c in top for u,v in [(a,b),(b,c),(c,a)])
boundary=collections.defaultdict(set)
for (u,v),count in te.items():
    if count==1:boundary[u].add(v);boundary[v].add(u)
assert all(len(v)==2 for v in boundary.values())
loops=[]
while boundary:
    s=next(iter(boundary));loop=[s]; prev=None;cur=s
    while True:
        nxt=next(v for v in boundary[cur] if v!=prev)
        if nxt==s:break
        loop.append(nxt);prev,cur=cur,nxt
    for v in loop:del boundary[v]
    loops.append(verts[loop,:2])
def signed_area(k):
    return np.sum(k[:,0]*np.roll(k[:,1],-1)-k[:,1]*np.roll(k[:,0],-1))/2
loops.sort(key=lambda k:-abs(signed_area(k)))
assert len(loops)==8
outer,*holes=loops
holes.sort(key=lambda k:k[:,0].mean())
def point_to_segments(p,q):
    a=q; d=np.roll(q,-1,axis=0)-a
    v=p[:,None,:]-a[None,:,:]
    t=np.clip(np.sum(v*d[None,:,:],axis=2)/np.sum(d*d,axis=1),0,1)
    return np.linalg.norm(v-t[:,:,None]*d,axis=2).min()
def dist(p,q):return min(point_to_segments(p,q),point_to_segments(q,p))
a0=abs(signed_area(outer)); ah=sum(abs(signed_area(h)) for h in holes)
print('Triangles:',n,'Vertices:',len(verts),'Edges:',len(edges),'Euler:',len(verts)-len(edges)+n)
print('Bounds:',verts.min(axis=0),verts.max(axis=0),'Dimensions:',np.ptp(verts,axis=0))
print('Volume mm3:',vol,'Solid profile area mm2:',a0,'Open area percentage:',100*ah/a0)
print('Minimum rim mm:',[dist(outer,h) for h in holes])
print('Minimum internal separation mm:',min(dist(a,b) for i,a in enumerate(holes) for b in holes[i+1:]))
for h in holes: print('Opening bounds:',h.min(axis=0),h.max(axis=0),'area',abs(signed_area(h)))
small=[h for h in holes if abs(signed_area(h))<20]
assert len(small)==4
for h in small:assert np.allclose(np.ptp(h,axis=0),[4.2,4.2],atol=.01)
for h in holes:
    if abs(signed_area(h))>20:
        print('Window extremes:',h.min(axis=0),h.max(axis=0))
print('PASS: closed two-manifold, consistent winding, connected, nondegenerate faces, eight boundary loops at top.')
assert abs(vol-(a0-ah)*6.35)<0.01
assert np.allclose(np.ptp(verts,axis=0)[[0,2]],[190.5,6.35],atol=.02)

