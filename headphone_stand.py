"""
Generate and show headphonestand stl.
"""

from pathlib import Path

from libraries import utilities
import HeadphoneStand

directory = Path.cwd() / "HeadphoneStand" / ".stls"

base = HeadphoneStand.base.assembly()
utilities.export_stl(base, directory / "base.stl")

cap = HeadphoneStand.cap.assembly()
utilities.export_stl(cap, directory / "cap.stl")

upright = HeadphoneStand.upright.assembly(hollowed=True)
utilities.export_stl(upright, directory / "upright.stl")

assembly = HeadphoneStand.assembly.build(expand=50)
utilities.export_stl(assembly, directory / "assembled.stl")