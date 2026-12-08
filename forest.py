"""Draw the README's forest from prs.json and calendar.json.

One lap around the stump is a year, January at the back, clockwise. Every day with a contribution is a tree.
Every merged pull request is a ring in the stump, oldest at the centre. Every one in review is a leaf on it.
"""
import json
import math
import random
from datetime import date

# One colour per team, in order of first merge. Later teams share the last one.
RINGS = ["#1d6fd6", "#b4237a", "#0d7f74", "#6b3fc9", "#dd5a1c", "#111820", "#68727e"]
SEASONS = ["winter", "winter", "spring", "spring", "spring", "summer", "summer", "summer", "autumn", "autumn", "autumn", "winter"]
THEMES = {
    "light": {
        "ink": "#0b0f14", "muted": "#4b5563", "grass": ("#b9dd8c", "#8fc267"), "tuft": "#78ab50", "soil": ("#a87850", "#6f4a31"),
        "trunk": "#7a563d", "leaf": "#3d8b1f", "shadow": "#3c6b22", "snow": "#ffffff",
        "winter": ["#4f9187", "#3f7f78"], "spring": ["#f3a3bf", "#ec86aa"], "summer": ["#4c9a35", "#36812a"], "autumn": ["#ee8a2b", "#d95f20", "#e9b13a"],
    },
    "dark": {
        "ink": "#f0f3f6", "muted": "#9aa5b1", "grass": ("#2f5a3c", "#1d3f2f"), "tuft": "#477a50", "soil": ("#5d4332", "#33241b"),
        "trunk": "#5b4030", "leaf": "#6cc04a", "shadow": "#0a1a12", "snow": "#dfeaf5",
        "winter": ["#3d7c7c", "#2f6a6d"], "spring": ["#cf7c9f", "#b9668b"], "summer": ["#3f8a3c", "#2f7433"], "autumn": ["#d9772a", "#bd5122", "#cf9a35"],
    },
}
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
CX, CY, TILT = 500, 352, 0.53


def blob(cx, cy, rx, ry, r=1.0, seed=0.0):
    """Points of an ellipse at fraction r, a little uneven like real wood."""
    out = []
    for step in range(72):
        a = step * math.tau / 72
        wobble = r * (1 + 0.006 * math.sin(3 * a + 0.6) + 0.006 * math.sin(5 * a + 2) + 0.003 * math.sin(7 * a + seed))
        out.append((cx + rx * wobble * math.cos(a), cy + ry * wobble * math.sin(a)))
    return out


def path(points):
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points) + "Z"


def side(top, depth):
    """The visible side of a thick disc whose upper face is top."""
    left = min(range(len(top)), key=lambda i: top[i][0])
    return path([top[0], *((x, y + depth) for x, y in top[: left + 1]), top[left]])


def symbols(t):
    """Trees stand on 0,0 and are about 40 tall."""
    out = []
    for i, colour in enumerate(t["winter"]):
        out.append(
            f'<g id="winter{i}"><path d="M-2 0h4v-8h-4z" fill="{t["trunk"]}"/><path d="M0-42 10-25H5L13-14H7L15-5H-15L-7-14H-13L-5-25H-10Z" fill="{colour}"/>'
            f'<path d="M0-42 6-32 2-34-1-31-4-34-6-32Z" fill="{t["snow"]}"/><path d="M-9-19-4-25 0-22 4-25 9-19 5-20 1-17-4-20Z" fill="{t["snow"]}" fill-opacity=".85"/></g>'
        )
    for season in ("spring", "summer", "autumn"):
        for i, colour in enumerate(t[season]):
            out.append(
                f'<g id="{season}{i}"><path d="M-2.2 0h4.4l-.8-18h-2.8z" fill="{t["trunk"]}"/>'
                f'<path d="M0-41c8-1 12 5 11 10 5 3 4 11-2 13-4 4-14 4-18 0-6-2-7-10-2-13-1-5 3-11 11-10Z" fill="{colour}"/>'
                f'<path d="M-3-37c-5 1-7 5-6 9" fill="none" stroke="#fff" stroke-opacity=".35" stroke-width="2.4" stroke-linecap="round"/></g>'
            )
    out.append(f'<path id="tuft" d="M-3 0-4-4M0 0V-5M3 0 4-4" fill="none" stroke="{t["tuft"]}" stroke-width="1.3" stroke-linecap="round"/>')
    out.append(f'<g id="sprout"><path d="M-4 0H12C17-13 32-15 46 0C32 15 17 13 12 0Z" fill="{t["leaf"]}"/><path d="M12 0H37" stroke="#fff" stroke-opacity=".5" stroke-width="1.5" stroke-linecap="round"/></g>')
    return "".join(out)


def spot(day, spread=0.0):
    """Where a day stands: the date sets the angle, the weekday the distance from the stump."""
    turn = (day.timetuple().tm_yday - 1) / 366
    r = 272 + (day.weekday() + 1) % 7 * 28 + spread
    a = turn * math.tau - math.pi / 2
    return CX + r * math.cos(a), CY + r * TILT * math.sin(a), turn


def forest(days, t):
    """(y, svg) for everything that grows, so it can be painted from back to front."""
    out = []
    for day, count in days:
        rng = random.Random(day.toordinal())
        x, y, turn = spot(day, rng.uniform(-7, 7))
        if not count:
            out.append((y, f'<use href="#tuft" x="{x:.1f}" y="{y:.1f}"/>'))
            continue
        season = SEASONS[day.month - 1]
        size = 0.68 + 0.165 * math.log2(1 + count)
        kind = f"{season}{rng.randrange(len(t[season]))}"
        out.append((y, (
            f'<g transform="translate({x:.1f} {y:.1f}) scale({size:.2f})"><ellipse cx="3" rx="11" ry="4" fill="{t["shadow"]}" fill-opacity=".35"/>'
            f'<use href="#{kind}" class="tree" style="animation-delay:{turn * 2.6:.2f}s"/></g>'
        )))
    return out


def stump(merged, review):
    rx, ry, depth = 192, 192 * TILT, 62
    cy = CY - depth
    out = [f'<ellipse cx="{CX + 6}" cy="{CY + 6}" rx="{rx * 1.06:.0f}" ry="{ry * 1.07:.0f}" fill="#000" fill-opacity=".16"/>']
    for i in range(review):
        a = math.radians(-90 + (i - (review - 1) / 2) * min(21, 170 / review))
        turn = math.degrees(math.atan2(ry * math.sin(a), rx * math.cos(a)))
        out.append(
            f'<g transform="translate({CX + rx * math.cos(a):.1f} {cy + ry * math.sin(a):.1f}) rotate({turn:.0f}) scale({0.72 if i % 2 else 0.86})">'
            f'<use href="#sprout" class="leaf" style="animation-delay:{2 + i * 0.1:.1f}s,{-i * 0.7:.1f}s"/></g>'
        )
    top = blob(CX, cy, rx, ry)
    out.append(f'<path d="{side(top, depth)}" fill="url(#bark)" stroke="url(#bark)" stroke-width="6" stroke-linejoin="round"/>')
    for step in range(1, 20):
        a = step * math.pi / 20
        out.append(f'<path d="M{CX + rx * math.cos(a):.1f} {cy + ry * math.sin(a) + 6:.1f}v{depth * (0.55 + 0.3 * math.sin(step * 2.4)):.1f}" stroke="#2d1f17" stroke-opacity=".5" stroke-width="1.5" stroke-linecap="round"/>')
    out.append(f'<path d="{path(top)}" fill="url(#wood)" stroke="#6d4f3c" stroke-width="6"/>')

    teams = list(dict.fromkeys(pr["repository"]["nameWithOwner"].split("/")[0] for pr in merged))
    gap = 0.83 / len(merged)
    for i, pr in enumerate(merged):
        r = 0.1 + gap * (i + 1)
        colour = RINGS[min(teams.index(pr["repository"]["nameWithOwner"].split("/")[0]), len(RINGS) - 1)]
        out.append(f'<path d="{path(blob(CX, cy, rx, ry, r - gap / 2, i))}" fill="none" stroke="#b08a5e" stroke-opacity=".35"/>')
        out.append(
            f'<path class="ring" style="animation-delay:{i * 2 / len(merged):.2f}s" d="{path(blob(CX, cy, rx, ry, r, i))}" fill="none" '
            f'stroke="{colour}" stroke-width="{min(4, rx * gap * 0.28):.1f}" pathLength="1"/>'
        )
    out.append(f'<ellipse cx="{CX}" cy="{cy}" rx="6" ry="3.4" fill="#8a6543"/>')
    return "".join(out)


def campfire(today):
    """Burns where today is."""
    a = spot(today)[2] * math.tau - math.pi / 2
    x, y = CX + 462 * math.cos(a), CY + 462 * TILT * math.sin(a)
    return y, (
        f'<g transform="translate({x:.1f} {y:.1f}) scale(1.35)"><circle class="glow" cy="-6" r="30" fill="url(#fire)"/>'
        '<path d="M-9 0 9-4M9 0-9-4" stroke="#5b3b26" stroke-width="3.4" stroke-linecap="round"/>'
        '<g class="flame"><path d="M0-25C8-16 9-10 7-5 5-1-5-1-7-5-9-10-4-13 0-25Z" fill="#ff8a1f"/><path d="M0-15C4-10 5-7 3-4 2-2-2-2-3-4-5-7-2-9 0-15Z" fill="#ffd95a"/></g></g>'
    )


def sky(theme):
    """What goes behind the island and what goes in front of it."""
    if theme == "light":
        cloud = "M0 0c-11 0-13-14-2-16 1-12 19-14 23-4 10-5 20 4 16 12 6 1 5 8-1 8Z"
        return (
            '<circle cx="842" cy="78" r="30" fill="#ffc93c"/><circle class="glow" cx="842" cy="78" r="58" fill="url(#fire)"/>'
            f'<path class="cloud" transform="translate(250 66) scale(1.5)" d="{cloud}" fill="#dfe9f2"/><path class="cloud" transform="translate(872 120) scale(1.3)" d="{cloud}" fill="#dfe9f2"/>'
        ), ""
    rng = random.Random(4)
    stars = "".join(
        f'<circle class="star" style="animation-delay:{-rng.uniform(0, 4):.1f}s" cx="{rng.uniform(20, 980):.0f}" cy="{rng.uniform(8, 120):.0f}" r="{rng.uniform(0.8, 2):.1f}" fill="#dce8f5"/>' for _ in range(46)
    )
    flies = "".join(
        f'<circle class="fly" style="animation-delay:{-rng.uniform(0, 6):.1f}s" cx="{CX + 400 * math.cos(a):.0f}" cy="{CY - 24 + 400 * TILT * math.sin(a):.0f}" r="2.6" fill="#ffe98a"/>' for a in [i * 0.57 + 0.2 for i in range(11)]
    )
    return stars + '<path d="M856 44a34 34 0 1 0 24 58 28 28 0 0 1-24-58Z" fill="#f3ecd2"/>', flies


def draw(shape, theme, merged, review, days):
    t = THEMES[theme]
    best, most = max(days, key=lambda d: d[1])
    stats = [
        (f"{sum(n for _, n in days):,}", "contributions in a year"),
        (f"{len(merged)}", "merged pull requests"),
        (f"{sum(n > 0 for _, n in days)}", "days of code"),
        (f"{most}", f"on {best.day} {best:%b}, the best day"),
    ]

    def stat(x, y, size, number, label, anchor):
        return (
            f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="700" fill="{t["ink"]}">{number}</text>'
            f'<text x="{x}" y="{y + size * 0.52:.0f}" text-anchor="{anchor}" font-size="{size * 0.4:.0f}" fill="{t["muted"]}">{label}</text>'
        )

    back, front = sky(theme)
    ground = blob(CX, CY, 490, 490 * TILT)
    grown = sorted([*forest(days, t), campfire(days[-1][0])], key=lambda item: item[0])
    scene = (
        back + f'<path d="{side(ground, 34)}" fill="url(#soil)"/><path d="{path(ground)}" fill="url(#grass)"/>'
        + "".join(svg for y, svg in grown if y < CY) + stump(merged, review) + "".join(svg for y, svg in grown if y >= CY) + front
    )
    if shape == "wide":
        w, h = 1000, 730
        text = "".join(stat(x, 694, 44, *s, "middle") for x, s in zip((125, 375, 625, 875), stats))
    else:
        w, h = 1000, 1060
        text = "".join(stat(250 + i % 2 * 500, 745 + i // 2 * 170, 96, *s, "middle") for i, s in enumerate(stats))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{FONT}">
<style>
.tree{{animation:grow .7s cubic-bezier(.3,1.5,.6,1) backwards}}
.ring{{animation:ring .9s ease-out backwards}}
.leaf{{animation:grow .5s ease-out backwards,sway 5s ease-in-out infinite alternate}}
.flame{{animation:flame .5s ease-in-out infinite alternate}}
.glow{{animation:dim 1.8s ease-in-out infinite alternate}}
.star,.fly{{animation:dim 2.4s ease-in-out infinite alternate}}
.cloud{{animation:drift 14s ease-in-out infinite alternate}}
@keyframes grow{{from{{scale:0}}}}
@keyframes ring{{from{{stroke-dasharray:0 1}}to{{stroke-dasharray:1 0}}}}
@keyframes sway{{from{{rotate:-5deg}}to{{rotate:5deg}}}}
@keyframes flame{{to{{scale:.88 1.14}}}}
@keyframes dim{{to{{opacity:.35}}}}
@keyframes drift{{to{{translate:26px 0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
<defs>
<linearGradient id="grass" x2="0" y2="1"><stop stop-color="{t['grass'][0]}"/><stop offset="1" stop-color="{t['grass'][1]}"/></linearGradient>
<linearGradient id="soil"><stop stop-color="{t['soil'][0]}"/><stop offset="1" stop-color="{t['soil'][1]}"/></linearGradient>
<linearGradient id="bark"><stop stop-color="#6b4d3b"/><stop offset="1" stop-color="#38271e"/></linearGradient>
<radialGradient id="wood"><stop stop-color="#e2c08e"/><stop offset=".55" stop-color="#f0d9b1"/><stop offset="1" stop-color="#fbf1dc"/></radialGradient>
<radialGradient id="fire"><stop stop-color="#ffb13d" stop-opacity=".6"/><stop offset="1" stop-color="#ffb13d" stop-opacity="0"/></radialGradient>
{symbols(t)}
</defs>
{scene}
{text}
</svg>
"""


prs = json.load(open("prs.json", encoding="utf-8"))
merged = sorted((pr for pr in prs if pr["state"] == "merged"), key=lambda pr: pr["closedAt"])
review = sum(pr["state"] == "open" for pr in prs)
weeks = json.load(open("calendar.json", encoding="utf-8"))
days = [(date.fromisoformat(d["date"]), d["contributionCount"]) for week in weeks for d in week["contributionDays"]]
for shape in ("wide", "narrow"):
    for theme in THEMES:
        with open(f"forest/{shape}-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(draw(shape, theme, merged, review, days))
