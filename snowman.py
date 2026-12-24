
from pathlib import Path
import sys

from abc_assembler import Assembler

from Snowman import (body,
                     hat,
                     head,
                     assembly)

class SnowmanAssembler(Assembler):
    def __init__(self):
        parts = ['hat', 'head', 'body', 'assembly']
        output_dir = Path("Snowman/.stls")

        super().__init__(parts, output_dir)

    def geometry(self, part:str, expand:float=0):
        builders = {'hat': hat.assembly,
                    'head': head.assembly,
                    'body': body.assembly,
                    'assembly': lambda: assembly.build(expand)}
        return builders[part]()

if __name__=='__main__':
    assembler = SnowmanAssembler()
    sys.exit(assembler.main())
