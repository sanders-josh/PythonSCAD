
from pythonscad import (linear_extrude,
                        polygon,
                        square)

def rounded_cube(w, h, r, fn):
    """
    Create a cube of `width`x`height` with verticle
    corners filleted at `radius` with count `fn` edges.
    """
    return rounded_rect_prism(w, w, h, r, fn)

def rounded_rect_prism(l, w, h, r, fn):
    """
    Create a rectangular prism of `length`x`width`x`height`
    with vertical corners filleted at `radius` with count `fn` edges.
    """
    base_2d = square([l - 2*r, w - 2*r], center=True).offset(r=r, fn=fn)
    body = linear_extrude(base_2d, height=h, center=True)

    return body

def wedge(w, d, h):
    # Right-triangle profile in the XY plane
    profile = polygon([[0, 0], [h, 0], [0, d]])

    # extruded along Z, then rotated upright
    body = linear_extrude(profile, height=w)\
            .rotate([0, -90, 0])
            #.translate([w/2, d/2, h/2])

    return body

