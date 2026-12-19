"""Compile timed decisions into the same runtime for Pages and offline films."""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
COURSES = ROOT / "courses"


def read(name):
    return json.loads((COURSES / (name + ".json")).read_text())


def validate(checks, duration):
    last = 0
    if not isinstance(checks, list) or not checks:
        raise ValueError("Provide at least one decision")
    for q in checks:
        choices = q["choices"]
        if not (
            last < q["at"] < duration
            and len(choices) >= 2
            and type(q["correct"]) is int
            and 0 <= q["correct"] < len(choices)
            and len({pair[0].strip().casefold() for pair in choices}) == len(choices)
            and all(len(pair) == 2 and all(s.strip() for s in pair) for pair in choices)
            and all(q[k].strip() for k in ("prompt", "concept", "hint"))
        ):
            raise ValueError(f"Invalid guided decision at {q['at']}")
        last = q["at"]


def chapter():
    plan = read("matter")
    known, ids = set(), set()
    for item in plan["path"]:
        if (
            item["id"] in ids
            or not known.issuperset(item.get("requires", []))
            or known.intersection(item["teaches"])
        ):
            raise ValueError("Check concept ownership and lesson order")
        known.update(item["teaches"])
        ids.add(item["id"])
    return plan


def embed(video, steps, content):
    # A private, adjacent sidecar travels only in the compiled private player.
    sidecar = video.with_suffix(".guide.json")
    public = video.resolve().parent == ROOT / "docs"
    name = video.stem
    if public:
        checks = read("checks").get(name)
        if not checks:
            return content
        entry = next((x for x in chapter()["path"] if x["id"] == name), {})
        spec = {
            "checks": checks,
            "recall": read("recall")[name],
            "activity": entry.get("activity"),
        }
    elif sidecar.exists():
        spec = json.loads(sidecar.read_text())
    else:
        return content
    validate(spec["checks"], steps[-1]["end"])
    if len(spec["recall"]) != 2 or spec.get("activity") not in (None, "glass"):
        raise ValueError("Check recall question, answer and activity")
    names = ["guided"] + (["glass"] if spec.get("activity") else [])

    def assets(ext):
        return "\n".join((ROOT / "docs" / (n + "." + ext)).read_text() for n in names)

    encoded = json.dumps(spec).replace("<", "\\u003c")
    content = content.replace(
        "</style>", "</style><style>" + assets("css") + "</style>", 1
    )
    return (
        content.removesuffix("</html>\n")
        + f"""
<script id="guidance" type="application/json">{encoded}</script>
<script>
{assets("js")}
if(location.hash==='#guided'){{
  const guideData=JSON.parse(document.getElementById("guidance").textContent);
  movie.pause();
  const host=document.createElement('div');
  document.body.replaceChildren(host);
  guidedLesson(host, movie.getAttribute('src'), steps, guideData, null);
}}else{{
  const launch=document.createElement('button');
  launch.textContent='Start guided lesson';
  launch.onclick=()=>{{location.hash='guided';location.reload()}};
  document.body.prepend(launch);
}}
</script>
</html>
"""
    )
