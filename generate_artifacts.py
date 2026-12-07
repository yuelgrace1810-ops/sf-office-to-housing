"""Generate the annual NOI sensitivity heatmap as a dependency-free SVG."""
from pathlib import Path
from model import combined_noi, load_inputs, pilot_summary

ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "annual_noi_break_even.svg"


def make_chart():
    inputs, _ = load_inputs()
    summary = pilot_summary(inputs)
    width, height = 1000, 700
    left, top, plot_w, plot_h = 110, 95, 790, 500
    occ_values = [i / 100 for i in range(101)]
    price_values = list(range(30, 101, 2))
    cell_w, cell_h = plot_w / len(occ_values), plot_h / len(price_values)
    min_noi, max_noi = -1_400_000, 1_800_000

    def color(value):
        ratio = max(0.0, min(1.0, (value - min_noi) / (max_noi - min_noi)))
        if value < 0:
            rgb = (int(255 - 45 * ratio), int(247 - 155 * ratio), int(245 - 135 * ratio))
        else:
            rgb = (int(236 - 190 * ratio), int(248 - 112 * ratio), int(246 - 72 * ratio))
        return "#" + "".join(f"{part:02x}" for part in rgb)

    elements = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
        '<rect width="100%" height="100%" fill="#ffffff"/>',
        '<style>text{font-family:Arial,Helvetica,sans-serif;fill:#243142}.title{font-size:25px;font-weight:700}.sub{font-size:14px;fill:#506070}.axis{font-size:14px}.tick{font-size:12px;fill:#536171}.note{font-size:13px;fill:#344454}</style>',
        f'<text class="title" x="{left}" y="38">100 homes + 132 pods: annual combined NOI</text>',
        f'<text class="sub" x="{left}" y="63">Green = NOI at least zero; red = operating deficit. Capex is excluded from NOI.</text>',
    ]
    for row_index, price in enumerate(price_values):
        y = top + plot_h - (row_index + 1) * cell_h
        for col_index, occupancy in enumerate(occ_values):
            x = left + col_index * cell_w
            noi = combined_noi(inputs, inputs.pilot_senior_units, inputs.pilot_pods, price, occupancy)
            elements.append(
                f'<rect x="{x:.2f}" y="{y:.2f}" width="{cell_w + 0.25:.2f}" height="{cell_h + 0.25:.2f}" fill="{color(noi)}"/>'
            )

    points = []
    for price in price_values:
        occupancy = summary["break_even_occupancy_at_paper_rate"] * inputs.hotel_price_per_night_usd / price
        if 0 <= occupancy <= 1:
            x = left + occupancy * plot_w
            y = top + plot_h - ((price - min(price_values)) / (max(price_values) - min(price_values))) * plot_h
            points.append((x, y))
    if points:
        points_string = " ".join(f"{x:.2f},{y:.2f}" for x, y in points)
        elements.append(f'<polyline points="{points_string}" fill="none" stroke="#111827" stroke-width="3"/>')

    base_x = left + inputs.hotel_occupancy * plot_w
    base_y = top + plot_h - (
        (inputs.hotel_price_per_night_usd - min(price_values))
        / (max(price_values) - min(price_values))
    ) * plot_h
    elements.extend([
        f'<circle cx="{base_x:.2f}" cy="{base_y:.2f}" r="7" fill="#ffffff" stroke="#111827" stroke-width="3"/>',
        f'<text class="note" x="{base_x + 12:.2f}" y="{base_y - 10:.2f}">Paper case: 77.5%, 62 USD</text>',
    ])
    elements.append(f'<rect x="{left}" y="{top}" width="{plot_w}" height="{plot_h}" fill="none" stroke="#52606d" stroke-width="1"/>')
    for pct in range(0, 101, 20):
        x = left + pct / 100 * plot_w
        elements.append(f'<line x1="{x:.2f}" y1="{top + plot_h}" x2="{x:.2f}" y2="{top + plot_h + 5}" stroke="#52606d"/>')
        elements.append(f'<text class="tick" x="{x:.2f}" y="{top + plot_h + 23}" text-anchor="middle">{pct}%</text>')
    for price in (30, 40, 50, 60, 70, 80, 90, 100):
        y = top + plot_h - ((price - min(price_values)) / (max(price_values) - min(price_values))) * plot_h
        elements.append(f'<line x1="{left - 5}" y1="{y:.2f}" x2="{left}" y2="{y:.2f}" stroke="#52606d"/>')
        elements.append(f'<text class="tick" x="{left - 12}" y="{y + 4:.2f}" text-anchor="end">{price} USD</text>')
    elements.extend([
        f'<text class="axis" x="{left + plot_w / 2}" y="{top + plot_h + 53}" text-anchor="middle">Average occupancy</text>',
        f'<text class="axis" transform="translate(30 {top + plot_h / 2}) rotate(-90)" text-anchor="middle">Nightly price per occupied pod</text>',
        f'<text class="note" x="{left}" y="{height - 37}">Base case combined NOI: {summary["combined_noi_usd"] / 1_000_000:.2f}M USD; break-even at 62 USD: {summary["break_even_occupancy_at_paper_rate"]:.1%}.</text>',
        f'<text class="sub" x="{left}" y="{height - 15}">Uses paper OPEX assumptions. Does not establish building-area feasibility or capital recovery.</text>',
        '</svg>',
    ])
    OUTPUT.write_text("\n".join(elements), encoding="utf-8")
    return OUTPUT


if __name__ == "__main__":
    print(make_chart())
