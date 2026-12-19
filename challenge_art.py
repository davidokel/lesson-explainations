"""Small standalone teaching diagrams. Key facts are also in the question."""


def diagram(body):
    return f"""<svg aria-hidden="true" viewBox="0 0 340 142" width="510" xmlns="http://www.w3.org/2000/svg">
<defs><linearGradient id="case-bg" x2="0.6" y2="1"><stop stop-color="#21485a"/><stop offset="1" stop-color="#112539"/></linearGradient>
<linearGradient id="metal"><stop stop-color="#73bdca"/><stop offset=".33" stop-color="#ddf7f4"/><stop offset="1" stop-color="#5486a0"/></linearGradient></defs>
<rect width="340" height="142" fill="url(#case-bg)"/>
<g fill="#fff" font-family="system-ui,sans-serif" text-anchor="middle" font-weight="600" font-size="15">{body}</g></svg>"""


def text(x, y, s):
    return f'<text x="{x}" y="{y}">{s}</text>'


def chocolate():
    def bar(x, y, n, w, label):
        return text(53, y + 21, label) + "".join(
            f'<rect x="{x + j * w / n:.2f}" y="{y}" width="{w / n - 3}" height="33" fill="{c}" rx="4" stroke="#492f24"/><path d="M{x + 5 + j * w / n:.2f} {y + 6}h{w / n - 14}" stroke="#fff" opacity=".55" stroke-width="3"/>'
            for j in range(n)
            for c in ["#ffc261" if j < n // 2 else "#bc7851"]
        )

    return diagram(
        bar(100, 17, 2, 132, "60 g")
        + bar(100, 63, 4, 220, "100 g")
        + text(170, 127, "Gold marks your share")
    )


def dye():
    dots = ""
    for x in [34, 76, 136, 193, 247, 296]:
        for y in [64, 98]:
            dots += f'<circle cx="{x}" cy="{y}" r="8" fill="#fcaa83"/><circle cx="{x - 2}" cy="{y - 3}" r="2.7"/>'
    return diagram(
        text(55, 27, "1 litre")
        + text(219, 27, "2 litres")
        + '<rect x="10" y="38" width="320" height="88" rx="12" fill="#285a77" stroke="#b6ecec" stroke-width="2"/><path d="M116.7 38v88" stroke="white" stroke-dasharray="6 5"/>'
        + dots
    )


def cold():
    can = '<ellipse cx="0" cy="96" rx="32" ry="6" fill="#0a2032"/><rect x="-28" y="25" width="56" height="70" rx="9" fill="url(#metal)"/><ellipse cy="26" rx="27" ry="5" fill="#bbdcde" stroke="white"/><rect x="-11" y="24" width="16" height="4" rx="2" fill="#477083"/>'
    return diagram(
        "".join(
            f'<g transform="translate({x} 0)">{can}{text(0, 124, label)}</g>'
            for x, label in [(83, "Cold and sealed"), (255, "Warm and sealed")]
        )
    )


def lamp():
    return diagram(
        text(79, 29, "Tagged carbon")
        + text(263, 29, "Tomato sugar?")
        + '<circle cx="79" cy="81" r="22" fill="#ffcb59"/><circle cx="47" cy="81" r="18" fill="#ef806c"/><circle cx="111" cy="81" r="18" fill="#ef806c"/><g fill="#122b42">'
        + text(47, 86, "O")
        + text(79, 86, "C")
        + text(111, 86, "O")
        + '</g><path d="M148 81H203" stroke="#fff" stroke-dasharray="4 6" stroke-width="3"/><circle cx="262" cy="85" r="36" fill="#dc503f"/><ellipse cx="250" cy="76" rx="19" ry="21" fill="#f46f58"/><path d="M261 54l-13 -13 6 13 -22 1 21 6 -8 13 20 -12 22 5 -10 -10 11 -9 -21 5 4 -16Z" fill="#92d691"/>'
    )


def route():
    return diagram(
        '<g fill="none" stroke-width="5" stroke="#91dadc"><path d="M85 70V37H255V70"/><path stroke="#ffbb88" d="M255 70V108H85V70"/></g>'
        + text(170, 27, "Pump 1 →")
        + text(170, 132, "← Pump 2")
        + '<rect x="14" y="48" width="99" height="44" rx="13" fill="#285870"/><rect x="227" y="48" width="99" height="44" rx="13" fill="#285870"/>'
        + text(63, 76, "Body")
        + text(276, 76, "Lungs")
        + '<circle cx="170" cy="108" r="12" fill="#a0373c"/><path d="M165 103l10 10m0 -10l-10 10" stroke="white" stroke-width="3"/>'
    )


def ridge():
    return diagram(
        '<path d="M0 55L136 38L170 55L205 38L340 55V90H0" fill="#b58a61"/><path d="M0 84H340V142H0" fill="#a64d36"/><path d="M150 24H70L83 14M70 24L83 34M190 24H270L257 14M270 24L257 34" stroke="#ffda86" stroke-width="4" fill="none"/><circle cx="170" cy="113" r="18" fill="#fdad56" stroke="#ffe0ac" stroke-width="3"/>'
        + text(72, 118, "Hot rock")
        + text(270, 118, "Rising ↑")
    )


def history():
    return diagram(
        '<path d="M53 14H290L281 128H47Z" fill="#ffdfab"/><path d="M65 31H273M60 111H267" stroke="#b47b50" stroke-width="2"/><g fill="#4e3121">'
        + text(170, 63, "“We shall bake bread")
        + text(170, 89, "on Monday.”")
        + "</g>"
    )


figures = {
    "chocolate": chocolate,
    "dye": dye,
    "cold": cold,
    "lamp": lamp,
    "route": route,
    "ridge": ridge,
    "history": history,
}
