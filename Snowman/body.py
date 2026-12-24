
from pythonscad import (sphere,
                        union)

import Snowman.common as common

def torso():
    body = sphere(d=common.torso_d, fn=common.fn)
    button = sphere(d=common.button_d, fn=common.fn)\
                .front(common.torso_d/2)\
                .up(common.torso_d*0.05)

    body = union(body,
                 button, #middle button
                 button.up(common.torso_d*0.15).back(common.torso_d*0.05), #top button
                 button.down(common.torso_d*0.15), # bottom button
                 )

    return body.up(common.torso_d/2)

def bottom():
    body = sphere(d=common.base_d, fn=common.fn)\
            .up(common.base_d/2)

    return body

def assembly():
    return union(bottom(),
                 torso().up(common.base_d*0.85))# - common.base_d*0.002))
