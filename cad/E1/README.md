# Revision E1: experimental PETG snap-registration coupons

[View the exploded CAD drawing](Helix_E1_exploded_view.png) · [Download the original coupon package](Helix_E1_PETG_snap_coupons.zip) · [Editable OpenSCAD](Helix_E1_snap_coupon.scad)

![Exploded snap-registration joint](Helix_E1_exploded_view.png)

Grant's original E1 files are preserved here. The drawing uses the actual binary STL geometry, registered in the assembled seam frame then separated along the blade span. It is not a structural simulation.

The snap tabs are temporary retention features intended to relax into blind pockets and keep the seam closed during adhesive cure. Physical fit, adhesive bonding, tab strain, fatigue, and the structural load path remain unverified. Do not install or rotate these dimensional test coupons.

- [Original instructions](README_E1.txt)
- [Left shell STL](E1_left.stl)
- [Right shell STL](E1_right.stl)
- [Keyed sleeve STL](E1_sleeve.stl)
- [Mesh verification results](mesh_verification.txt)
- [Seated-interference check](seated_interference_check.txt)
- [Verification script](verify.py)
- [OpenSCAD interference model](check_interference.scad)

Preserve E0 until coupon testing passes; do not merge E1 into the earlier design merely because the CAD checks passed.
