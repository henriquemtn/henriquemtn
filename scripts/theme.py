"""Shared colors and SVG helpers for the profile cards."""
from html import escape
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Helvetica,Arial,sans-serif"
MONO = "ui-monospace,SFMono-Regular,'SF Mono',Menlo,Consolas,monospace"

# hue -> (accent, soft background, mid tone)
THEMES = {
    "light": {
        "text": "#1b2632", "muted": "#5b6672", "border": "#d5dae0", "track": "#e8ebef",
        "paper": "#ffffff", "ink": "#1b2632",
        "gold": ("#8a6a3f", "#f4ead9", "#d9bd90"), "blue": ("#2f6694", "#e1edf6", "#a5c6de"),
        "red": ("#b8433a", "#f9e5e1", "#e6a79f"), "green": ("#2f7560", "#e0f0ea", "#9fcdbc"),
        "violet": ("#6a55a3", "#ebe6f6", "#bdb0dd"),
        "heat": ["#e8ebef", "#c3d9e8", "#8db7d3", "#5089b3", "#2f6694"],
    },
    "dark": {
        "text": "#eceff2", "muted": "#9aa5b1", "border": "#2f3843", "track": "#1e262f",
        "paper": "#f3ede2", "ink": "#1b2632",
        "gold": ("#dcb67c", "#302718", "#6e5836"), "blue": ("#86b9dd", "#172836", "#3b607d"),
        "red": ("#ee8d82", "#371f1d", "#7d443e"), "green": ("#7cc4ab", "#162c26", "#376a5a"),
        "violet": ("#b3a2e6", "#262039", "#5b4d87"),
        "heat": ["#1e262f", "#24425a", "#356485", "#5790b6", "#86b9dd"],
    },
}


def text(x, y, s, size, fill, weight=400, anchor="start", font=SANS, extra=""):
    return (f'<text x="{x}" y="{y}" font-family="{font}" font-size="{size}" font-weight="{weight}" '
            f'fill="{fill}" text-anchor="{anchor}" {extra}>{escape(s)}</text>')


def motion(css):
    """CSS that only runs for people who have not asked for reduced motion."""
    rules, frames = css
    return f"<style>@media (prefers-reduced-motion: no-preference){{{rules}}}{frames}</style>"


def save(name, theme, w, h, title, body):
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}-{theme}.svg").write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">\n'
        f"<title>{escape(title)}</title>\n{body}\n</svg>\n", encoding="utf-8")


def frame(w, h, t):
    return f'<rect x=".5" y=".5" width="{w-1}" height="{h-1}" rx="10" fill="none" stroke="{t["border"]}"/>'
