"""Draw today's bug for the README: real code, shortened, from a pull request that got merged.

Each puzzle: hint, code as a diff, why, name, repository, pull request. Keep code under 45 characters a line.
"""
import re
from datetime import date
from html import escape

PUZZLES = [
    ("Runs perfectly. For exactly one hour.", """\
 @cached_property
 def client(self):
     keys = sts.assume_role(
         RoleArn=self.assumed_role,
     )["Credentials"]
-    return bedrock_client(**keys)
+    return bedrock_client(
+        renew_with=assume_role)""",
     "The keys expire after an hour. The client is cached forever.", "LanceDB", "lancedb/lancedb", 5490),
    ("Same text in, different vector out.", """\
 def embed_batch(batch):
     result = client.contextualized_embed(
-        inputs=[batch],
+        inputs=[[text] for text in batch],
         model="voyage-context-3",
     )
-    return result.results[0].embeddings
+    return [r.embeddings[0]
+            for r in result.results]""",
     "One list means one document, so unrelated rows got mixed.", "LanceDB", "lancedb/lancedb", 5487),
    ("Works in every demo. Dies on real documents.", """\
 const tokens = await tokenizer(texts, {
   padding: true,
+  truncation: true,
   ...options,
 });
 const { last_hidden_state } =
   await model(tokens);""",
     "The model reads 512 tokens. Nothing cut longer texts down.", "LanceDB", "lancedb/lancedb", 5473),
    ("The AI judge answered. The metric refused to listen.", """\
 # judge replies: {"verdict": "Faithful"}
 
 class Verdict(BaseModel):
     verdict: Literal[
         "faithful", "unfaithful"
     ]
+    @field_validator(
+        "verdict", mode="before")
+    def lower(cls, v): return v.lower()""",
     "Judges love a capital F. The check only took lowercase.", "DeepEval", "confident-ai/deepeval", 3778),
    ("The file looks perfect. The parser finds nothing.", """\
 // SKILL.md, saved on Windows:
 // ---
 // name: deploy
 // ---
 
-const START = /^---\\r?\\n/;
+const START = /^\\uFEFF?---\\r?\\n/;""",
     "Windows put an invisible character before the first dash.", "Atlan", "atlanai/ai-registry", 275),
    ("Marked as delivered. Nobody ever got it.", """\
 async steer(message) {
-  this.handled.add(message.id);
-  return this.session.push(message);
+  await this.session.push(message);
+  this.handled.add(message.id);
 }
 
 // later: handled? then mark it delivered""",
     "It was ticked off before the push, even when the push failed.", "Concord", "Get-Concord-AI/concord-mcp", 427),
    ("Passes on Mac. Passes on Linux. Guess the third.", """\
 def read_jsonl(path):
-    with path.open() as f:
+    with path.open(encoding="utf-8") as f:
         lines = f.readlines()
     return [
         json.loads(line) for line in lines
     ]""",
     "Without an encoding, Windows does not read UTF-8.", "Atlan", "atlanai/decision-bench", 79),
]
THEMES = {
    "light": {"ink": "#0b0f14", "muted": "#4b5563", "card": "#f6f8fa", "line": "#d3d9e0", "dim": "#8b949e", "red": "#d92d20", "redbg": "#ffe3e0", "green": "#1a7f37", "greenbg": "#d9f5de",
              "word": "#8250df", "text": "#0a3069", "note": "#6e7781"},
    "dark": {"ink": "#f0f3f6", "muted": "#9aa5b1", "card": "#151b23", "line": "#2f3843", "dim": "#59636e", "red": "#ff6b61", "redbg": "#43191a", "green": "#56d364", "greenbg": "#12351f",
             "word": "#d2a8ff", "text": "#a5d6ff", "note": "#8b949e"},
}
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,Consolas,'Liberation Mono',Menlo,monospace"
TOKEN = re.compile(r"(?P<note>(?:#|//) .*)|(?P<text>\"[^\"]*\"|/\^.*/)|(?P<word>\b(?:def|return|with|as|for|in|class|const|await|async|true|self|this)\b|@\w+)")


def paint(line, t):
    out, at = [], 0
    for m in TOKEN.finditer(line):
        out += [escape(line[at:m.start()]), f'<tspan fill="{t[m.lastgroup]}">{escape(m[0])}</tspan>']
        at = m.end()
    return "".join(out) + escape(line[at:])


def bug(x, y, size, legs_colour):
    """A ladybug that walks to the right."""
    legs = "".join(f'<path class="leg" style="animation-delay:{-i * 0.07:.2f}s" d="M{lx} 0V-15M{lx} 0V15"/>' for i, lx in enumerate((-9, 0, 9)))
    return (
        f'<g transform="translate({x} {y}) scale({size})"><g stroke="{legs_colour}" stroke-width="2.6" stroke-linecap="round" fill="none">{legs}<path d="M17-3 25-9M17 3 25 9"/></g>'
        '<circle cx="14" r="7.5" fill="#1b1f24"/><ellipse rx="16" ry="12.5" fill="#e5352b"/><path d="M-16 0H15" stroke="#1b1f24" stroke-width="2"/>'
        '<g fill="#1b1f24"><circle cx="-7" cy="-6" r="2.7"/><circle cx="-7" cy="6" r="2.7"/><circle cx="4" cy="-7" r="2.7"/><circle cx="4" cy="7" r="2.7"/></g><circle cx="17" cy="-3" r="1.5" fill="#fff"/><circle cx="17" cy="3" r="1.5" fill="#fff"/></g>'
    )


def draw(kind, shape, theme, puzzle):
    hint, code, why, _, repo, number = puzzle
    t = THEMES[theme]
    w, font, title, small, step = (1000, 27, 46, 25, 42) if shape == "wide" else (640, 23, 40, 23, 37)
    lines = [(line[1:], {"-": "wrong", "+": "fixed"}.get(line[0], "")) for line in code.split("\n")]
    if kind == "answer":
        head, below = 14, small * 3.4
    else:
        head, below = title * 2.35, 14
        lines = [(line, "") for line, mark in lines if mark != "fixed"]
    height = len(lines) * step + 44
    out = []
    if kind == "question":
        out.append(f'<text x="4" y="{title}" font-size="{title}" font-weight="700" fill="{t["ink"]}">Can you spot the bug?</text>')
        out.append(f'<text x="4" y="{title + small * 1.6:.0f}" font-size="{small}" fill="{t["muted"]}">{escape(hint)}</text>')
    out.append(f'<rect x="2" y="{head:.0f}" width="{w - 4}" height="{height}" rx="14" fill="{t["card"]}" stroke="{t["line"]}" stroke-width="2"/>')
    number_at, text_at = (58, 84) if shape == "wide" else (38, 54)
    for i, (line, mark) in enumerate(lines):
        y = head + 22 + i * step
        group = f'class="{mark}"' if mark else ""
        if mark:
            out.append(f'<rect {group} x="3" y="{y:.0f}" width="{w - 6}" height="{step}" fill="{t["redbg" if mark == "wrong" else "greenbg"]}"/>')
        base = y + step * 0.69
        sign = {"wrong": "−", "fixed": "+"}.get(mark, str(i + 1) if kind == "question" else "")
        out.append(f'<g {group} font-family="{MONO}" font-size="{font}"><text x="{number_at}" y="{base:.0f}" text-anchor="end" fill="{t["red"] if mark == "wrong" else t["green"] if mark else t["dim"]}">{sign}</text>'
                   f'<text x="{text_at}" y="{base:.0f}" xml:space="preserve" fill="{t["ink"]}">{paint(line, t)}</text></g>')
    if kind == "question":
        # It wanders over every line, so it gives nothing away.
        a, b = head + 22 + step * 0.5, head + 22 + step * (len(lines) - 0.5)
        right = w - 50
        walk = f"M0 0H{-w * 0.28:.0f}C{-w * 0.4:.0f} 0 {-w * 0.4:.0f} {(b - a) * 0.5:.0f} {-w * 0.25:.0f} {(b - a) * 0.5:.0f}S{-w * 0.42:.0f} {b - a:.0f} {-w * 0.2:.0f} {b - a:.0f}H-20C30 {b - a:.0f} 30 0 0 0Z"
        out.append(f'<g transform="translate({right} {a:.0f})"><g class="walk" style="offset-path:path(\'{walk}\')">{bug(0, 0, 1.15 if shape == "wide" else 1, t["muted"])}</g></g>')
    else:
        at = next(i for i, (_, mark) in enumerate(lines) if mark)
        out.append(f'<g class="caught" transform="translate({w - 40} {head + 22 + (at + 0.5) * step:.0f}) rotate(180)">{bug(0, 0, 0.95, t["muted"])}</g>')
        y = head + height + small * 1.5
        out.append(f'<text x="4" y="{y:.0f}" font-size="{small}" font-weight="600" fill="{t["ink"]}">{escape(why)}</text>')
        out.append(f'<text x="4" y="{y + small * 1.45:.0f}" font-size="{small}" fill="{t["muted"]}">My fix, merged into {repo} #{number}</text>')
    h = round(head + height + below)
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" font-family="{SANS}">
<style>
.walk{{animation:walk 22s linear infinite}}
.leg{{animation:leg .16s linear infinite alternate}}
.fixed{{animation:show .5s ease-out .5s backwards}}
@keyframes walk{{from{{offset-distance:0%}}to{{offset-distance:100%}}}}
@keyframes leg{{from{{translate:-2px 0}}to{{translate:2px 0}}}}
@keyframes show{{from{{opacity:0}}}}
.caught .leg{{animation:none}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}
</style>
{"".join(out)}
</svg>
"""


def picture(kind, alt):
    return f"""<picture>
    <source media="(min-width: 601px) and (prefers-color-scheme: dark)" srcset="puzzle/{kind}-wide-dark.svg">
    <source media="(prefers-color-scheme: dark)" srcset="puzzle/{kind}-narrow-dark.svg">
    <source media="(max-width: 600px)" srcset="puzzle/{kind}-narrow-light.svg">
    <img src="puzzle/{kind}-wide-light.svg" width="100%" alt="{escape(alt)}">
  </picture>"""


def main(puzzle):
    hint, code, why, name, repo, number = puzzle
    for kind in ("question", "answer"):
        for shape in ("wide", "narrow"):
            for theme in THEMES:
                with open(f"puzzle/{kind}-{shape}-{theme}.svg", "w", encoding="utf-8", newline="\n") as f:
                    f.write(draw(kind, shape, theme, puzzle))
    block = f"""{picture("question", f"Can you spot the bug? {hint}")}

<sub>A real bug from {name}, code shortened. New one every day.</sub>

<details>
<summary><b>Show me the bug</b></summary>
<br>
<a href="https://github.com/{repo}/pull/{number}">
  {picture("answer", f"{why} My fix, merged into {repo} #{number}.")}
</a>
</details>
"""
    readme = open("README.md", encoding="utf-8").read()
    readme = re.sub(r"(?<=<!-- puzzle starts -->\n).*?(?=<!-- puzzle ends -->)", lambda _: block, readme, flags=re.S)
    with open("README.md", "w", encoding="utf-8", newline="\n") as f:
        f.write(readme)


if __name__ == "__main__":
    main(PUZZLES[date.today().toordinal() % len(PUZZLES)])
