"""Draw the README's tree and write its open source list from prs.json.

Every merged pull request is a ring, oldest at the centre. Every one in review is a leaf.
"""
import json
import math
import re
from collections import Counter
from html import escape

NAMES = {
    "abhigyanpatwari": "GitNexus",
    "atlanai": "Atlan",
    "confident-ai": "DeepEval",
    "docling-project": "Docling",
    "Get-Concord-AI": "Concord",
    "lancedb": "LanceDB",
    "mlflow": "MLflow",
    "pydantic": "Pydantic",
}
# One colour per project, in order of first merge. Later projects share the last one.
RINGS = ["#1d6fd6", "#b4237a", "#0d7f74", "#6b3fc9", "#dd5a1c", "#111820", "#68727e"]
THEMES = {
    "light": {"ink": "#0b0f14", "muted": "#4b5563", "leaf": "#3d8b1f", "vein": "#dff2d3"},
    "dark": {"ink": "#f0f3f6", "muted": "#9aa5b1", "leaf": "#6cc04a", "vein": "#16300c"},
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"


def owner(pr):
    return pr["repository"]["nameWithOwner"].split("/")[0]


def name(pr):
    return NAMES.get(owner(pr), pr["repository"]["name"])


def plural(n, word):
    return f"{n} {word}" + ("" if n == 1 else "s")


def points(cx, cy, rx, ry, r, seed=0.0):
    """A ring at fraction r of the trunk's radius, a little uneven like real wood."""
    out = []
    for step in range(90):
        a = step * math.tau / 90
        wobble = 1 + 0.006 * math.sin(3 * a + 0.6) + 0.006 * math.sin(5 * a + 2) + 0.003 * math.sin(7 * a + seed)
        out.append((cx + rx * r * wobble * math.cos(a), cy + ry * r * wobble * math.sin(a)))
    return out


def path(corners):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in corners) + "Z"


def outline(*args):
    return path(points(*args))


def trunk(cx, cy, rx, ry, depth, merged, review, colours, theme):
    out = [f'<ellipse cx="{cx}" cy="{cy + depth + ry * 0.12:.0f}" rx="{rx * 1.03:.0f}" ry="{ry}" fill="url(#shade)"/>']

    for i in range(review):
        # Leaves fan out over the back of the trunk, so the front stays clear.
        a = math.radians(-90 + (i - (review - 1) / 2) * min(21, 170 / review))
        x, y = cx + rx * 0.99 * math.cos(a), cy + ry * 0.99 * math.sin(a)
        turn = math.degrees(math.atan2(ry * math.sin(a), rx * math.cos(a)))
        size = rx / 265 * (1.0 if i % 2 else 1.18)
        out.append(
            f'<g transform="translate({x:.1f} {y:.1f}) rotate({turn:.0f}) scale({size:.2f})">'
            f'<g class="leaf" style="animation-delay:{1.6 + i * 0.12:.2f}s,{-i * 0.7:.1f}s">'
            f'<path d="M-4 0H14C20-15 37-17 52 0C37 17 20 15 14 0Z" fill="{theme["leaf"]}" stroke="{theme["leaf"]}" stroke-width="3" stroke-linejoin="round"/>'
            f'<path d="M14 0H43" stroke="{theme["vein"]}" stroke-width="1.6" stroke-linecap="round"/></g></g>'
        )

    top = points(cx, cy, rx, ry, 1)
    right, left = top.index(max(top)), top.index(min(top))
    if right > left:  # the list starts at the right, so the widest point can be its last
        right = 0
    front = [(x, y + depth) for x, y in top[right:left + 1]]
    out.append(f'<path d="{path([top[right], *front, top[left]])}" fill="url(#bark)" stroke="url(#bark)" stroke-width="7" stroke-linejoin="round"/>')
    for step in range(1, 24):
        a = step * math.pi / 24 + 0.03 * math.sin(step * 5)
        x, y = cx + rx * math.cos(a), cy + ry * math.sin(a)
        out.append(f'<path d="M{x:.1f} {y + 6:.1f}v{depth * (0.62 + 0.3 * math.sin(step * 2.4)):.1f}" stroke="#2d1f17" stroke-opacity=".5" stroke-width="1.6" stroke-linecap="round"/>')
    out.append(f'<path d="{path(top)}" fill="url(#wood)" stroke="#6d4f3c" stroke-width="7"/>')

    n = len(merged)
    radius = lambda i: 0.1 + 0.83 * (i + 1) / n
    for i in range(n):
        for part in (0.35, 0.68):
            r = radius(i) - 0.83 / n * part
            out.append(f'<path d="{outline(cx, cy, rx, ry, r, i + part)}" fill="none" stroke="#b08a5e" stroke-opacity=".32"/>')
    width = min(4.2, rx * 0.83 / n * 0.27)
    for i, pr in enumerate(merged):
        out.append(
            f'<path class="ring" style="animation-delay:{i * 1.5 / n:.2f}s" d="{outline(cx, cy, rx, ry, radius(i), i)}" '
            f'fill="none" stroke="{colours[name(pr)]}" stroke-width="{width:.1f}" pathLength="1"/>'
        )
    out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx * 0.035:.1f}" ry="{ry * 0.035:.1f}" fill="#8a6543"/>')
    return "".join(out)


def draw(shape, theme_name, merged, review):
    theme = THEMES[theme_name]
    counts = Counter(name(pr) for pr in merged)
    projects = list(dict.fromkeys(name(pr) for pr in merged))
    colours = {p: RINGS[min(i, len(RINGS) - 1)] for i, p in enumerate(projects)}
    rows = [(p, counts[p], colours[p]) for p in projects[: len(RINGS) - 1]]
    rest = projects[len(RINGS) - 1:]
    if rest:
        rows.append((rest[0] if len(rest) == 1 else f"{len(rest)} more teams", sum(counts[p] for p in rest), RINGS[-1]))

    def text(x, y, size, body, fill="ink", weight=400, anchor="start"):
        return f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{weight}" fill="{theme[fill]}" text-anchor="{anchor}">{escape(body)}</text>'

    def row(x, y, right, size, label, count, colour):
        mark = f'<circle cx="{x + 7}" cy="{y - size * 0.34:.1f}" r="6.5" fill="{colour}" stroke="#f3e6cd" stroke-width="2"/>'
        return mark + text(x + 24, y, size, label) + text(right, y, size, str(count), "muted", anchor="end")

    if shape == "wide":
        w, h = 1000, 490
        body = trunk(690, 232, 262, 165, 72, merged, len(review), colours, theme)
        body += text(8, 92, 40, "Every merged pull", weight=700) + text(8, 138, 40, "request adds a ring.", weight=700)
        body += text(8, 180, 19, f"{plural(len(merged), 'ring')}, {plural(len(projects), 'team')}. Oldest at the centre.", "muted")
        for i, r in enumerate(rows):
            body += row(8, 232 + i * 32, 250, 19, *r)
        end = 232 + len(rows) * 32
        key = f'<path transform="translate(0 {end - 6}) scale(.42)" d="M14 0C20-15 37-17 52 0C37 17 20 15 14 0Z" fill="{theme["leaf"]}"/>'
        body += key + text(32, end, 19, "In review") + text(250, end, 19, str(len(review)), "muted", anchor="end")
    else:
        w, h = 400, 400 + 78 + (len(rows) + 1) * 29
        body = text(6, 34, 27, "Every merged pull", weight=700) + text(6, 66, 27, "request adds a ring.", weight=700)
        body += text(6, 96, 16, f"{plural(len(merged), 'ring')}, {plural(len(projects), 'team')}. Oldest at the centre.", "muted")
        body += trunk(200, 276, 165, 108, 46, merged, len(review), colours, theme)
        for i, r in enumerate(rows):
            body += row(6, 478 + i * 29, 394, 17, *r)
        end = 478 + len(rows) * 29
        key = f'<path transform="translate(-2 {end - 6}) scale(.42)" d="M14 0C20-15 37-17 52 0C37 17 20 15 14 0Z" fill="{theme["leaf"]}"/>'
        body += key + text(30, end, 17, "In review") + text(394, end, 17, str(len(review)), "muted", anchor="end")

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">
<style>
.ring{{animation:draw .9s ease-out backwards}}
.leaf{{animation:open .5s ease-out backwards,sway 5s ease-in-out infinite alternate}}
@keyframes draw{{from{{stroke-dasharray:0 1}}to{{stroke-dasharray:1 0}}}}
@keyframes open{{from{{scale:0}}}}
@keyframes sway{{from{{rotate:-5deg}}to{{rotate:5deg}}}}
@media (prefers-reduced-motion:reduce){{.ring,.leaf{{animation:none}}}}
</style>
<defs>
<radialGradient id="wood"><stop offset="0" stop-color="#e2c08e"/><stop offset=".55" stop-color="#f0d9b1"/><stop offset="1" stop-color="#fbf1dc"/></radialGradient>
<linearGradient id="bark"><stop offset="0" stop-color="#6b4d3b"/><stop offset=".45" stop-color="#553c2e"/><stop offset="1" stop-color="#38271e"/></linearGradient>
<radialGradient id="shade"><stop offset=".8" stop-opacity=".28"/><stop offset="1" stop-opacity="0"/></radialGradient>
</defs>
{body}
</svg>
"""


def item(pr):
    return f"- [{pr['title']}]({pr['url']}) in `{pr['repository']['nameWithOwner']}`"


def main():
    prs = json.load(open("prs.json", encoding="utf-8"))
    merged = sorted((pr for pr in prs if pr["state"] == "merged"), key=lambda pr: pr["closedAt"])
    review = sorted((pr for pr in prs if pr["state"] == "open"), key=lambda pr: pr["createdAt"], reverse=True)
    for shape in ("wide", "narrow"):
        for theme in THEMES:
            with open(f"rings/{shape}-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
                f.write(draw(shape, theme, merged, review))

    items = "\n".join(item(pr) for pr in merged[:-7:-1])
    if review:
        links = ", ".join(f"[{name(pr)} #{pr['number']}]({pr['url']})" for pr in review)
        items += f"\n\nIn review: {links}"
    readme = open("README.md", encoding="utf-8").read()
    readme = re.sub(r"(?<=<!-- oss starts -->\n).*?(?=<!-- oss ends -->)", lambda _: items + "\n", readme, flags=re.S)
    with open("README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)


main()
