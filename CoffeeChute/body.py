
from typing import TYPE_CHECKING

from pythonscad import (cylinder,
                        difference,
                        hull,
                        union)

from libraries.geometries import rounded_rect_prism

import CoffeeChute.common as common

if TYPE_CHECKING:
    from pythonscad import PyOpenSCAD

def base():
    return cylinder(h=common.lip_h+2, d=common.lip_od+4, fn=common.fn)


def cup_lip():
    # model lip to create a cutout in the cute base
    return difference(cylinder(h=common.lip_h, d=common.lip_od, fn=common.fn),
                      cylinder(h=common.lip_h+2, d=common.lip_od-common.lip_t*2, fn=common.fn))


def cup_opening():
    opening = cylinder(h=common.lip_h+4, d=common.lip_od-common.lip_t*4, fn=common.fn)

    return opening


def entrance():
    body = rounded_rect_prism(l=common.chute_l+common.lip_t,
                              w=common.chute_w+common.lip_t,
                              h=10,
                              r=5, fn=common.fn)

    body = entrance_translate(body)

    return body


def entrance_opening():
    opening = rounded_rect_prism(l=common.chute_l,
                                 w=common.chute_w,
                                 h=12,
                                 r=5, fn=common.fn)

    opening = entrance_translate(opening)

    return opening


def entrance_translate(body:PyOpenSCAD):
    return body.rotx(common.chute_angle).up(common.chute_dist).front(common.chute_offset)


def main_body():
    return hull(base(),
                entrance())


def assembly():
    body = main_body()

    # opening into cup and cutout for lip
    # body = body.difference(cup_opening())

    # opening from grinder chute
    # body = body.difference(entrance_opening())

    funnel = hull(cup_opening(),
                  entrance_opening())

    body = body.difference(funnel,
                           cup_lip())

    return body
