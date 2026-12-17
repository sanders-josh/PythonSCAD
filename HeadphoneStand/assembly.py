
from pythonscad import union
from . import (base,
               cap,
               common,
               hanger,
               upright)

def build(expand:int=0):
    """
    Combine parts into single geometry. Use 'expand' to space them out for viewing.
    """
    base_offset = common.base_h
    upright_offset = common.upright_h/2
    cap_offset = common.cap_h/2

    segments = [base.assembly(),
                upright.assembly(hollowed=True).translate([0,0,base_offset+upright_offset]),
                cap.assembly().translate([0,0,base_offset+common.upright_h+cap_offset]),
                ]

    for i, geo in enumerate(segments):
        segments[i] = geo.translate([0,0,expand*i])

        if i not in [0,len(segments)-1]:
            hanger_offset_y = common.upright_w/2
            hanger_offset_z = base_offset+common.upright_h-common.tongue_t
            y = hanger_offset_y+expand
            z = (hanger_offset_z+expand)*i + expand

            # add hangers for each upright
            hanger_f = hanger.assembly().translate([0, y, z])
            hanger_b = hanger.assembly().rotate([0,0,180]).translate([0,-y, z])
            segments[i] = union(segments[i], hanger_f, hanger_b)

    return union(segments)
