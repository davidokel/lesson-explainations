"""Package the transparent Three.js shot for the portable renderer."""

from PIL import Image

if __name__ == "__main__":
    frames = [Image.open(f"out/cake-96/{i:04d}.png").convert("RGBA") for i in range(96)]
    frames[0].save(
        "assets/cake-turn.webp",
        save_all=True,
        append_images=frames[1:],
        duration=42,
        loop=0,
        quality=86,
        method=3,
    )
