"""Make a github-gravity CSS-engine SVG loop forever.

Each cycle: the original fall, a hold on the settled pile, then the blocks
fade out and the fall starts again.
"""
import re
import sys

HOLD_MS = 3000
FADE_MS = 500

DUR_RE = re.compile(r"--dur:(\d+(?:\.\d+)?)ms")
KEYFRAMES_RE = re.compile(r"@keyframes ([\w-]+)\{((?:[\d.]+%\{[^}]*\})+)\}")
STEP_RE = re.compile(r"([\d.]+)%\{([^}]*)\}")


def loop(svg: str) -> str:
    match = DUR_RE.search(svg)
    if not match:
        raise ValueError("no --dur found; was the SVG generated with css: true?")
    play = float(match.group(1))
    total = play + HOLD_MS
    ratio = play / total

    def rescale(block: re.Match) -> str:
        steps = STEP_RE.findall(block.group(2))
        body = "".join(f"{float(p) * ratio:.4g}%{{{decl}}}" for p, decl in steps)
        return f"@keyframes {block.group(1)}{{{body}100%{{{steps[-1][1]}}}}}"

    out, count = KEYFRAMES_RE.subn(rescale, svg)
    if count == 0:
        raise ValueError("no keyframes found")
    if "linear both" not in out:
        raise ValueError("unexpected animation declaration")

    fade_start = (total - FADE_MS) / total * 100
    fade = (
        f"#b{{animation:gravity-loop {total:.0f}ms linear infinite}}"
        f"@keyframes gravity-loop{{0%,{fade_start:.4g}%{{opacity:1}}100%{{opacity:0}}}}"
    )
    out = DUR_RE.sub(f"--dur:{total:.0f}ms", out, count=1)
    out = out.replace("linear both", "linear infinite")
    return out.replace("]]></style>", f"{fade}]]></style>", 1)


if __name__ == "__main__":
    for path in sys.argv[1:]:
        with open(path, encoding="utf-8") as f:
            svg = f.read()
        with open(path, "w", encoding="utf-8") as f:
            f.write(loop(svg))
        print(f"looped {path}")
