# Project Helix

A collaborative experimental helical vertical-axis wind turbine project. We welcome constructive criticism, reproducible experiments, and alternative designs. Our purpose is to investigate rather than presume improvements.

## Starting point

Revision D1 is the chosen dimensional prototype: a 190.5 mm chord, 6.35 mm rib depth, 18% nominal thickness, 0.5% outward camber (0.9525 mm circular-arc bow), four 4.2 mm alignment holes and four internal jig notches. Revision B is the zero-camber control; D2 is the 1% comparison. Geometry is derived from the NACA 0018 thickness distribution using vertical offsets along a circular-arc mean line; cambered variants are not standard NACA designations. Skin allowance is zero for now.

![Rib comparison](models/comparison.png)

## Printed shell revisions

- **[E0 — modular printed shell](cad/helix_modular.md)** · [OpenSCAD](cad/helix_modular.scad) · [first-print package](models/E0_first_print.zip). Preserved unchanged as the preceding design.
- **[E1 — experimental PETG snap-registration coupons](cad/E1/README.md)** · [exploded CAD drawing](cad/E1/Helix_E1_exploded_view.png) · [editable OpenSCAD](cad/E1/Helix_E1_snap_coupon.scad) · [complete coupon ZIP](cad/E1/Helix_E1_PETG_snap_coupons.zip).

E1 is a static bench-fit experiment, not a structural replacement for E0. The four tabs are intended to hold the seam closed during adhesive cure; audible engagement, residual strain, actual fit, glue retention, outdoor durability, fatigue and load capacity have not been physically validated. The three supplied STL meshes passed topology checks; the supplied seated interference model reports no nominal overlap. Neither proves safe assembly or strength. Do not install, spin or expose the coupons to wind.

## Reproducible geometry checks

Open the source in OpenSCAD or install OpenSCAD and Python 3 with NumPy. Run:

```sh
python3 tests/test_profiles.py
```

The workflow regenerates all three STL files and checks chord and rib depth, four hole sizes, connected manifold topology, face winding, nondegenerate faces, cross-section opening topology and volume consistency. It also reports minimum rim thickness and separation of openings. This is **not** an aerodynamic simulation or a structural safety assessment.

## Research roadmap

- Compare zero, 0.5% and 1% camber with a consistent test protocol.
- Determine aerodynamic coefficients at relevant Reynolds numbers and angles of attack; evaluate virtual camber, dynamic stall and blade interaction.
- Validate torque, starting behavior and net electrical output using measured wind speed, shaft speed, torque and generator power.
- Design and validate a jig, spars, laminate, supports, containment and independent overspeed protection before powered rotation.

## Safety and contributions

All models are dimensional prototypes, not certified or validated load-bearing parts. Do not operate a turbine using these parts as validated structural members. Distinguish simulated results from measured results; document units, assumptions, uncertainty and repeatability. Use issues to propose ideas and pull requests for reviewable changes. A public repository is not itself an open-source license; licensing is pending the maintainer's decision.
