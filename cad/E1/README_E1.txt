PROJECT HELIX — E1 EXPERIMENTAL CLICK-LOCK FIT COUPON
Christopher Larsen / Grant — December 22, 2026

Purpose: Hold the shell seam closed while adhesive cures. The latches are alignment/retention features ONLY, not a rated mechanical joint. Preserve original E0 branch. Do not install or rotate these specimens.

Geometry follows E0 (CAD blob 675ea56ad0cd8bc5cd775164de047e7ca4d62d75): 190.5 mm chord, 120-degree total blade helix, 18% thickness, 0.5% camber. E1 lengthens the asymmetric sleeve from 28 to 48 mm (24 mm overlap on each side); extends the 3.2 mm seam reinforcement to match; cuts four flexible latch tabs with slots and matched blind pockets. No change to the outside blade shape.

Print a single set at 100% scale using actual PETG/nozzle settings verified for the printer. The two short shell sections are 35 mm tall each. Use matching sleeve, 48 mm tall. Approximate CAD sizes are 148.695 x 155.46 mm footprint for each shell, 136.983 x 147.135 mm for sleeve. These are not sliced files. Check slicer previews for feature continuity, wall(s), pocket overhangs and slot clearance. Do not force a fit.

Nominal sleeve clearance 0.25 mm per side; tab slots 0.8 mm; catch engagement 0.55 mm; pocket provides an additional 0.25 mm clearance normal to the seating surface. Axial shoulder clearance target 0.15 mm per shell. These are geometric starting values, deliberately not a press fit. The tab bends while entering, then should relax into the receiving pocket without intended sustained strain. A click is not proof of zero stress or close fit; measure the actual seam gap and axial play.

First dry-fit: check that both sides engage and that joints seat flush without hammering. Inspect for whitening, cracking, deformation, binding, or loose play. If tight, revise clearance upward; if loose, revise clearance after measuring. Confirm no residual visible tab deflection. Use a sacrificial set for glue testing only after the dry fit works; follow adhesive manufacturer instructions, keep the latch slots clear and do not force the joint. A light external fixture can hold the faces closed if the measured fit has play. Adhesive bond, print anisotropy, fatigue, weather and load path remain unverified. A continuous engineered load-bearing structure is required before rotational testing.

Files: E1_left.stl, E1_right.stl, E1_sleeve.stl; editable Helix_E1_snap_coupon.scad; verify.py (checks STL topology). OpenSCAD default output is coupon_sleeve; options coupon_left and coupon_right produce respective coupons. Full section/sleeve export modes are experimental and have not been mesh-checked in E1. Do not substitute any E1 files for E0 production files yet.

Verification: OpenSCAD rendered all three coupons as simple solids. Independent binary STL checks found one connected component per part, watertight edge incidence, consistent winding, positive volume and no zero-area triangles. This is geometry validation only, not physical fit or strength.

Nominal seated interference check: OpenSCAD intersection of sleeve with both correctly transformed shell coupons was empty (no solid overlap). This does not test insertion path, spring force, print fit or preload.
