"""
Non-geometry utility functions for general PythonSCAD development.
"""

from pathlib import Path
import subprocess

from pythonscad import *

DEFAULT_FILE=Path(__file__).with_name(".temp.stl")

def export_stl(geometry:PyOpenSCAD, filepath:Path=DEFAULT_FILE):
    """
    Export an stl of `geometry` in the current working directory called `filename`.

    Returns:
        file (Path): path to exported stl
    """
    try:
        for dir in filepath.parents:
            if not dir.exists():
                Path.mkdir(dir)

        geometry.export(str(filepath))
    except Exception as e:
        print(f'Unexpected Error: {e}')
        return None

    print(f'Exported: {filepath}')

    return filepath

def open_stl(file):
    """
    Open stl `file` in Preview.
    """
    subprocess.run(['open', file], check=True)

def show(geometry, filepath=DEFAULT_FILE):
    """
    Export geometry to stl and display in Preview.
    """
    try:
        filepath = export_stl(geometry, filepath)
        open_stl(filepath)
    except Exception as e:
        print(f'Unexpected Error: {e}')
    
if __name__=='__main__':
    from pythonscad import cube

    geo = cube([5, 5, 5], center=True)
    show(geo)

