"""
Generate, slice, and preview headphone stand STLs.
"""

from pathlib import Path
import argparse
import sys

from libraries import slicer_utilities, stl_utilites
import HeadphoneStand

PARTS = ["base", "cap", "upright", "hanger", "assembly"]
SLICEABLE = [part for part in PARTS if part != "assembly"]  # an exploded stack floats off the bed


def geometry(part, expand):
    """
    Build the geometry for `part`. `expand` spaces out the parts of the assembly.
    """
    builders = {
        "base": HeadphoneStand.base.assembly,
        "cap": HeadphoneStand.cap.assembly,
        "upright": lambda: HeadphoneStand.upright.assembly(hollowed=True),
        "hanger": HeadphoneStand.hanger.assembly,
        "assembly": lambda: HeadphoneStand.assembly.build(expand=expand),
    }
    return builders[part]()


def stl_name(part, expand):
    """
    File name for `part`'s STL; the assembly is "assembled" when together, "exploded" when spaced out.
    """
    if part == "assembly":
        return "assembled.stl" if expand == 0 else "exploded.stl"
    return f"{part}.stl"


def main():
    parser = argparse.ArgumentParser(
        description="Generate, slice, and preview headphone stand STLs.",
        epilog=f"PART: {', '.join(PARTS)} (all but assembly can be sliced)\n"
               "\n"
               "examples:\n"
               "  python3 %(prog)s -b base -b cap -s cap   # build base and cap, slice the cap\n"
               "  python3 %(prog)s -s -o assembly          # build everything, slice every part, preview the assembly",
        formatter_class=argparse.RawDescriptionHelpFormatter)  # keep the epilog's line breaks

    # positional
    parser.add_argument("output", type=Path, nargs="?", default=Path("HeadphoneStand/.stls"),
                        help="output directory (default: %(default)s)")

    # options
    parser.add_argument("-b", "--build", choices=PARTS, metavar="PART", action="append",
                        help="only build these parts (repeatable; default: all)")
    parser.add_argument("-s", "--slice", choices=SLICEABLE, metavar="PART", nargs="*", action="extend",
                        help="slice these parts to G-code, each on its own (no PART: all of them)")
    parser.add_argument("-o", "--show", choices=PARTS, metavar="PART",
                        help="open this part in Preview")
    parser.add_argument("-e", "--expand", type=float, default=0, help="exploded-view gap in mm")

    args = parser.parse_args()

    # -s with no PART gives [], which means all; not passing -s at all gives None.
    to_slice = list(dict.fromkeys(SLICEABLE if args.slice == [] else args.slice or []))
    to_build = args.build or PARTS
    # Anything sliced or shown is rebuilt too, so you never look at a stale STL.
    parts = [part for part in PARTS if part in to_build or part in to_slice or part == args.show]

    stls = {}
    for part in parts:
        path = stl_utilites.export(geometry(part, args.expand), args.output / stl_name(part, args.expand))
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


if __name__ == "__main__":
    sys.exit(main())
