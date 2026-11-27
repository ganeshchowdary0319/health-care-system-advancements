import csv
from datetime import datetime
from pathlib import Path


def measurement_time(row):
    return datetime.fromisoformat(row["effective_datetime"])


def build_chart(rows):
    dates = [measurement_time(row) for row in rows]
    systolic = [float(row["systolic_mm_hg"]) for row in rows]
    diastolic = [float(row["diastolic_mm_hg"]) for row in rows]
    start, end = dates[0], dates[-1]
    span = (end - start).total_seconds() or 1
    low = int(min(systolic + diastolic) // 10) * 10
    high = (int(max(systolic + diastolic) // 10) + 1) * 10

    def x_at(date):
        return 85 + 770 * (date - start).total_seconds() / span

    def y_at(value):
        return 350 - 250 * (value - low) / (high - low)

    parts = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="920" height="460" '
        'viewBox="0 0 920 460" role="img" aria-labelledby="title description">',
        '<title id="title">Blood pressure over time</title>',
        f'<desc id="description">{len(rows)} paired systolic and diastolic readings.</desc>',
        '<rect width="920" height="460" fill="white"/>',
        '<g font-family="system-ui, sans-serif" fill="#17243b" font-size="13">',
        '<text x="85" y="36" font-size="25" font-weight="bold">Blood pressure over time</text>',
        '<text x="85" y="65">Blood pressure (mmHg)</text>',
        '<text x="565" y="65" fill="#174d99">● Systolic</text>',
        '<text x="685" y="65" fill="#964000">● Diastolic</text>',
    ]
    for value in range(low, high + 1, 10):
        y = y_at(value)
        parts.append(f'<path d="M85 {y:g} H855" stroke="#d6dce6"/>')
        parts.append(f'<text x="72" y="{y + 5:g}" text-anchor="end">{value}</text>')

    for index in range(6):
        date = start + (end - start) * index / 5
        x = x_at(date)
        parts.append(f'<path d="M{x:g} 350 v6" stroke="#526179"/>')
        parts.append(f'<text x="{x:g}" y="378" text-anchor="middle">{date:%Y-%m-%d}</text>')
    parts.append('<text x="470" y="417" text-anchor="middle">Measurement date</text>')

    for values, name, color, dash in (
        (systolic, "Systolic", "#174d99", ""),
        (diastolic, "Diastolic", "#964000", ' stroke-dasharray="7 4"'),
    ):
        points = [(x_at(date), y_at(value)) for date, value in zip(dates, values)]
        coordinates = " ".join(f"{x:g},{y:g}" for x, y in points)
        parts.append(
            f'<polyline points="{coordinates}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>'
        )
        for date, value, (x, y) in zip(dates, values, points):
            parts.append(
                f'<circle cx="{x:g}" cy="{y:g}" r="4" fill="{color}">'
                f'<title>{date:%Y-%m-%d} | {name}: {value:g} mmHg</title></circle>'
            )
    parts.append("</g></svg>")
    return "\n".join(parts)


def main():
    with Path("blood_pressure_pairs.csv").open(encoding="utf-8", newline="") as source:
        reader = csv.DictReader(source)
        first = next(reader, None)
        if first is None:
            raise SystemExit("No blood pressure readings found.")
        patient = first["subject_reference"]
        rows = [first]
        rows.extend(row for row in reader if row["subject_reference"] == patient)

    rows.sort(key=measurement_time)
    output = Path("blood_pressure_trend.svg")
    output.write_text(build_chart(rows), encoding="utf-8")
    days = (measurement_time(rows[-1]) - measurement_time(rows[0])).days
    print(f"Wrote {output} with {len(rows)} paired readings over {days:,} days.")


if __name__ == "__main__":
    main()
