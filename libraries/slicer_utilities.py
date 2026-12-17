"""
Slice STLs to G-code from the command line with ElegooSlicer.

ElegooSlicer (an OrcaSlicer fork) has a command-line mode, but its
--load-settings/--load-filaments options ignore a preset's `inherits` chain.
Presets only store what they change from their parent, so this module merges
each preset with its parents into a complete profile before slicing.

Command line:
    python3 libraries/slice.py model.stl                    # -> model.gcode next to the STL
    python3 libraries/slice.py a.stl b.stl -o out/ --3mf    # both on one plate, plus a .3mf to inspect
    python3 libraries/slice.py model.stl --set sparse_infill_density=20%
    python3 libraries/slice.py model.stl -- --scale 0.5     # args after -- go to ElegooSlicer as-is
    python3 libraries/slice.py --list process               # presets usable with the printer

Library:
    from libraries.slice import slice_stl
    gcode = slice_stl(Path("model.stl"))[0]
"""

import argparse
import functools
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SLICER = Path("/Applications/ElegooSlicer.app/Contents/MacOS/ElegooSlicer")
DATA_DIR = Path.home() / "Library/Application Support/ElegooSlicer"
VENDOR = "Elegoo"
KINDS = ("machine", "process", "filament")

DEFAULT_PRINTER = "Elegoo OrangeStorm Giga 0.6 nozzle"
DEFAULT_PROCESS = "0.24mm Optimal @Elegoo Giga 0.6 nozzle - Copy"
DEFAULT_FILAMENT = "Elegoo PLA @Elegoo Giga"


class SliceError(RuntimeError):
    """
    ElegooSlicer could not load the presets or slice the model.
    """


def _search_roots():
    """
    Preset directories, highest priority first: user presets, the vendor's, then the rest.
    """
    system = DATA_DIR / "system"
    others = sorted(p for p in system.iterdir() if p.is_dir() and p.name != VENDOR)
    return [DATA_DIR / "user", system / VENDOR, *others]


@functools.cache
def _presets(kind):
    """
    Map preset name -> raw JSON for every `kind` preset ('machine', 'process' or 'filament').
    """
    presets = {}
    for root in _search_roots():
        for path in sorted(root.rglob("*.json")):
            if kind not in path.relative_to(root).parts:
                continue
            try:
                data = json.loads(path.read_text())
            except (OSError, UnicodeDecodeError, json.JSONDecodeError):
                continue
            # User presets have no "type"; system dirs also hold e.g. "machine_model" files.
            if isinstance(data, dict) and "name" in data and data.get("type", kind) == kind:
                presets.setdefault(data["name"], data)
    return presets


def flatten_profile(kind, name):
    """
    Return preset `name` merged with every preset it inherits from, as one complete profile.
    """
    presets = _presets(kind)
    chain = []
    while name:
        if name not in presets:
            raise SliceError(f'No {kind} preset named "{name}". '
                             f'See: python3 libraries/slice.py --list {kind}')
        if any(p["name"] == name for p in chain):
            raise SliceError(f'{kind} preset "{name}" inherits from itself')
        chain.append(presets[name])
        name = presets[name].get("inherits", "")

    profile = {}
    for preset in reversed(chain):
        profile.update(preset)
    profile.pop("inherits", None)
    return profile


def list_presets(kind, printer=DEFAULT_PRINTER):
    """
    Names of selectable `kind` presets; process and filament presets are limited to `printer`.
    """
    names = []
    for name, data in _presets(kind).items():
        if data.get("instantiation", "true") != "true":  # abstract base presets
            continue
        if kind != "machine" and printer:
            compatible = flatten_profile(kind, name).get("compatible_printers", [])
            if compatible and printer not in compatible:
                continue
        names.append(name)
    return sorted(names)


def _setting_value(value):
    if isinstance(value, bool):
        return "1" if value else "0"
    return str(value)


def _apply_overrides(profiles, overrides):
    """
    Set each override in whichever profile defines that key (the process profile if none does).
    """
    for key, value in overrides.items():
        target = next((p for p in profiles.values() if key in p), profiles["process"])
        value = _setting_value(value)
        current = target.get(key)
        target[key] = [value] * max(len(current), 1) if isinstance(current, list) else value


def _failure_message(result, log, saved_log):
    code = result.returncode - 256 if result.returncode > 127 else result.returncode
    lines = [f"ElegooSlicer exited with code {code}."]
    if log.exists():  # the slicer's error lines are at the end of its log
        shutil.copy(log, saved_log)
        tail = log.read_text(errors="replace").strip().splitlines()[-8:]
        lines += ["Last log lines:", *(f"  {line}" for line in tail), f"Full log: {saved_log}"]
    return "\n".join(lines)


def slice_stl(stls, output_dir=None, printer=DEFAULT_PRINTER, process=DEFAULT_PROCESS,
              filament=DEFAULT_FILAMENT, overrides=None, export_3mf=False,
              arrange=True, orient=False, slicer_args=()):
    """
    Slice `stls` into G-code with ElegooSlicer.

    Args:
        stls: an STL path, or a list of STL paths to arrange onto one plate.
        output_dir: where to write the output; defaults to the first STL's directory.
        printer, process, filament: preset names as they appear in ElegooSlicer.
        overrides: settings that replace the presets' values, e.g. {"sparse_infill_density": "20%"}.
        export_3mf: also write a sliced .3mf project to inspect in ElegooSlicer.
        arrange: center the model(s) on the bed.
        orient: let the slicer rotate the model(s) to its preferred print orientation.
        slicer_args: extra ElegooSlicer arguments, e.g. ["--scale", "0.5"].

    Returns:
        files (list[Path]): G-code per plate (usually one), then the .3mf if requested.
        Output is named after the first STL: model.gcode, or model_plate_N.gcode for several plates.
    """
    stls = [Path(stls)] if isinstance(stls, (str, Path)) else [Path(s) for s in stls]
    for stl in stls:
        if not stl.is_file():
            raise FileNotFoundError(f"STL not found: {stl}")
    if not SLICER.exists():
        raise SliceError(f"ElegooSlicer not found at {SLICER}")
    output_dir = Path(output_dir) if output_dir else stls[0].parent
    stem = stls[0].stem

    profiles = {"machine": flatten_profile("machine", printer),
                "process": flatten_profile("process", process),
                "filament": flatten_profile("filament", filament)}
    _apply_overrides(profiles, overrides or {})

    with tempfile.TemporaryDirectory(prefix="elegoo_slice_") as workdir:
        workdir = Path(workdir)
        paths = {}
        for kind, profile in profiles.items():
            paths[kind] = workdir / f"{kind}.json"
            paths[kind].write_text(json.dumps(profile, indent=1))
        out = workdir / "out"
        out.mkdir()
        log = workdir / "slicer.log"

        command = [str(SLICER),
                   "--load-settings", f"{paths['machine']};{paths['process']}",
                   "--load-filaments", str(paths["filament"]),
                   "--arrange", "1" if arrange else "0",
                   "--orient", "1" if orient else "0",
                   "--slice", "0",
                   "--outputdir", str(out),
                   "--debug", "3", "--logfile", str(log),
                   *(["--export-3mf", "sliced.3mf"] if export_3mf else []),
                   *slicer_args,
                   *(str(stl.resolve()) for stl in stls)]
        result = subprocess.run(command, cwd=workdir, capture_output=True, text=True)

        gcodes = sorted(out.glob("plate_*.gcode"), key=lambda p: int(p.stem.split("_")[1]))
        if result.returncode != 0 or not gcodes:
            output_dir.mkdir(parents=True, exist_ok=True)
            raise SliceError(_failure_message(result, log, output_dir / f"{stem}.slice.log"))

        output_dir.mkdir(parents=True, exist_ok=True)
        written = []
        for gcode in gcodes:
            name = f"{stem}.gcode" if len(gcodes) == 1 else f"{stem}_{gcode.stem}.gcode"
            written.append(Path(shutil.move(gcode, output_dir / name)))
        if export_3mf:
            project = next(workdir.rglob("sliced.3mf"), None)
            if project is None:
                raise SliceError("Slicing succeeded but ElegooSlicer did not write the .3mf")
            written.append(Path(shutil.move(project, output_dir / f"{stem}.3mf")))

    return written


def gcode_summary(gcode):
    """
    Read layer count, height, filament use and print time from a G-code file's comments.
    """
    wanted = {"; total layer number:": "layers",
              "; max_z_height:": "height (mm)",
              "; total filament used [g] =": "filament (g)",
              "; estimated printing time (normal mode) =": "print time"}
    summary = {}
    with open(gcode, "rb") as f:
        head = f.read(4096)
        f.seek(max(f.seek(0, 2) - 256 * 1024, 0))  # summary sits just before the config block
        text = (head + b"\n" + f.read()).decode(errors="replace")
    for line in text.splitlines():
        for prefix, label in wanted.items():
            if line.startswith(prefix) and label not in summary:
                summary[label] = line[len(prefix):].strip()
    return summary


def _parse_override(text):
    key, sep, value = text.partition("=")
    if not sep or not key:
        raise argparse.ArgumentTypeError(f'expected KEY=VALUE, got "{text}"')
    return key.strip(), value.strip()


def main(argv=None):
    argv = sys.argv[1:] if argv is None else list(argv)
    slicer_args = []
    if "--" in argv:
        split = argv.index("--")
        argv, slicer_args = argv[:split], argv[split + 1:]

    parser = argparse.ArgumentParser(
        description="Slice STLs to G-code with ElegooSlicer.",
        epilog="Arguments after -- go to ElegooSlicer unchanged, e.g. -- --scale 0.5 --rotate 90")
    parser.add_argument("stls", nargs="*", type=Path, help="STL files; several share one plate")
    parser.add_argument("-o", "--output-dir", type=Path,
                        help="output directory (default: the first STL's directory)")
    parser.add_argument("--printer", default=DEFAULT_PRINTER, help="default: %(default)s")
    parser.add_argument("--process", default=DEFAULT_PROCESS, help="default: %(default)s")
    parser.add_argument("--filament", default=DEFAULT_FILAMENT, help="default: %(default)s")
    parser.add_argument("--set", dest="overrides", action="append", default=[],
                        type=_parse_override, metavar="KEY=VALUE",
                        help="override a setting, e.g. --set sparse_infill_density=20%%")
    parser.add_argument("--3mf", dest="export_3mf", action="store_true",
                        help="also write a sliced .3mf to inspect in ElegooSlicer")
    parser.add_argument("--orient", action="store_true",
                        help="let the slicer choose the print orientation")
    parser.add_argument("--no-arrange", dest="arrange", action="store_false",
                        help="keep the STL's position instead of centering it on the bed")
    parser.add_argument("--list", choices=KINDS,
                        help="list presets of this kind (usable with --printer) and exit")
    args = parser.parse_args(argv)

    if args.list:
        print("\n".join(list_presets(args.list, args.printer)))
        return 0
    if not args.stls:
        parser.error("give at least one STL file")

    try:
        written = slice_stl(args.stls, args.output_dir, args.printer, args.process,
                            args.filament, dict(args.overrides), args.export_3mf,
                            args.arrange, args.orient, slicer_args)
    except (SliceError, FileNotFoundError) as e:
        print(f"Slicing failed: {e}", file=sys.stderr)
        return 1

    for path in written:
        print(f"Sliced: {path}")
        if path.suffix == ".gcode":
            for label, value in gcode_summary(path).items():
                print(f"  {label}: {value}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
