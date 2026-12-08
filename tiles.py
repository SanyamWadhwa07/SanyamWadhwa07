"""Draw the README's project tiles. Each picture counts the real result: 525 dots are 525 errors caught."""
import math
import random

THEMES = {
    "light": {"card": "#f3f5f7", "line": "#d3d9e0", "ink": "#0b0f14", "muted": "#4b5563", "off": "#c3cbd4", "blue": "#1d6fd6", "green": "#3d8b1f", "red": "#d92d20"},
    "dark": {"card": "#10151c", "line": "#2a323c", "ink": "#f0f3f6", "muted": "#9aa5b1", "off": "#36404c", "blue": "#9ecbff", "green": "#6cc04a", "red": "#ff5a5a"},
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def grid(x, y, columns, count, step, shape):
    """shape(x, y, i) for each of count places, filled row by row."""
    return "".join(shape(x + i % columns * step, y + i // columns * step, i) for i in range(count))


def lit(i, count, seconds=1.6):
    return f'class="lit" style="animation-delay:{i / count * seconds:.2f}s"'


def onramp(t):
    return grid(31, 34, 35, 525, 12.55, lambda x, y, i: f'<circle {lit(i // 5, 105)} cx="{x:.1f}" cy="{y:.1f}" r="4" fill="{t["blue"]}"/>')


def duet(t):
    """100 keystrokes before and after. 49 of the first hundred never arrived."""
    lost = set(random.Random(7).sample(range(100), 49))

    def before(x, y, i):
        paint = f'fill="none" stroke="{t["red"]}" stroke-width="2"' if i in lost else f'fill="{t["blue"]}"'
        return f'<rect x="{x:.1f}" y="{y:.1f}" width="12" height="12" rx="3" {paint}/>'

    def after(x, y, i):
        return f'<rect {lit(i, 100)} x="{x:.1f}" y="{y:.1f}" width="12" height="12" rx="3" fill="{t["blue"]}"/>'

    arrow = f'<path d="M225 112h30m-10-10 10 10-10 10" fill="none" stroke="{t["muted"]}" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>'
    return grid(28, 28, 10, 100, 17.3, before) + arrow + grid(284, 28, 10, 100, 17.3, after)


def neospasm(t):
    """Four EEG channels with one spasm. An illustration, not a patient's recording."""
    out = [f'<rect class="lit" style="animation-delay:1.5s" x="262" y="22" width="104" height="192" rx="10" fill="{t["red"]}" fill-opacity=".16"/>']
    for channel in range(4):
        rng = random.Random(channel + 3)
        phase = [rng.uniform(0, math.tau) for _ in range(3)]
        points = []
        for step in range(213):
            x = 26 + step * 2
            calm = 4 * math.sin(x / 7 + phase[0]) + 3 * math.sin(x / 3.1 + phase[1]) + rng.uniform(-2, 2)
            spasm = math.exp(-(((x - 312) / 24) ** 2)) * 25 * math.sin(x / 5.5 + phase[2] / 6)
            points.append(f"{x} {46 + channel * 48 + calm + spasm:.1f}")
        out.append(f'<path class="draw" d="M{"L".join(points)}" fill="none" stroke="{t["ink"]}" stroke-width="2.4" stroke-linejoin="round" pathLength="1"/>')
    return "".join(out)


def papermind(t):
    def figure(x, y, i):
        return (
            f'<g {lit(i, 122)}><rect x="{x:.1f}" y="{y:.1f}" width="19" height="19" rx="3" fill="{t["blue"]}"/>'
            f'<path d="M{x + 4:.1f} {y + 14:.1f}l4-6 4 4 3-6" fill="none" stroke="{t["card"]}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></g>'
        )

    return grid(28, 32, 18, 122, 23.8, figure)


def konta(t):
    def bar(y, value, colour):
        return (
            f'<rect x="28" y="{y}" width="424" height="62" rx="10" fill="{t["off"]}" fill-opacity=".45"/>'
            f'<rect class="grow" x="28" y="{y}" width="{424 * value:.0f}" height="62" rx="10" fill="{colour}"/>'
        )

    return bar(42, 0.47, t["off"]) + bar(126, 0.77, t["blue"])


def sapwood(t):
    """41 questions, one leaf each. The right note came back for 39."""

    def leaf(x, y, i):
        colour = t["green"] if i < 39 else t["off"]
        return f'<g transform="translate({x:.1f} {y:.1f}) rotate(-38)"><path {lit(i, 41)} d="M-20 0C-12-15 6-16 20 0C6 16-12 15-20 0Z" fill="{colour}"/></g>'

    return grid(48, 45, 9, 41, 48, lambda x, y, i: leaf(x, 45 + (y - 45) * 0.76, i))


TILES = {
    "onramp": (onramp, "525 / 525", "Onramp", "planted errors caught"),
    "duet": (duet, "49% → 0", "Duet", "keystrokes lost"),
    "neospasm": (neospasm, "0.96", "NeoSpasm", "spasm detection AUROC"),
    "papermind": (papermind, "122 / 122", "PaperMind", "figures recovered"),
    "konta": (konta, "0.47 → 0.77", "KONTA", "NDCG@5, in the browser"),
    "sapwood": (sapwood, "95%", "Sapwood", "right note in the top 5"),
}

for slug, (picture, number, title, label) in TILES.items():
    for theme, t in THEMES.items():
        with open(f"tiles/{slug}-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 480 372" width="480" height="372" font-family="{FONT}">
<style>
.lit{{animation:lit .4s ease-out backwards}}
.draw{{animation:draw 2s linear backwards}}
.grow{{animation:grow 1.2s ease-out backwards;transform-origin:28px 0}}
@keyframes lit{{from{{opacity:0}}}}
@keyframes draw{{from{{stroke-dasharray:0 1}}to{{stroke-dasharray:1 0}}}}
@keyframes grow{{from{{transform:scaleX(0)}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<rect x="1" y="1" width="478" height="370" rx="14" fill="{t['card']}" stroke="{t['line']}" stroke-width="2"/>
{picture(t)}
<text x="26" y="288" font-size="54" font-weight="700" fill="{t['ink']}">{number}</text>
<text x="26" y="340" font-size="27" fill="{t['muted']}"><tspan font-weight="700" fill="{t['ink']}">{title}</tspan> {label}</text>
</svg>
""")
