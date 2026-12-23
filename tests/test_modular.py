"""Reproducible OpenSCAD mesh checks. Geometry only; not a load or print test."""
from pathlib import Path
import struct
import subprocess
import tempfile
import numpy as np

ROOT=Path(__file__).resolve().parent.parent
SOURCE=ROOT/"cad"/"helix_modular.scad"
if not SOURCE.exists():
    SOURCE=Path(__file__).with_name("helix_modular.scad")
H=914.4*(1+5**0.5)/2
L=H/8
R=436.521  # rounded echo for reporting; exact radius is calculated in CAD

def mesh(path):
    data=path.read_bytes()
    n=struct.unpack_from("<I",data,80)[0]
    assert len(data)==84+50*n
    return np.frombuffer(data,offset=84,dtype=np.dtype([
        ("normal","<f4",(3,)),("verts","<f4",(3,3)),("attr","<u2")
    ]))["verts"].astype(float)

def check(tri,expected_height,expected_euler):
    p,ids=np.unique(tri.reshape(-1,3),axis=0,return_inverse=True)
    ids=ids.reshape(-1,3)
    e=np.vstack((ids[:,[0,1]],ids[:,[1,2]],ids[:,[2,0]]))
    ue,counts=np.unique(np.sort(e,axis=1),axis=0,return_counts=True)
    _,directed=np.unique(e,axis=0,return_counts=True)
    assert np.all(counts==2) and np.all(directed==1), "Non-manifold or inconsistent winding"
    # Confirm this is not a disjoint collection of separately closed objects.
    parent=np.arange(len(p))
    def find(x):
        while parent[x]!=x:
            parent[x]=parent[parent[x]]
            x=parent[x]
        return x
    for a,b in ue:
        parent[find(a)]=find(b)
    assert len({find(i) for i in range(len(p))})==1, "Disconnected mesh"
    assert len(p)-len(ue)+len(tri)==expected_euler
    areas=np.linalg.norm(np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]),axis=1)/2
    assert areas.min()>1e-7
    volume=np.einsum("ij,ij->i",tri[:,0],np.cross(tri[:,1],tri[:,2])).sum()/6
    assert volume>0
    bbox=np.ptp(p,axis=0)
    assert abs(bbox[2]-expected_height)<0.01 and abs(p[:,2].min())<0.01
    assert bbox[0]<255 and bbox[1]<255 and bbox[2]<245, "Exceeds provisional print envelope"
    return p,bbox,volume/1000

def undo_print(p,top=False):
    a=np.deg2rad(-45)
    q=p.copy()
    q[:,:2]=q[:,:2]@np.array([[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
    if top:
        q[:,1]*=-1
        q[:,2]=L-q[:,2]
    return q

def xy_at(p,z):
    # Quantization tolerance allows STL float rounding.
    return p[abs(p[:,2]-z)<0.0002,:2]

def hausdorff(a,b):
    ds=np.linalg.norm(a[:,None,:]-b[None,:,:],axis=2)
    return max(ds.min(axis=0).max(),ds.min(axis=1).max())

def main():
    with tempfile.TemporaryDirectory() as d:
        results={}
        for name,i,mode,eh,chi in [
            ("bottom",0,"section",L,2),("middle",3,"section",L,0),
            ("top",7,"section",L,2),("sleeve",0,"sleeve",28,0),
        ]:
            path=Path(d)/f"{name}.stl"
            subprocess.run(["openscad","--export-format","binstl","-o",str(path),
                "-D",f"section_index={i}","-D",f'output="{mode}"',str(SOURCE)],
                check=True,capture_output=True)
            p,bbox,volume=check(mesh(path),eh,chi)
            results[name]=(p,volume)
            print(f"{name}: {bbox.round(3)} mm | {volume:.2f} cm³ | connected watertight mesh")
        assert abs(results["bottom"][1]-results["top"][1])<0.05
        assert results["bottom"][1]>results["middle"][1]
        # Compare ALL mesh vertices at a typical butt seam in their common frame.
        front=undo_print(results["middle"][0])
        end=xy_at(front,L)
        start=xy_at(front,0)
        a=np.deg2rad(15)
        mapped=(end+[0,R])@np.array([[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]])-[0,R]
        err=hausdorff(mapped,start)
        assert err<0.01, f"Seam mismatch {err:.5f} mm"
        print(f"Identical middle-section mating face mismatch: {err:.5f} mm (mesh coordinates)")
        print("PASS: geometry only. No slicer, printed fit, loading, or aerodynamic tests.")
if __name__=="__main__":
    main()
