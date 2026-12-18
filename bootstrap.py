"""Make a fresh clone ready to build lessons. Safe to run again at any time.

    ./setup.sh            install or repair everything, then check it
    ./setup.sh --check    report what is present without changing anything
    ./setup.sh --manim    also install the optional Manim engine

Installs Python packages, locked Node packages, a Chromium build if none is
present, the verified Kokoro voices and a verified Sculta binary. FFmpeg comes
from the system package manager; the script says exactly what to run.
"""

import argparse
import hashlib
import io
import os
import platform
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path
from urllib.request import urlopen

ROOT = Path(__file__).resolve().parent
SCULTA = ROOT / "tools" / "bin" / "sculta"
SCULTA_URL = "https://github.com/wrong-nebula/sculta/releases/download/v0.4.7/"
# Published release checksums for v0.4.7. Sculta is GPL-3.0-or-later and is
# downloaded, never committed.
SCULTA_BUILDS = {
    ("Linux", "x86_64"): ("sculta-linux-x86_64-musl.tar.gz", "6372c368ff2fd2c5525d400ef1746ea8765617c0c0f701809933027d6d107f29"),
    ("Linux", "aarch64"): ("sculta-linux-aarch64-musl.tar.gz", "214a9b47ebfdcca1d7e2f16b012c8f73300663c81f85b783384d12f1ae4e532d"),
    ("Darwin", "arm64"): ("sculta-macos-aarch64.tar.gz", "5dad2c36edd2341759995ee164d1462e0f54d67aeedbf73d1cc2a4467e7ae554"),
    ("Darwin", "x86_64"): ("sculta-macos-x86_64.tar.gz", "df10df3d161469af1540b35d14dcd3450871097845d17a4dda5904c4a93af9cc"),
}


def run(*cmd, **kw):
    print("  $", " ".join(map(str, cmd)))
    return subprocess.run(cmd, cwd=ROOT, check=True, **kw)


def quiet(*cmd):
    try:
        return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired):
        return None


def check_ffmpeg():
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        return False, "missing: " + ("brew install ffmpeg" if sys.platform == "darwin" else "sudo apt-get install -y ffmpeg")
    encoders = quiet("ffmpeg", "-hide_banner", "-encoders")
    if not encoders or "libx264" not in encoders.stdout:
        return False, "FFmpeg lacks libx264. Install a full FFmpeg build."
    return True, shutil.which("ffmpeg")


def check_python():
    missing = []
    for module in ("PIL", "numpy", "kokoro_onnx"):
        try:
            __import__(module)
        except ImportError:
            missing.append(module)
    return not missing, "ok" if not missing else "missing " + ", ".join(missing)


def check_node():
    if not shutil.which("node") or not shutil.which("npm"):
        return False, "missing: install Node 22+ from nodejs.org"
    version = quiet("node", "--version").stdout.strip()
    if int(version.lstrip("v").split(".")[0]) < 22:
        return False, f"{version} is too old. Install Node 22+"
    if not (ROOT / "node_modules" / "three").is_dir():
        return False, f"{version}, packages not installed"
    return True, version


def check_chromium():
    found = quiet("node", "engines/chrome.mjs") if shutil.which("node") else None
    if found and found.returncode == 0:
        return True, found.stdout.strip()
    return False, "missing"


def check_voices():
    sys.path.insert(0, str(ROOT))
    from models import FILES

    folder = ROOT / "out" / "models"
    for name, (_, digest) in FILES.items():
        path = folder / name
        if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            return False, "not downloaded (about 116 MB)"
    return True, str(folder)


def check_sculta():
    if SCULTA.is_file():
        out = quiet(str(SCULTA), "--version")
        if out and out.returncode == 0:
            return True, out.stdout.strip()
    return False, "missing"


CHECKS = [
    ("FFmpeg", check_ffmpeg),
    ("Python packages", check_python),
    ("Node packages", check_node),
    ("Chromium", check_chromium),
    ("Kokoro voices", check_voices),
    ("Sculta", check_sculta),
]


def install_python(manim):
    try:
        run(sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", "requirements.txt")
    except subprocess.CalledProcessError:
        venv = ROOT / ".venv"
        if sys.prefix != sys.base_prefix:
            raise
        # A system Python that refuses packages: use a project environment instead.
        print("  This Python refuses new packages. Creating .venv for the project.")
        run(sys.executable, "-m", "venv", str(venv))
        python = venv / ("Scripts/python.exe" if sys.platform == "win32" else "bin/python")
        os.execv(str(python), [str(python), __file__, *sys.argv[1:]])
    if manim:
        run(sys.executable, "-m", "pip", "install", "--disable-pip-version-check", "-q", "-r", "engines/requirements.txt")


def install_node():
    run("npm", "ci", "--ignore-scripts", "--no-audit", "--no-fund", "--loglevel=error")


def install_chromium():
    run("node", "node_modules/playwright-core/cli.js", "install", "chromium")


def install_voices():
    run(sys.executable, "models.py")


def install_sculta():
    key = (platform.system(), platform.machine().replace("amd64", "x86_64").replace("AMD64", "x86_64"))
    if key not in SCULTA_BUILDS:
        raise RuntimeError(f"No Sculta build for {key}. Build v0.4.7 from source (engines/sculta.md).")
    name, digest = SCULTA_BUILDS[key]
    print("  downloading", name)
    with urlopen(SCULTA_URL + name, timeout=120) as response:
        data = response.read()
    if hashlib.sha256(data).hexdigest() != digest:
        raise RuntimeError("Sculta download failed checksum verification")
    with tarfile.open(fileobj=io.BytesIO(data)) as archive:
        member = archive.getmember("sculta")
        SCULTA.parent.mkdir(parents=True, exist_ok=True)
        SCULTA.write_bytes(archive.extractfile(member).read())
    SCULTA.chmod(0o755)


INSTALL = {
    "Node packages": install_node,
    "Chromium": install_chromium,
    "Kokoro voices": install_voices,
    "Sculta": install_sculta,
}


def report():
    ready = True
    for name, check in CHECKS:
        ok, detail = check()
        ready &= ok
        print(f"  {'✓' if ok else '✗'} {name:16} {detail}")
    return ready


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check", action="store_true", help="Report only")
    parser.add_argument("--manim", action="store_true", help="Also install Manim")
    args = parser.parse_args()
    if sys.version_info < (3, 10):
        sys.exit("Use Python 3.10 or newer")
    if args.check:
        sys.exit(0 if report() else 1)
    print("Python packages")
    install_python(args.manim)
    for name, check in CHECKS:
        if name in INSTALL and not check()[0]:
            if name == "Chromium" and not check_node()[0]:
                continue
            print(name)
            try:
                INSTALL[name]()
            except (subprocess.CalledProcessError, RuntimeError, OSError) as e:
                print("  could not install:", e)
    print("\nStatus")
    if report():
        python = "python" if sys.prefix == sys.base_prefix else ".venv/bin/python"
        if python != "python":
            print("\nPackages live in .venv: run `source .venv/bin/activate` in each new shell.")
        print(f"\nReady. Try: {python} render.py sunlight")
    else:
        print("\nFix the items marked ✗, then run ./setup.sh again.")
        sys.exit(1)


if __name__ == "__main__":
    main()
