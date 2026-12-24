"""
Generate, slice, and preview headphone stand STLs.
"""

from pathlib import Path
import sys

from abc_assembler import Assembler
import HeadphoneStand

class HeadphoneStandAssembler(Assembler):

    def __init__(self):
        parts = ["base", "cap", "upright", "hanger", "assembly"]
        output_dir = Path("HeadphoneStand/.stls")

        super().__init__(parts, output_dir)

    def geometry(self, part:str, expand:float=0):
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

if __name__ == "__main__":

    assembler = HeadphoneStandAssembler()
    sys.exit(assembler.main())
