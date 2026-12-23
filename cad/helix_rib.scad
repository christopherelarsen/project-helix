// PROJECT HELIX | Dimensional airfoil rib prototype
// Christopher Larsen | Revision D — subtle camber, indexed | Units: millimeters
// Not a load-bearing or flight-qualified component.
// OpenSCAD: F6 to render, then File > Export > Export as STL.

/* [Airfoil] */
chord = 190.5;                  // Nominal finished airfoil chord
camber_ratio = 0.005;         // Mid-chord outward bow / chord; use 0 for symmetric control
thickness_ratio = 0.18;        // NACA 0018
rib_depth = 6.35;               // Extrusion along blade span
skin_allowance = 0;             // Inward normal offset for external skin; measure cured layup first
profile_samples = 240;          // Intervals per surface; cosine spacing

/* [Lightening windows] */
perimeter_wall = 2.4;           // Nominal minimum rim, measured from the actual rib outline
web_width = 10.0;                // Nominal minimum width between windows
corner_radius = 1.2;            // Rounds window corners; may shrink narrow regions
cutouts = true;

/* [Indexing] */
rod_diameter = 4.0;
diametral_clearance = 0.2;
forward_hole_y = 7.0;
aft_hole_y = 6.0;
notch_radius = 1.5; // semicircular jig recesses, inside windows
forward_notch_y = 3.5;
aft_notch_y = 2.5;
index_holes = true;
jig_notches = true;

/* [Hidden] */
$fn = 80;

assert(camber_ratio >= 0 && camber_ratio < 0.2);
assert(chord > 0 && rib_depth > 0 && thickness_ratio > 0);
assert(skin_allowance >= 0 && perimeter_wall > 0 && web_width > 0 && corner_radius >= 0);
assert(profile_samples >= 40 && profile_samples == floor(profile_samples));
assert(chord*0.26 > web_width);
assert(!index_holes || web_width >= rod_diameter + diametral_clearance + 2*perimeter_wall);
assert(!jig_notches || cutouts);
assert(notch_radius > 0);

// Symmetrical NACA 4-digit section, closed trailing-edge variant.
// x measured as a fraction of nominal chord.
function x_at(i) = (1-cos(180*i/profile_samples))/2;
function yt(x) = 5*thickness_ratio*chord*
    (0.2969*sqrt(x) - 0.1260*x - 0.3516*x*x
    + 0.2843*x*x*x - 0.1036*x*x*x*x);
// Circular-arc mean line, with +Y facing away from the rotor shaft.
// Vertical translation of the NACA 0018 thickness distribution (not a standard NACA designation).
// For the rotor-matched option, choose camber_ratio = (R-sqrt(R*R-chord*chord/4))/chord.
function mean_y(x) = camber_ratio == 0 ? 0 :
    let(s=camber_ratio*chord, r=(chord*chord/4+s*s)/(2*s))
    sqrt(r*r-pow(x-chord/2,2))-(r-s);
function p(i, sign) = [chord*x_at(i), mean_y(chord*x_at(i))+sign*yt(x_at(i))];

module nominal_section() {
    polygon(concat(
        [for(i=[0:profile_samples-1]) p(i,1)],
        [[chord,0]],
        [for(i=[profile_samples-1:-1:1]) p(i,-1)]
    ));
}

module rib_outline() {
    if(skin_allowance > 0)
        offset(delta=-skin_allowance) nominal_section();
    else
        nominal_section();
}

// Window is clipped to an inward offset of the rib, preserving the rim.
// Morphological rounding removes sharp internal corners without enlarging it.
module raw_window(x0,x1) {
    intersection() {
        offset(delta=-perimeter_wall) rib_outline();
        translate([x0,-chord]) square([x1-x0,2*chord]);
    }
}
module window(x0,x1) {
    if(corner_radius > 0)
        offset(r=corner_radius) offset(delta=-corner_radius) raw_window(x0,x1);
    else
        raw_window(x0,x1);
}
module rib_section() {
    difference() {
        rib_outline();
        if(cutouts) {
            window(0.06*chord,0.32*chord);
            window(0.32*chord+web_width,0.58*chord);
            window(0.58*chord+web_width,0.78*chord);
            // Recesses on the forward wall of window 1 and aft wall of window 3.
            // All cuts constrained to the inset so the aerodynamic rim is preserved.
            if(jig_notches) intersection() {
                offset(delta=-perimeter_wall) rib_outline();
                union() {
                    for(s=[-1,1]) {
                        translate([0.06*chord,mean_y(0.06*chord)+s*forward_notch_y]) circle(r=notch_radius);
                        translate([0.78*chord,mean_y(0.78*chord)+s*aft_notch_y]) circle(r=notch_radius);
                    }
                }
            }
        }
        // Four spanwise clearance holes, centered in the widened webs.
        if(index_holes) for(s=[-1,1]) {
            translate([0.32*chord+web_width/2,mean_y(0.32*chord+web_width/2)+s*forward_hole_y])
                circle(d=rod_diameter+diametral_clearance);
            translate([0.58*chord+web_width/2,mean_y(0.58*chord+web_width/2)+s*aft_hole_y])
                circle(d=rod_diameter+diametral_clearance);
        }
    }
}

linear_extrude(height=rib_depth, convexity=12) rib_section();
