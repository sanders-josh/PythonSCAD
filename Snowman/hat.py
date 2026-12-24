
from pythonscad import (cylinder,
                        square,
                        rotate_extrude,
                        union)

import Snowman.common as common

def body():
    brim = cylinder(h=common.hat_brim_t, d=common.hat_brim_d, fn=common.fn, center=True)\
            .up(common.hat_brim_t/2) # place bottom face at Z=0
    
    top = cylinder(h=common.hat_h, d1=common.hat_bottom_d, d2=common.hat_top_d, fn=common.fn, center=True)\
            .up(common.hat_h/2+common.hat_brim_t-1) # place bottom face on top of brim

    return union(top, brim)

def ribbon():
    profile = square([common.hat_ribbon_t, common.hat_ribbon_h])\
                .right(common.hat_bottom_d/2)

    ribbon = rotate_extrude(profile, fn=common.fn)\
                .up(common.hat_brim_t)

    return ribbon

def assembly():
    return union(body(), ribbon())