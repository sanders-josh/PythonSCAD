"""
Base plate for headphone stand.
"""

from pythonscad import (circle,
                        cube,
                        cylinder,
                        union)

import HeadphoneStand.common as common
from libraries.geometries import rounded_cube

def body():
    """
    Circular base with cutouts for printing effeciency.
    """
    
    # Outer ring for lateral support
    outer_ring = rounded_cube(w=common.base_d, h=common.base_h, r=common.fillet_r, fn=common.fn)\
                    .up(common.base_h/2)

    # remove middle section of outer ring
    removal = rounded_cube(w=common.base_d-common.base_ring_w*2, h=common.base_h+2, r=common.fillet_r, fn=common.fn)\
                    .up(common.base_h/2+1)

    outer_ring = outer_ring.difference(removal)

    # Inner plate for post to sit on
    inner_plate = rounded_cube(w=common.upright_w, h=common.base_h, r=common.fillet_r, fn=common.fn)\
                    .up(common.base_h/2)

    # Braces connecting outer ring to inner plate
    brace = cylinder(h=common.base_d, r=common.base_h, center=True)

    body = union(outer_ring,
                 inner_plate,
                 brace.rotx(90),#.up(common.base_h/2),
                 brace.roty(90))#.up(common.base_h/2))

    # remove bottom half of outer ring and cylinder braces for flat face
    removal = cube([common.base_d+2*common.base_h+1, common.base_d+2*common.base_h+1, common.base_h+2], center=True)\
                .down(common.base_h/2+1)

    body = body.difference(removal)

    return body

def post():
    """
    Post for attaching upright to base.
    """
    post = cube([common.peg_w, common.peg_w, common.peg_h], center=True)\
            .up(common.peg_h/2+common.base_h)
    return post

def assembly():

    b = body().union(post())

    return b
