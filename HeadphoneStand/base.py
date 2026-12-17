"""
Base plate for headphone stand.
"""

from pythonscad import (cube,
                        cylinder,
                        difference,
                        union)

import HeadphoneStand.common as common

def body(outer_d,
         outer_w,
         inner_d,
         brace_w,
         h,
         fn):
    """
    Circular base with cutouts for printing effeciency.
    """
    
    # Outer ring for lateral support
    outer_ring = cylinder(h=h, d=outer_d, fn=fn)
    cutout = cylinder(h=h, d=outer_d-outer_w, fn=fn)

    outer_ring = difference(outer_ring, cutout)

    # Inner plate for post to sit on
    inner_plate = cylinder(h=h, d=inner_d, fn=fn)

    # Braces connecting outer ring to inner plate
    brace_l = outer_d - outer_w + 5
    
    brace = cube([brace_l, brace_w, h], center=True).translate([0,0,h/2])

    body = union(outer_ring,
                 inner_plate,
                 brace,
                 brace.rotate([0,0,90]),
                 )

    return body

def post(w,
         h,
         base_h):
    """
    Post for attaching upright to base.
    """
    post = cube([w, w, h], center=True)\
            .translate([0,0,h/2+base_h])
    return post

def assembly():

    b = body(common.base_d,
             common.base_ring_w,
             common.base_center_d,
             common.base_brace_w,
             common.base_h,
             common.fn)

    p = post(common.peg_w,
             common.peg_h,
             common.base_h)

    return union(b, p)
