import base64
import json
import math
import os
import urllib.request
import xml.sax.saxutils as xml_escape
from collections import Counter

USERNAME = "Omkar-me"
OUTPUT_DIR = "stats-output"
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.abspath(os.path.join(SCRIPT_DIR, "..", ".."))
GITHUB_ICON_PATH = os.path.join(ROOT_DIR, "Assets", "icons", "github.svg")


def get_github_logo():
    try:
        with open(GITHUB_ICON_PATH, "r", encoding="utf-8") as icon_file:
            svg = icon_file.read()

        encoded = base64.b64encode(svg.encode("utf-8")).decode("ascii")
        return (
            f'<image href="data:image/svg+xml;base64,{encoded}" '
            'x="28" y="17" width="28" height="28"/>'
        )
    except FileNotFoundError:
        print("GitHub icon not found:", GITHUB_ICON_PATH)
        return ""
os.makedirs(OUTPUT_DIR, exist_ok=True)

def fetch(endpoint):
    url = "https://api.github.com" + endpoint
    request = urllib.request.Request(
        url,
        headers={
            "Accept": "application/vnd.github+json",
            "User-Agent": "Omkar-GitHub-Stats"
        }
    )
    with urllib.request.urlopen(request) as response:
        return json.loads(response.read())

def safe(value):
    return xml_escape.escape(str(value))

def save_svg(filename, content):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as file:
        file.write(content)
    print("Created:", path)

def stats_card(user, repos):
    original = [r for r in repos if not r["fork"]]

    stars = sum(r["stargazers_count"] for r in original)
    forks = sum(r["forks_count"] for r in original)

    stats = [
        ("Public repositories", user["public_repos"], "▣"),
        ("Followers", user["followers"], "♙"),
        ("Following", user["following"], "↗"),
        ("Stars received", stars, "★"),
        ("Forks received", forks, "⑂"),
    ]

    rows = ""
    for i, (label, value, symbol) in enumerate(stats):
        y = 112 + i * 43
        rows += f'''
        <circle cx="48" cy="{y-5}" r="15" fill="#183a50"/>
        <text x="48" y="{y}" text-anchor="middle"
              font-size="17" fill="#58d5ff">{symbol}</text>
        <text x="78" y="{y}" class="label">{safe(label)}</text>
        <text x="510" y="{y}" text-anchor="end"
              class="value">{safe(value)}</text>
        '''
        github_logo = get_github_logo()

    return f'''<svg xmlns="http://www.w3.org/2000/svg"
    width="540" height="350" viewBox="0 0 540 350">
    <defs>
      <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
        <stop stop-color="#142b40"/>
        <stop offset="1" stop-color="#091522"/>
      </linearGradient>
    </defs>
    <style>
      .title {{font:bold 25px Arial;fill:#ffffff}}
      .label {{font:16px Arial;fill:#b8c7d9}}
      .value {{font:bold 19px Arial;fill:#58d5ff}}
    </style>
    <rect width="100%" height="100%" rx="18"
          fill="url(#bg)" stroke="#2c5364" stroke-width="2"/>
       {github_logo}
   <text x="68" y="45" class="title">GitHub Statistics</text>
    <text x="510" y="45" text-anchor="end"
          font-size="13" fill="#58d5ff">OMKAR / PROFILE</text>
    <path d="M28 65 H512" stroke="#2c5364"/>
    {rows}
    <text x="28" y="330" font-size="11" fill="#728da5">
      github.com/{USERNAME}
    </text>
    </svg>'''

def language_card(languages):
    colors = {
        "Java": "#b07219",
        "Python": "#3572A5",
        "JavaScript": "#f1e05a",
        "C++": "#f34b7d",
        "C": "#555555",
        "HTML": "#e34c26",
        "CSS": "#563d7c",
        "TypeScript": "#3178c6",
        "C#": "#178600",
        "Go": "#00ADD8",
        "PHP": "#4F5D95",
        "Ruby": "#701516",
        "Kotlin": "#A97BFF",
        "Rust": "#dea584"
    }

    total = sum(languages.values())
    if total == 0:
        return '''<svg xmlns="http://www.w3.org/2000/svg"
        width="540" height="330">
        <rect width="100%" height="100%" rx="18"
              fill="#101c2c" stroke="#2c5364"/>
        <text x="28" y="50" fill="white" font-size="24">
          Language Distribution
        </text>
        <text x="28" y="150" fill="#b8c7d9" font-size="17">
          No language data found in public repositories.
        </text>
        </svg>'''

    top = languages.most_common(7)
    cx, cy, radius = 145, 175, 85
    circumference = 2 * math.pi * radius
    offset = 0
    circles = ""

    for language, amount in top:
        percentage = amount / total
        dash = percentage * circumference
        color = colors.get(language, "#58d5ff")

        circles += f'''
        <circle cx="{cx}" cy="{cy}" r="{radius}"
          fill="none" stroke="{color}" stroke-width="23"
          stroke-dasharray="{dash} {circumference-dash}"
          stroke-dashoffset="{-offset}"
          transform="rotate(-90 {cx} {cy})"/>
        '''
        offset += dash

    legend = ""
    for i, (language, amount) in enumerate(top):
        y = 95 + i * 34
        percentage = amount / total * 100
        color = colors.get(language, "#58d5ff")

        legend += f'''
        <circle cx="285" cy="{y-5}" r="6" fill="{color}"/>
        <text x="302" y="{y}" fill="#b8c7d9"
              font-size="15">{safe(language)}</text>
        <text x="510" y="{y}" text-anchor="end"
              fill="#ffffff" font-size="15">{percentage:.1f}%</text>
        '''

    return f'''<svg xmlns="http://www.w3.org/2000/svg"
    width="540" height="330" viewBox="0 0 540 330">
    <rect width="100%" height="100%" rx="18"
          fill="#101c2c" stroke="#2c5364" stroke-width="2"/>
    <text x="28" y="45" fill="#ffffff"
          font-size="25" font-weight="bold">
      Language Distribution
    </text>
    {circles}
    <text x="{cx}" y="{cy-4}" text-anchor="middle"
          fill="white" font-size="20" font-weight="bold">
      {len(languages)}
    </text>
    <text x="{cx}" y="{cy+18}" text-anchor="middle"
          fill="#b8c7d9" font-size="12">Languages</text>
    {legend}
    <text x="28" y="310" fill="#728da5" font-size="11">
      Based on repository code size
    </text>
    </svg>'''

def main():
    print("Fetching GitHub profile...")
    user = fetch(f"/users/{USERNAME}")

    repos = []
    page = 1

    while True:
        batch = fetch(
            f"/users/{USERNAME}/repos?per_page=100&page={page}&type=owner"
        )
        repos.extend(batch)
        if len(batch) < 100:
            break
        page += 1

    original = [r for r in repos if not r["fork"]]

    print("Calculating repository statistics...")
    save_svg("stats.svg", stats_card(user, repos))

    languages = Counter()

    print("Fetching language data...")
    for repo in original:
        if repo["size"] == 0:
            continue
        try:
            data = fetch(
                f"/repos/{USERNAME}/{repo['name']}/languages"
            )
            languages.update(data)
        except Exception as error:
            print("Skipped:", repo["name"], error)


    print("\nGeneration completed!")
    print("Repositories:", len(original))
    print("Stars:", sum(r["stargazers_count"] for r in original))
    print("Languages found:", dict(languages))

if __name__ == "__main__":
    main()
