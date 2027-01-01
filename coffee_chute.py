
from pathlib import Path
import sys

from abc_assembler import Assembler

from CoffeeChute import (body,
                         assembly)

class ChuteAssembler(Assembler):
    def __init__(self):
        parts = ['body', 'assembly']
        output_dir = Path("CoffeeChute/.stls")

        super().__init__(parts, output_dir)

    def geometry(self, part:str, expand:float=0):
        builders = {'body': body.assembly,
                    'assembly': lambda: assembly.build(expand)}
        return builders[part]()

if __name__=='__main__':
    assembler = ChuteAssembler()
    sys.exit(assembler.main())
