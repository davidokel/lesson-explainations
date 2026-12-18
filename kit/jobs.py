"""Write minimal independent job cards under out/. The coordinator decides which to run."""

import json
import re
from pathlib import Path


def split(source, folder):
    data = json.loads(Path(source).read_text())
    age = data["age"]
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    owners = set()
    cards = []
    for job in data.get("jobs", []):
        name = job["name"]
        if not re.fullmatch("[a-z][a-z0-9_]{1,48}", name) or name in owners:
            raise ValueError("Use unique, short job names")
        owners.add(name)
        kind = job["kind"]
        output = {
            "2d": f"kit/{name}.py",
            "3d": f"engines/kit/{name}.js",
            "fact": f"{folder}/{name}-source.txt",
        }[kind]
        task = {
            "2d": "Return a parameterised @recipe, a second use case and a 390px preview. Import only your module for the isolated test.",
            "3d": "Return reusable ES module geometry or motion with two settings and a 390px preview. Keep the lesson wrapper separate.",
            "fact": "Check the disputed claim against the official course and a primary source. Return URLs and a concise correction.",
        }[kind]
        goal = job["goal"].strip()
        test = job["check"].strip()
        if not goal or not test or len(goal) + len(test) > 600:
            raise ValueError("Provide one short goal and a concrete acceptance check")
        text = f"""Stage {age}. {goal}
Check {test}
{task}
Own only {output} and out/{name}/. Use trusted repo tools. No other edits, publishing, delegation, full lesson or parent information. Return paths, evidence and caveats in 90 words."""
        path = folder / (name + ".txt")
        path.write_text(text)
        cards.append(path)
    return cards
