"""
Cap that covers the post on the topmost upgright.
"""

from pythonscad import cube, difference

from libraries.geometries import rounded_cube
import HeadphoneStand.common as common

def assembly():
    # main body with rounded vertical edges
    body = rounded_cube(common.upright_w, common.cap_h, common.fillet_r, common.fn)

    # remove center section to fit post 
    cutout_offset = (common.cap_h-common.peg_h)/2
    cutout = cube([common.peg_w, common.peg_w, common.peg_h+2], center=True).translate([0,0,-cutout_offset])

    return difference(body, cutout)
