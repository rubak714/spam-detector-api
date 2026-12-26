"""Two small charts as SVG, without a drawing library."""

from pathlib import Path

DIAGRAMS = Path(__file__).resolve().parent.parent / "docs/diagrams"
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, SOFT, GRID = "#191919", "#666666", "#e5e5e5"
WIDTH = 760


def text(x: float, y: float, content: str, *, size=13, color=INK, anchor="start", bold=False):
    weight = ' font-weight="700"' if bold else ""
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{color}" '
        f'text-anchor="{anchor}"{weight}>{content}</text>'
    )


def save(name: str, title: str, height: int, parts: list[str]) -> None:
    DIAGRAMS.mkdir(parents=True, exist_ok=True)
    svg = (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" role="img" '
        f'aria-label="{title}" font-family="Segoe UI, Helvetica, Arial, sans-serif">'
        f'<rect width="{WIDTH}" height="{height}" rx="12" fill="#ffffff" stroke="{GRID}"/>'
        + text(24, 34, title, size=17, bold=True)
        + "".join(parts)
        + "</svg>\n"
    )
    (DIAGRAMS / name).write_text(svg, encoding="utf-8", newline="\n")


def bars(name: str, title: str, rows: list[tuple[str, float, str]], color=BLUE) -> None:
    """Horizontal bars. Each row is a label, a share from 0 to 1 and the text at the end."""
    left, full, parts = 290, 380, []
    for i, (label, share, value) in enumerate(rows):
        y = 62 + i * 34
        width = max(share * full, 5)
        parts.append(text(left - 12, y + 14, label, anchor="end"))
        # Square at the start, round at the end.
        parts.append(f'<path d="M{left} {y}h{width - 4:.1f}a4 4 0 0 1 4 4v12a4 4 0 0 1 -4 4')
        parts.append(f'H{left}z" fill="{color}"/>')
        parts.append(text(left + width + 8, y + 14, value, bold=True))
    save(name, title, 62 + len(rows) * 34 + 14, parts)


def lines(
    name: str,
    title: str,
    x_labels: list[str],
    series: list[tuple[str, str, list[float]]],
    x_title: str,
    low: float = 0.0,
) -> None:
    """Lines over evenly spaced steps. Each series is a name, a color and shares up to 1."""
    left, right, top, bottom, parts = 64, 580, 64, 300, []

    def y_of(share: float) -> float:
        return bottom - (share - low) / (1 - low) * (bottom - top)

    def x_of(i: int) -> float:
        return left + 20 + i * (right - left - 40) / (len(x_labels) - 1)

    for step in range(5):
        share = low + step * (1 - low) / 4
        y = y_of(share)
        parts.append(f'<path d="M{left} {y:.1f}H{right}" stroke="{GRID}"/>')
        parts.append(text(left - 8, y + 4, f"{share:.0%}", size=12, color=SOFT, anchor="end"))
    for i, label in enumerate(x_labels):
        parts.append(text(x_of(i), bottom + 20, label, size=12, color=SOFT, anchor="middle"))
    parts.append(text((left + right) / 2, bottom + 42, x_title, color=SOFT, anchor="middle"))
    for _, color, shares in series:
        points = [(x_of(i), y_of(s)) for i, s in enumerate(shares)]
        path = "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in points)
        parts.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="2"/>')
        for x, y in points:
            parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.5" fill="{color}" ')
            parts.append('stroke="#ffffff" stroke-width="2"/>')
    # Names at the ends of the lines, moved apart when the lines end close together.
    previous = 0.0
    for label, color, shares in sorted(series, key=lambda s: -s[2][-1]):
        y = max(y_of(shares[-1]), previous + 20)
        previous = y
        parts.append(f'<circle cx="{right + 6}" cy="{y:.1f}" r="4.5" fill="{color}"/>')
        parts.append(text(right + 16, y + 4, f"{shares[-1]:.0%} {label}"))
    save(name, title, bottom + 60, parts)
