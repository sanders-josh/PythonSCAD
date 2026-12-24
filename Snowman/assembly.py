
from pythonscad import (scale,
                        union)

import Snowman.common as common
from Snowman import (body,
                     hat,
                     head,
                     )

def build(expand:float=0):
    hatted_head = union(hat.assembly().up(common.head_d*0.82+expand),
                        head.assembly())

    headed_body = union(body.assembly(),
                        hatted_head.up(common.base_d*0.85+common.torso_d*0.85))

    return scale(headed_body, 0.5)
