"""
Stackable uprights with collar for headphone hangers.
"""

from pythonscad import (cube,
                        cylinder,
                        difference,
                        union)

import HeadphoneStand.common as common
from libraries.geometries import rounded_cube, wedge

def vertical():
    post = rounded_cube(common.upright_w,
                        common.upright_h,
                        common.fillet_r,
                        common.fn)

    # cutout for peg
    cutout_offset = (common.upright_h-common.peg_h)/2
    cutout = cube([common.peg_w+1, common.peg_w+1, common.peg_h+2], center=True)\
        .translate([0,0,-cutout_offset])

    post = difference(post, cutout)

    # assembly peg
    peg_offset = common.peg_h/2 + common.upright_h/2
    peg = cube([common.peg_w, common.peg_w, common.peg_h], center=True)\
        .translate([0,0,peg_offset])

    post = union(post,
                 peg)

    return post

def collar():
    body = cube([common.collar_w,
                 common.collar_t,
                 common.collar_h], center=True)

    # angled support
    support = wedge(common.collar_w, common.collar_support_d, common.collar_t)\
                .rotate([-90,0,0])\
                .translate([common.collar_w/2,
                            -common.collar_t/2,
                            -common.collar_h/2])

    body = union(body, support)

    # cutout for hanger tongue
    cutout_offset = [0,
                     -(common.collar_t-common.tongue_t)/2,
                     -common.collar_h/2]
    cutout = cube([common.tongue_w+1,
                   common.tongue_t+1,
                   common.collar_h*2], center=True)\
                   .translate([cutout_offset])

    body = difference(body, cutout)

    return body

def assembly(hollowed=False):
    collar_offset_comp_h = common.upright_w/2+common.collar_t/2
    collar_offset_comp_v = common.upright_h/2-common.tongue_t-common.collar_h/2

    collar_rotate_front = [0,0,0]
    collar_offset_front = [0, collar_offset_comp_h, collar_offset_comp_v]

    collar_rotate_back = [0,0,180]
    collar_offset_back = [0, -collar_offset_comp_h, collar_offset_comp_v]

    body = union(vertical(),
                 collar().rotate(collar_rotate_front).translate(collar_offset_front),
                 collar().rotate(collar_rotate_back).translate(collar_offset_back))

    if hollowed:
        diameter = common.upright_w-common.fillet_r-8
        height = common.upright_w+10
        z_spacing = 10
        z_offset = z_spacing + diameter
        
        cutout = cylinder(h=height, d=diameter)\
                    .rotate([0,90,0])\
                    .translate([-height/2, 0, 0])

        cutout_segs = [cutout.translate([0,0,2*z_offset]),
                       cutout.translate([0,0,z_offset]),
                       cutout,
                       cutout.translate([0,0,-z_offset])]

        body = body.difference(*cutout_segs)

    return body
    
