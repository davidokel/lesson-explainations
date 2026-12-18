"""Private per-shot cache. Render video only, then mux the measured soundtrack once."""

import ast
import hashlib
import math
import subprocess
import tempfile
from pathlib import Path

from PIL import __version__ as pillow_version


def drawing_version(module, fps):
    # A lesson can opt into reuse for pure painters by declaring all external
    # inputs. Other lessons still render correctly without persistent caching.
    if not hasattr(module, "DRAWING_INPUTS"):
        return None
    root = Path(__file__).parent
    tree = ast.parse(Path(module.__file__).read_text())
    tree.body = [
        node
        for node in tree.body
        if not (
            isinstance(node, ast.Assign)
            and len(node.targets) == 1
            and isinstance(node.targets[0], ast.Name)
            and node.targets[0].id == "SCENES"
        )
    ]
    h = hashlib.sha256(repr((fps, pillow_version, ast.dump(tree))).encode())
    for name in (
        "motion.py",
        "dialogue.py",
        "effects.py",
        "clips.py",
        "assets/Fredoka.ttf",
        "assets/OpenSans-Bold.ttf",
        *module.DRAWING_INPUTS,
    ):
        path = root / name
        h.update(str(path).encode())
        with path.open("rb") as f:
            for data in iter(lambda: f.read(1024 * 1024), b""):
                h.update(data)
    base = h.hexdigest()
    uses = getattr(module, "SHOT_FILMS", {})
    local = getattr(module, "SHOT_INPUTS", {})
    if not uses and not local:
        return base
    versions = {"": base}
    hashes = {}
    for key in set(uses) | set(local):
        if not key or key not in {s.visual_key for s in module.SCENES}:
            raise ValueError(f"Unknown visual key {key!r}")
        digest = h.copy()
        deps = list(local.get(key, ()))
        if key in uses:
            film = uses[key]
            deps.extend(["film.py", f"out/{film}-{module.FILMS[film]}/version"])
        for dep in deps:
            if dep not in hashes:
                hashes[dep] = hashlib.sha256((root / dep).read_bytes()).digest()
            digest.update(str(dep).encode())
            digest.update(hashes[dep])
        versions[key] = digest.hexdigest()
    return versions


def encode(scene, path, fps):
    args = [
        "ffmpeg",
        "-v",
        "error",
        "-f",
        "rawvideo",
        "-pix_fmt",
        "rgb24",
        "-s",
        "1280x720",
        "-r",
        str(fps),
        "-i",
        "-",
        "-c:v",
        "libx264",
        "-crf",
        "19",
        "-preset",
        "veryfast",
        "-pix_fmt",
        "yuv420p",
        "-video_track_timescale",
        "24000",
        str(path),
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as proc:
        for i in range(math.ceil(scene.seconds * fps)):
            proc.stdin.write(scene.frame(i / fps).tobytes())
    if proc.returncode:
        raise RuntimeError(f"Failed to encode {scene.title}")


def assemble(scenes, video, audio, fps, version, stats):
    cache = video.parent / ".shots"
    cache.mkdir(exist_ok=True)
    hits = 0
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        base = Path(tmp)
        manifest = []
        for i, scene in enumerate(scenes):
            reuse = bool(version and scene.visual_key)
            values = {
                k: v for k, v in vars(scene).items() if k not in ("paint", "hint")
            }
            stamp = (
                version.get(scene.visual_key, version[""])
                if isinstance(version, dict)
                else version
            )
            key = hashlib.sha256(repr((stamp, values)).encode()).hexdigest()
            clip = cache / (key + ".mp4") if reuse else base / f"{i}.mp4"
            if clip.exists() and clip.stat().st_size:
                hits += 1
            else:
                pending = base / "pending.mp4"
                encode(scene, pending, fps)
                pending.replace(clip)
            ref = "../" + clip.name if reuse else clip.name
            manifest.append(
                f"file '{ref}'\nduration {math.ceil(scene.seconds * fps) / fps:.9f}\n"
            )
        listing = base / "shots.txt"
        listing.write_text("".join(manifest))
        dest = base / "final.mp4"
        cmd = [
            "ffmpeg",
            "-v",
            "error",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(listing),
        ]
        if audio:
            cmd += ["-i", str(audio), "-c:a", "aac", "-b:a", "96k", "-ar", "48000"]
        subprocess.run(
            [*cmd, "-c:v", "copy", "-movflags", "+faststart", str(dest)], check=True
        )
        subprocess.run(
            ["ffmpeg", "-v", "error", "-xerror", "-i", str(dest), "-f", "null", "-"],
            check=True,
        )
        dest.replace(video)
    stats.update(shots_rendered=len(scenes) - hits, shots_reused=hits)
