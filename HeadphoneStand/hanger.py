"""
Headphone hanger.
"""

from pythonscad import (cube,
                        cylinder,
                        difference,
                        hull,
                        union)

import HeadphoneStand.common as common
from libraries.geometries import wedge

def arch():
    # create tube as base shape
    body = difference(cylinder(h=common.arch_d, d=common.arch_di, fn=common.fn, center=True),
                      cylinder(h=common.arch_d+1, d=common.arch_di-common.arch_t, fn=common.fn, center=True))

    # cut bottom of tube to create arch
    cut_height = common.arch_d-common.arch_h
    cut = cube([common.arch_di+1, common.arch_di, common.arch_d+1], center=True).translate([0, -cut_height, 0])
    body = difference(body, cut)


    # center arch peak at origin and correct orientation
    body = body.rotate([90,0,0])\
            .translate([0, common.arch_d/2, -common.arch_di/2+common.arch_t/2])

    return body

def tongue():
    tongue_l = common.collar_h+common.collar_support_d
    body = cube([common.tongue_w, common.tongue_t, tongue_l], center=True)\
            .translate([0,common.tongue_t/2,-tongue_l/2])

    ramp = wedge(common.tongue_w, common.collar_support_d, common.collar_t)\
                    .rotate([90,0,0])\
                    .translate([common.tongue_w/2,common.collar_t,-tongue_l])
                    # .translate([common.collar_w/2,
                    #             -common.collar_t/2,
                    #             -common.collar_h/2])

    body = difference(body, ramp)

    return body


def lip():
    body = cube([15, 3, 5])
    rounded = cylinder(h=15, d=3, fn=common.fn).rotate([0,90,0]).translate([0, 1.5, 5])
    ramp = wedge(15, 5, 5).rotate([0,0,180])

    # center on origin in z and align with back of arch in y
    body = hull(body, rounded, ramp).translate([-15/2, -3, -5/2])
    # shift to intersect the middle of the arch on the front edge
    body = body.translate([0, common.arch_d, common.arch_perch_h+common.arch_t/2])

    return body


def assembly():
    perch = cube([common.collar_w, common.collar_t, common.arch_perch_h], center=True)\
            .translate([0,common.collar_t/2,common.arch_perch_h/2])
    body = union(arch().translate([0,0,common.arch_perch_h]),
                 perch,
                 tongue(),
                 lip())

    return body

