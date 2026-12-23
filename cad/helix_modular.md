# Project Helix — Revision E0: hollow printed blade

This is the December 22, 2026 dimensional prototype, not a structurally validated rotor.
It supersedes the rib-and-skin *fabrication concept*, without deleting the prior D1 rib or experiments.

## Geometry

- Three identical helical blades; 914.4 mm (36 in) maximum outer envelope diameter.
- Golden-ratio height: 1,479.53 mm (58.25 in). Midchord radius 436.521 mm.
- Baseline chord 190.5 mm (7.5 in), 18% thickness and 0.5% outward circular-arc mean line (D1). Use camber_ratio=0 for the symmetric NACA 0018 control. D1 is not a standard NACA designation.
- Provisional sweep: 120 degrees per blade over total height; zero geometric pitch relative to the local tangent at midchord. Airfoil aerodynamic angle of attack varies as the rotor turns, and is not the same as geometric pitch.
- Eight shells per blade, each 184.941 mm long in the axial direction, 15 degrees of sweep.
- Horizontal cross-section wall inset: 2.0 mm body, 5.0 mm at the terminal 15 mm, transitioning inward over the following 25 mm. The same smooth exterior profile is preserved. Due to the helical slope, this is not a guaranteed 3D normal thickness.
- The top/bottom each have an 8 mm solid CAD end pad for a proposed bolted rotor-arm interface, initially undrilled. Bolt pattern, fastener load transfer, reinforcement/backing plate and insert engineering remain unresolved.
- Internal joints have a nominal 3.2 mm inset at the seam, flat for 5 mm either side then taper 12 mm into a 2 mm body.
- Separate hollow, asymmetric registration sleeve spans 14 mm into each side. Nominal per-side clearance 0.25 mm, sleeve wall inset 1.6 mm. Its noncircular shape indexes the two ends. Fit must be tested; the sleeve is NOT a demonstrated structural connection.
- Outer loft uses cosine-spaced airfoil points and global azimuth stations every <=10 mm. Inward shell approximates the convex polygon normal offset using ray intersections. Mesh resolution, print shrinkage, seam alignment and surface finish need measurement.

## First print

If the printer is a QIDI Q2, the manufacturer lists 270 x 270 x 256 mm nominal build area, with a smaller usable area in some default slicer configurations. [Specifications](https://qidi3d.com/products/qidi-q2) and [volume limitations](https://wiki.qidi3d.com/en/Q2/print-volume-limitations). Confirm actual model and slicer profile; do not disable printer safeguards to fit parts.

Open cad/helix_modular.scad in OpenSCAD. The default exports the bottom shell on a diagonal. F6 (Render), then Export STL. Do not slice rotor_preview: this mode is a full-rotor solid visual envelope only.

| File / export | OpenSCAD settings | Count per blade | Bounding box (mm) | CAD volume (cm3) |
| --- | --- | ---: | --- | ---: |
| E0_bottom.stl | output="section", section_index=0 | 1 | 188.657 x 241.149 x 184.941 | 196.66 |
| E0_middle.stl | output="section", section_index=3 | 6 | 188.657 x 241.149 x 184.941 | 151.30 |
| E0_top.stl | output="section", section_index=7, flip_top_for_print=true | 1 | 241.149 x 188.657 x 184.941 | 196.66 |
| E0_sleeve.stl | output="sleeve", section_index=0 | 7 | 130.547 x 136.292 x 28.000 | 15.18 |

The top is flipped for printing on the solid mounting pad; invert that rotation at assembly. Identical intermediate sections repeat with a 15-degree indexing step. Each blade uses eight shells and seven sleeves; three blades use 24 shells and 21 sleeves. Print just one sleeve and a pair of middle sections for dimensional fit checks (or shorten the test geometry in a separate experimental version); do not print all 45 pieces before fit is verified.

Inspect slicer preview for wall continuity, adhesion, supports/overhangs, end-pad filling, bridging, seam, and dimensional allowances. No validated printer settings have yet been prescribed. ASA is a candidate, not a validated material specification. Record material, lot, temperatures, nozzle, layer height, extrusion widths, mass, dimensions and orientation for every coupon. Match corresponding parts across blades by mass and center of gravity. Physical joints must be designed for loads; fit and mass alone do not establish safety.

## Verification and open questions

Run python3 tests/test_modular.py with OpenSCAD and NumPy. The four binary STL samples pass: connected watertight topology, consistent winding, nondegenerate triangles, positive volume, expected height and provisional bounding-box checks. Middle-to-middle mating faces match within 0.01 mm in nominal mesh coordinates (observed ~0.00013 mm). End masses/volumes match in the model. These are geometry checks only; no physical printer fit, sleeve fit, fatigue, thermal/weather, aerodynamic or structural tests have been conducted.

Before any rotation or wind exposure: design the continuous load path and bolted mount, verify print anisotropy, creep, adhesive/fastener/joint strength and cyclic loading, establish independent overspeed protection and rated containment, and validate a safe test plan with qualified engineering review. Do not mount or operate this unvalidated CAD assembly outdoors.
