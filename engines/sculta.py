"""Export trusted Sculta-Pipe geometry with the optional native CLI."""

import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path


def export(source: Path, output: Path) -> None:
    """Build a Y-up GLB and sibling PNG, keeping imports disabled."""
    if source.suffix != ".sculta" or output.suffix != ".glb":
        raise ValueError("Expected a .sculta input and a .glb output")
    local = Path(__file__).resolve().parents[1] / "tools" / "bin" / "sculta"
    binary = shutil.which(os.getenv("SCULTA") or (str(local) if local.is_file() else "sculta"))
    if not binary:
        raise FileNotFoundError("Run ./setup.sh to install Sculta, or set SCULTA")
    code = source.read_bytes()
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as work:
        subprocess.run(
            [
                str(Path(binary).resolve()),
                "eval",
                "--strict",
                "--no-fs",
                "--scene",
                "--out",
                "model.glb",
                "--render",
                "model.png",
                "--view",
                "iso",
                "-",
            ],
            cwd=work,
            input=code,
            timeout=30,
            check=True,
        )
        for suffix in (".glb", ".png"):
            (Path(work) / f"model{suffix}").replace(output.with_suffix(suffix))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    export(args.source, args.output)
