// PROJECT HELIX | E1 experimental snap-registration coupon
// Static cure clamp only: not a structural connector; no rotation or wind exposure.
// Based on E0 blob 675ea56ad0cd8bc5cd775164de047e7ca4d62d75.
// Christopher Larsen | Units: mm, degrees. Dimensional prototype ONLY.
// No structural or fatigue rating. Do not spin or expose to wind as built.
// OpenSCAD F6, export STL. See helix_modular.md.

/* [Rotor geometry] */
outer_diameter = 914.4;   // MAX blade envelope, not midchord diameter
height_ratio = 1.61803398875;
chord = 190.5;
thickness_ratio = 0.18;
camber_ratio = 0.005;     // D1 outward arc; 0 = NACA 0018 control
pitch_deg = 0;           // geometric pitch relative to local tangent
sweep_deg = 120;         // signed rotation from bottom to top
blade_count = 3;

/* [Printed shell] */
sections = 8;            // CAD bounding box checked for assumed QIDI Q2
wall = 2.0;              // nominal horizontal-section inset
mount_wall = 5.0;        // terminal thickened wall
mount_flat = 15;
mount_taper = 25;
mount_cap = 8;           // undrilled mounting pad, provisional thickness
joint_wall = 3.2;
joint_flat = 24;
joint_taper = 12;
sleeve_half = 24;
sleeve_clearance = 0.25;  // per-side nominal clearance, tune with test prints
sleeve_wall = 1.6;

/* [Export] */
output = "coupon_sleeve"; // [coupon_left,coupon_right,coupon_sleeve,section,sleeve,rotor_preview]
section_index = 0;       // 0-based, bottom to top
print_rotation = 45;     // diagonal on build plate
flip_top_for_print = true;

/* [Resolution] */
profile_samples = 100;   // cosine samples per surface
max_step = 10;           // spanwise loft station spacing
$fn = 48;

/* [Hidden] */
H = outer_diameter*height_ratio;
L = H/sections;
function clamp(x,a,b) = min(max(x,a),b);
function x_at(i) = (1-cos(180*i/profile_samples))/2;
function yt(x) = 5*thickness_ratio*chord*
    (0.2969*sqrt(x)-0.1260*x-0.3516*x*x+0.2843*x*x*x-0.1036*x*x*x*x);
function mean_y(x) = camber_ratio == 0 ? 0 :
    let(s=camber_ratio*chord, r=(chord*chord/4+s*s)/(2*s))
    sqrt(max(0,r*r-pow(x-chord/2,2)))-(r-s);
function pt(i,s) = [chord*(x_at(i)-0.5),mean_y(chord*x_at(i))+s*yt(x_at(i))];
profile = concat([for(i=[0:profile_samples-1]) pt(i,1)],
                 [[chord/2,0]],
                 [for(i=[profile_samples-1:-1:1]) pt(i,-1)]);
function rot(p,a) = [p[0]*cos(a)-p[1]*sin(a), p[0]*sin(a)+p[1]*cos(a)];
pitched = [for(p=profile) rot(p,pitch_deg)];
// Solve for largest possible midchord radius while keeping the sampled
// whole profile within the requested OUTER diameter, including pitch.
R = min([for(p=pitched) sqrt(pow(outer_diameter/2,2)-p[0]*p[0])-p[1]]);
function ramp(d,flat,taper) = 1-clamp((d-flat)/taper,0,1);
function mount_dist(z)=min(abs(z),abs(H-z));
function joint_dist(z)=abs(z-clamp(round(z/L),1,sections-1)*L);
function wall_at(z)=max(
    wall+(mount_wall-wall)*ramp(mount_dist(z),mount_flat,mount_taper),
    wall+(joint_wall-wall)*ramp(joint_dist(z),joint_flat,joint_taper));
function a_at(z)=sweep_deg*z/H;
function station_z(a,b,i,n)=a+(b-a)*i/n;
// Split exactly at all reinforcement transition stations, plus max_step grid.
function sorted(v)=len(v)<=1?v:
    let(p=v[floor(len(v)/2)])
    concat(sorted([for(x=v) if(x<p) x]),[for(x=v) if(x==p) x],
           sorted([for(x=v) if(x>p) x]));
function unique(v)=[for(i=[0:len(v)-1]) if(i==0 || v[i]-v[i-1]>0.00001) v[i]];
function stations(a,b,reinforce=false)=
    let(n=max(1,ceil((b-a)/max_step)),
        grid=[for(i=[0:n]) station_z(a,b,i,n)],
        breaks=reinforce?concat(
            [mount_flat,mount_flat+mount_taper,H-mount_flat,H-mount_flat-mount_taper],
            [for(k=[1:sections-1],d=[-joint_flat-joint_taper,-joint_flat,joint_flat,joint_flat+joint_taper]) k*L+d]):[])
    unique(sorted(concat(grid,[for(z=breaks) if(z>a && z<b) z])));

assert(sections>=2 && sections==floor(sections));
assert(section_index>=0 && section_index<sections && section_index==floor(section_index));
assert(chord>0 && chord<outer_diameter && R>0 && H>0);
assert(thickness_ratio>0 && camber_ratio>=0 && camber_ratio<0.2);
assert(wall>0 && mount_wall>=wall && joint_wall>=wall && sleeve_wall>0);
assert(mount_cap>0 && mount_cap<mount_flat && mount_flat+mount_taper<L);
assert(joint_flat>0 && joint_taper>0 && 2*(joint_flat+joint_taper)<L);
assert(sleeve_half>0 && sleeve_half<L/2 && sleeve_clearance>=0);
assert(profile_samples>=40 && profile_samples==floor(profile_samples));
assert(max_step>0);
assert(output=="section" || output=="sleeve" || output=="rotor_preview" || output=="coupon_left" || output=="coupon_right" || output=="coupon_sleeve");

echo(blade_height=H, section_height=L, midchord_radius=R,
     outer_diameter=outer_diameter, segment_sweep=sweep_deg/sections);

// Convex polygon inward offset: intersect each ray with all offset
// supporting half-planes. The outer profile is preserved exactly at stations;
// inner polygon is an inscribed approximation to the requested inset.
N=len(profile);
function next(i)=(i+1)%N;
function dot(a,b)=a[0]*b[0]+a[1]*b[1];
function cross2(a,b)=a[0]*b[1]-a[1]*b[0];
function edge(i)=profile[next(i)]-profile[i];
normals=[for(i=[0:N-1]) let(e=edge(i)) [-e[1],e[0]]/norm(e)];
supports=[for(i=[0:N-1]) dot(normals[i],profile[i])];
assert(max([for(i=[0:N-1]) cross2(edge(i),edge(next(i)))])<0.00001,
       "Profile must be convex for this loft method");
assert(min(supports)>max(mount_wall,joint_wall+sleeve_clearance+sleeve_wall),
       "Chosen inset does not leave a cavity at midchord");
function inset_pt(p,d)=p*min([for(i=[0:N-1])
    let(q=dot(normals[i],p)) if(q>0.00000001) (supports[i]-d)/q]);
function section_pts(d)=d==0?profile:[for(p=profile) inset_pt(p,d)];
function pose(p,z,anchor)=
    let(q=rot(rot(p,pitch_deg)+[0,R],a_at(z)-a_at(anchor))-[0,R])
    [q[0],q[1],z-anchor];
// inset_mode: 0=outer, 1=variable cavity, 2=sleeve exterior, 3=sleeve interior
function inset_at(z,mode) = mode==0?0:mode==1?wall_at(z):
    joint_wall+sleeve_clearance+(mode==3?sleeve_wall:0);
function vertices(zz,anchor,mode)=[for(z=zz)
    let(p=section_pts(inset_at(z,mode))) for(v=p) pose(v,z,anchor)];
// OpenSCAD uses clockwise winding as viewed from outside.
function side_faces(n,base,inside=false)=[for(k=[0:n-2],i=[0:N-1])
    let(a=base+k*N+i,b=base+k*N+next(i),c=b+N,d=a+N)
    each (inside?[[a,c,b],[a,d,c]]:[[a,b,c],[a,c,d]])];
function ring_faces(o,inn,top=false)=[for(i=[0:N-1])
    let(a=o+i,b=o+next(i),c=inn+next(i),d=inn+i)
    each (top?[[a,b,c],[a,c,d]]:[[a,c,b],[a,d,c]])];
function disk_faces(base,up=false)=[for(i=[1:N-2])
    up?[base,base+i,base+i+1]:[base,base+i+1,base+i]];

module hollow(a,b,anchor,outer_mode,inner_mode,closed_bottom=false,closed_top=false) {
    ca=closed_bottom?a+mount_cap:a;
    cb=closed_top?b-mount_cap:b;
    oz=stations(a,b,false);
    iz=stations(ca,cb,inner_mode==1);
    no=len(oz); ni=len(iz);
    ib=no*N;
    outer_top=(no-1)*N;
    inner_top=ib+(ni-1)*N;
    polyhedron(points=concat(vertices(oz,anchor,outer_mode),vertices(iz,anchor,inner_mode)),
        faces=concat(side_faces(no,0),side_faces(ni,ib,true),
            closed_bottom?concat(disk_faces(0,false),disk_faces(ib,true)):ring_faces(0,ib,false),
            closed_top?concat(disk_faces(outer_top,true),disk_faces(inner_top,false)):ring_faces(outer_top,inner_top,true)),
        convexity=12);
}
module shell(i) {
    a=i*L; b=(i+1)*L;
    hollow(a,b,a,0,1,i==0,i==sections-1);
}
module join_sleeve(k) {
    seam=k*L; a=seam-sleeve_half; b=seam+sleeve_half;
    hollow(a,b,a,2,3);
}
module placed_shell(i) {
    rotate([0,0,a_at(i*L)]) translate([0,R,i*L]) shell(i);
}
// Lightweight solid-envelope rendering ONLY (no export/printing).
module solid_envelope() {
    zz=stations(0,H,false);
    n=len(zz);
    polyhedron(points=vertices(zz,0,0),
      faces=concat(side_faces(n,0),disk_faces(0,false),disk_faces((n-1)*N,true)),
      convexity=12);
}
module envelope() {
    for(j=[0:blade_count-1])
        rotate([0,0,j*360/blade_count])
            translate([0,R,0]) solid_envelope();
}
// Experimental local snap geometry. Broad upper/lower wall, two tabs each side.
// 0.25 mm nominal slip clearance; 0.55 mm latch engagement, 0.8 mm slots. Axial latch clearance target 0.15 mm.
// Bumps face into blind pockets, not through the outer airfoil. No rated strength.
slot_w=0.8;
tab_w=8;
engagement=0.55;
pocket_extra=0.25;
coupon_length=35;
function y_at(x,d,sgn) = let(P=section_pts(d),
 vals=[for(i=[0:len(P)-1]) let(a=P[i],b=P[(i+1)%len(P)])
 if(abs(b[0]-a[0])>1e-9 && x>=min(a[0],b[0]) && x<=max(a[0],b[0]))
 a[1]+(b[1]-a[1])*(x-a[0])/(b[0]-a[0])]) sgn>0?max(vals):min(vals);
// A short loft of rectangular cross sections tracking the helical surface.
// Each station specifies signed axial coordinate, lower and upper normal offsets.
module patch(x0,x1,ds,zref,anchor,d,sgn){
  hull() for(k=ds,x=[x0,x1],off=[k[1],k[2]]) {
    z=zref+k[0]; p=pose([x,y_at(x,d,sgn)+sgn*off],z,anchor);
    translate(p) cube(0.02,center=true);
  }
}
module latch_bump(seam,side,sgn,anchor){
  patch(-2.8,2.8,[[side*5,-0.38,sleeve_clearance+engagement],
       [side*10,-0.38,0.04]],seam,anchor,joint_wall+sleeve_clearance,sgn);
}
module latch_slot(seam,side,sgn,anchor){
  for(x=[-tab_w/2,tab_w/2])
   patch(x-slot_w/2,x+slot_w/2,[[side*3.4,-sleeve_wall-1,2],[side*21,-sleeve_wall-1,2]],seam,anchor,joint_wall+sleeve_clearance,sgn);
  patch(-tab_w/2-slot_w/2,tab_w/2+slot_w/2,[[side*3.4,-sleeve_wall-1,2],[side*4.2,-sleeve_wall-1,2]],seam,anchor,joint_wall+sleeve_clearance,sgn);
}
module latch_pocket(seam,side,sgn,anchor){
  patch(-3.2,3.2,[[side*4.85,-0.5,engagement+pocket_extra],
    [side*10.5,-0.5,engagement+pocket_extra]],seam,anchor,joint_wall,sgn);
}
module snap_sleeve(k){
 seam=k*L; a=seam-sleeve_half;
 difference(){
   union(){join_sleeve(k);for(side=[-1,1],sgn=[-1,1])latch_bump(seam,side,sgn,a);}
   for(side=[-1,1],sgn=[-1,1])latch_slot(seam,side,sgn,a);
 }
}
module snap_shell(i){
 a=i*L; b=(i+1)*L;
 difference(){shell(i);
   if(i>0)for(sgn=[-1,1])latch_pocket(a,1,sgn,a);
   if(i<sections-1)for(sgn=[-1,1])latch_pocket(b,-1,sgn,a);
 }
}
module coupon(side){
 seam=L; a=side<0?seam-coupon_length:seam; b=side<0?seam:seam+coupon_length;
 difference(){hollow(a,b,a,0,1);for(sgn=[-1,1])latch_pocket(seam,side,sgn,a);}
}
if(output=="coupon_left")rotate([0,0,print_rotation])coupon(-1);
else if(output=="coupon_right")rotate([0,0,print_rotation])coupon(1);
else if(output=="coupon_sleeve")rotate([0,0,print_rotation])snap_sleeve(1);
else if(output=="section") {
    rotate([0,0,print_rotation])
        if(section_index==sections-1 && flip_top_for_print)
            translate([0,0,L]) rotate([180,0,0]) snap_shell(section_index);
        else snap_shell(section_index);
}
else if(output=="sleeve") {
    assert(section_index<sections-1,"Sleeve index must be 0 through sections-2");
    rotate([0,0,print_rotation]) snap_sleeve(section_index+1);
}
else envelope();
