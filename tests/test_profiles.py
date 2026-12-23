"""Render the three camber candidates and run mesh checks."""
import os
import pathlib
import subprocess
import sys
import tempfile

root = pathlib.Path(__file__).resolve().parents[1]
env = {**os.environ, "QT_QPA_PLATFORM": "offscreen"}
with tempfile.TemporaryDirectory() as tmp:
    for name, ratio in [("B-control", 0), ("D1-baseline", 0.005), ("D2", 0.01)]:
        print(f"Testing {name}, camber fraction {ratio}", flush=True)
        out = pathlib.Path(tmp) / (name + ".stl")
        subprocess.run(["openscad", "--hardwarnings", "--export-format", "binstl",
                        "-D", f"camber_ratio={ratio}", "-o", str(out),
                        str(root / "cad/helix_rib.scad")], env=env, check=True)
        subprocess.run([sys.executable, str(root / "tests/verify_mesh.py"),
                        str(out)], check=True)
