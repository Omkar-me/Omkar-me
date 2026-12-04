
import json
import os
import urllib.request
from datetime import date

USERNAME = "Omkar-me"
TOKEN = os.environ["GH_TOKEN"]
OUTPUT_DIR = "stats-output"

QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        totalContributions
        weeks {
          contributionDays {
            date
            contributionCount
          }
        }
      }
    }
  }
}
"""

def fetch_calendar():
    payload = json.dumps({
        "query": QUERY,
        "variables": {"login": USERNAME}
    }).encode("utf-8")

    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=payload,
        headers={
            "Authorization": f"Bearer {TOKEN}",
            "Content-Type": "application/json",
            "User-Agent": "Omkar-Profile-Stats"
        },
        method="POST"
    )

    with urllib.request.urlopen(request) as response:
        result = json.loads(response.read())

    if "errors" in result:
        raise RuntimeError(result["errors"])

    return result["data"]["user"]["contributionsCollection"]["contributionCalendar"]

def make_svg(calendar):
    weeks = calendar["weeks"]
    total = calendar["totalContributions"]

    cell = 13
    gap = 4
    left = 48
    top = 48

    colors = ["#172536", "#123e52", "#12617b", "#1596b5", "#58d5ff"]

    def color_for(count):
        if count == 0:
            return colors[0]
        if count <= 2:
            return colors[1]
        if count <= 5:
            return colors[2]
        if count <= 9:
            return colors[3]
        return colors[4]

    width = left + len(weeks) * (cell + gap) + 25
    height = 150

    parts = [
        f'''<svg xmlns="http://www.w3.org/2000/svg"
        width="{width}" height="{height}"
        viewBox="0 0 {width} {height}">
        <style>
          .heading {{font:bold 20px Arial;fill:#ffffff}}
          .sub {{font:12px Arial;fill:#a9bfd0}}
          .month {{font:11px Arial;fill:#a9bfd0}}
          .day {{font:10px Arial;fill:#a9bfd0}}
        </style>
        <rect width="100%" height="100%" rx="14" fill="#101c2c"
              stroke="#2c5364"/>
        <text x="{left}" y="25" class="heading">
          Contribution Activity
        </text>
        <text x="{width-20}" y="25" text-anchor="end" class="sub">
          {total} contributions in the last year
        </text>
        '''
    ]

    # Weekday labels
    for label, row in [("Mon", 1), ("Wed", 3), ("Fri", 5)]:
        y = top + row * (cell + gap) + 10
        parts.append(
            f'<text x="12" y="{y}" class="day">{label}</text>'
        )

    # Contribution squares and month labels
    previous_month = None

    for week_index, week in enumerate(weeks):
        x = left + week_index * (cell + gap)

        for day_data in week["contributionDays"]:
            day_date = date.fromisoformat(day_data["date"])
            count = day_data["contributionCount"]

            # Sunday is row 0, Monday is row 1, etc.
            row = (day_date.weekday() + 1) % 7
            y = top + row * (cell + gap)

            title = (
                f'{count} contributions on {day_date.isoformat()}'
            )

            parts.append(
                f'<rect x="{x}" y="{y}" width="{cell}" height="{cell}" '
                f'rx="3" fill="{color_for(count)}">'
                f'<title>{title}</title></rect>'
            )

            if day_date.month != previous_month and day_date.day <= 7:
                parts.append(
                    f'<text x="{x}" y="42" class="month">'
                    f'{day_date.strftime("%b")}</text>'
                )
                previous_month = day_date.month

    # Legend
    legend_x = width - 190
    legend_y = height - 13

    parts.append(
        f'<text x="{legend_x-35}" y="{legend_y}" '
        f'class="day">Less</text>'
    )

    for i, color in enumerate(colors):
        x = legend_x + i * 17
        parts.append(
            f'<rect x="{x}" y="{legend_y-10}" width="11" '
            f'height="11" rx="2" fill="{color}"/>'
        )

    parts.append(
        f'<text x="{legend_x+95}" y="{legend_y}" '
        f'class="day">More</text>'
    )

    parts.append("</svg>")
    return "\n".join(parts)

def main():
    print("Fetching contribution calendar...")
    calendar = fetch_calendar()

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    output_path = os.path.join(
        OUTPUT_DIR, "contributions.svg"
    )

    with open(output_path, "w", encoding="utf-8") as file:
        file.write(make_svg(calendar))

    print("Contribution graph generated!")
    print("Total contributions:", calendar["totalContributions"])
    print("Saved to:", output_path)

if __name__ == "__main__":
    main()
