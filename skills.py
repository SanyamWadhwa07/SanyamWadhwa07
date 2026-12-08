"""Draw the README's skill icons from skills/logos. Run it after changing the list."""
import base64
import re

LOGOS = [
    "claudecode", "openai", "mcp", "gemini", "huggingface", "langgraph", "ollama", "pytorch", "python",
    "typescript", "cpp", "react", "node", "fastapi", "postgres", "docker", "aws", "github",
]
THEMES = {
    "light": {"tile": "#f6f8fa", "line": "#d8dee4", "ink": "#0b0f14"},
    "dark": {"tile": "#151b23", "line": "#2f3843", "ink": "#f0f3f6"},
}


def logo(name, ink):
    svg = open(f"skills/logos/{name}.svg", encoding="utf-8").read().replace("currentColor", ink)
    svg = re.sub(r'\s(?:width|height)="1em"', "", svg)
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode()).decode()


for shape, columns in (("wide", 9), ("narrow", 6)):
    for theme, t in THEMES.items():
        tiles = []
        for i, name in enumerate(LOGOS):
            x, y = i % columns * 112 + 2, i // columns * 112 + 2
            tiles.append(
                f'<rect x="{x}" y="{y}" width="96" height="96" rx="22" fill="{t["tile"]}" stroke="{t["line"]}" stroke-width="2"/>'
                f'<image x="{x + 22}" y="{y + 22}" width="52" height="52" href="{logo(name, t["ink"])}"/>'
            )
        w, h = columns * 112 - 12, len(LOGOS) // columns * 112 - 12
        with open(f"skills/{shape}-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
            f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">{"".join(tiles)}</svg>\n')
