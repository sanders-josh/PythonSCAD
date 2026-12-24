 
from pythonscad import (cylinder,
                        sphere,
                        union)

import Snowman.common as common

def head():
    return sphere(d=common.head_d, fn=common.fn)

def nose():
    body = cylinder(h=common.nose_l, d1 = common.nose_d, d2=common.nose_tip_d, fn=common.fn, center=True)
    tip = sphere(d=common.nose_tip_d, fn=common.fn)\
            .up(common.nose_l/2)

    nose = union(body, tip)\
            .rotx(90)\
            .front(common.head_d/2-1)

    return nose

def eyes():
    v_offset = common.head_d*0.15
    h_offset = common.head_d*0.2
    
    body = sphere(d=common.eye_d, fn=common.fn).front(common.head_d/2-common.head_d*0.05)

    return union(body.up(v_offset).left(h_offset),
                 body.up(v_offset).right(h_offset))
    

def assembly():
    return union(head(),
                 nose(),
                 eyes()).up(common.head_d/2)