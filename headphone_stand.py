"""
Generate and show headphonestand stl.
"""

from pathlib import Path
import sys

from libraries import stl_utilites
import HeadphoneStand

show = '--show' in sys.argv
slice = '--slice' in sys.argv

directory = Path.cwd() / "HeadphoneStand" / ".stls"

base = HeadphoneStand.base.assembly()
stl_utilites.export(base, directory / "base.stl")

cap = HeadphoneStand.cap.assembly()
stl_utilites.export(cap, directory / "cap.stl")

upright = HeadphoneStand.upright.assembly(hollowed=True)
stl_utilites.export(upright, directory / "upright.stl")

hanger = HeadphoneStand.hanger.assembly()
stl_utilites.export(hanger, directory / "hanger.stl")

assembly = HeadphoneStand.assembly.build(expand=0)
filepath = stl_utilites.export(assembly, directory / "assembled.stl")

if show:
    stl_utilites.show(assembly, filepath, export=False)