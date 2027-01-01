
from typing import TYPE_CHECKING

from pythonscad import (cube,
                        cylinder,
                        difference,
                        hull)

from libraries.geometries import rounded_rect_prism

import CoffeeChute.common as common

if TYPE_CHECKING:
    from pythonscad import PyOpenSCAD

def base():
    return cylinder(h=common.lip_h+2, d=common.lip_od, fn=common.fn)


def cup_lip():
    # model lip to create a cutout in the cute base
    return difference(cylinder(h=common.lip_h, d=common.lip_od+4, fn=common.fn),
                      cylinder(h=common.lip_h+2, d=common.lip_od-common.lip_t*2, fn=common.fn))


def cup_opening():
    opening = cylinder(h=common.lip_h+4, d=common.lip_od-common.lip_t*4, fn=common.fn)

    return opening


def entrance(translate=True):
    body = rounded_rect_prism(l=common.chute_l+common.lip_t,
                              w=common.chute_w+common.lip_t,
                              h=10,
                              r=5, fn=common.fn)

    if translate:
        body = entrance_translate(body)

    return body


def entrance_opening(translate=True):
    opening = rounded_rect_prism(l=common.chute_l,
                                 w=common.chute_w,
                                 h=12,
                                 r=5, fn=common.fn)

    if translate:
        opening = entrance_translate(opening)

    return opening


def entrance_translate(body:PyOpenSCAD):
    return body.rotx(common.chute_angle).up(common.chute_dist).front(common.chute_offset)


def main_body():
    return hull(base(),
                entrance())


def entrance_overhang():
    body = entrance(translate=False).difference(entrance_opening(translate=False))

    extension = body.up(1.2)
    body = extension.difference(body)

    body = body.rotx(common.chute_angle)

    # remove back face
    removal = cube([common.chute_l+5, common.chute_w, 15], center=True).rotx(-45).front(common.chute_w-5).up(8)

    return body.difference(removal).up(common.chute_dist).front(common.chute_offset)


def assembly():
    body = main_body()

    funnel = hull(cup_opening(),
                  entrance_opening())

    body = body.union(entrance_overhang())

    body = body.difference(funnel,
                           cup_lip())


    return body
