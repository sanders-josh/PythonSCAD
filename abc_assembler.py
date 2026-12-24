"""
Generate, slice, and preview STLs.
"""

from abc import ABC, abstractmethod
from pathlib import Path
import argparse
import sys

from libraries import slicer_utilities, stl_utilites

class Assembler(ABC):

    def __init__(self,
                 parts:list[str],
                 output_dir:Path):
        super().__init__()

        self.parts = parts
        self.output_dir = output_dir

    @property
    def sliceable(self):
        return [part for part in self.parts if part != "assembly"]

    @abstractmethod
    def geometry(self, part:str, expand:float=0):
        """
        Build the geometry for `part`. `expand` spaces out the components of the assembly.
        
        example:\n
            builders = {
                "base": HeadphoneStand.base.assembly,
                "cap": HeadphoneStand.cap.assembly,
                "upright": lambda: HeadphoneStand.upright.assembly(hollowed=True),
                "hanger": HeadphoneStand.hanger.assembly,
                "assembly": lambda: HeadphoneStand.assembly.build(expand),
            }
            return builders[part]()
        """


    def stl_name(self, part, expand):
        """
        File name for `part`'s STL; the assembly is "assembled" when together, "exploded" when spaced out.
        """
        if part == "assembly":
            return "assembled.stl" if expand == 0 else "exploded.stl"
        return f"{part}.stl"


    def main(self):
        parser = argparse.ArgumentParser(
            description="Generate, slice, and preview STLs.",
            epilog=f"PART: {', '.join(self.parts)} (all but assembly can be sliced)\n"
                "\n"
                "examples:\n"
                f"  python3 %(prog)s -b {self.sliceable[0]} -s {self.sliceable[-1]}    # build {self.sliceable[0]}; build and slice {self.sliceable[-1]}\n"
                "  python3 %(prog)s -s -o assembly    # build everything, slice every part, preview the assembly",
            formatter_class=argparse.RawDescriptionHelpFormatter)  # keep the epilog's line breaks

        # positional
        parser.add_argument("output", type=Path, nargs="?", default=self.output_dir,
                            help="output directory (default: %(default)s)")

        # options
        parser.add_argument("-b", "--build", choices=self.parts, metavar="PART", action="append",
                            help="only build these PARTS (repeatable; default: all)")
        parser.add_argument("-s", "--slice", choices=self.sliceable, metavar="PART", nargs="*", action="extend",
                            help="slice these PARTS to G-code, each on its own (no PART: all of them)")
        parser.add_argument("-o", "--show", choices=self.parts, metavar="PART",
                            help="open this part in Preview")
        parser.add_argument("-e", "--expand", type=float, default=0, help="exploded-view gap in mm")

        args = parser.parse_args()

        # -s with no PART gives [], which means all; not passing -s at all gives None.
        to_slice = list(dict.fromkeys(self.sliceable if args.slice == [] else args.slice or []))
        to_build = args.build or self.parts
        # Anything sliced or shown is rebuilt too, so you never look at a stale STL.
        parts = [part for part in self.parts if part in to_build or part in to_slice or part == args.show]

        stls = {}
        for part in parts:
            path = stl_utilites.export(self.geometry(part, args.expand),
                                       args.output / self.stl_name(part, args.expand))
            if path is None:  # export already printed the error
                return 1
            stls[part] = path

        if args.show:  # open before slicing so you can look while it runs
            stl_utilites.open(stls[args.show])

        failed = False
        for part in to_slice:
            try:
                gcode = slicer_utilities.slice_stl(stls[part])[0]
            except slicer_utilities.SliceError as e:
                print(f'Slicing {part} failed: {e}', file=sys.stderr)
                failed = True
                continue
            print(f'Sliced: {gcode}')
            for label, value in slicer_utilities.gcode_summary(gcode).items():
                print(f'  {label}: {value}')

        return 1 if failed else 0
