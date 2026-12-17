
from pythonscad import union
from . import (base,
               cap,
               common,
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
                cap.assembly().translate([0,0,base_offset+common.upright_h+cap_offset])]

    for i, geo in enumerate(segments):
        segments[i] = geo.translate([0,0,expand*i])

    return union(segments)
