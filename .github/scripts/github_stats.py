"""Write one neon SVG (icon + count) per GitHub stat into assets/stats/."""
import json, os, pathlib, urllib.request

USER = os.environ.get("GH_USER", "MainakVerse")
TOKEN = os.environ.get("GH_TOKEN")
OUT = pathlib.Path("assets/stats")


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "readme-stats"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request("https://api.github.com/" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def count(kind, query):
    return get(f"search/{kind}?q={query}&per_page=1")["total_count"]


# 24x24 line icons
ICONS = {
    "commits": '<circle cx="12" cy="12" r="4"/><path d="M1 12h7M16 12h7"/>',
    "repos": '<path d="M5 19V4a2 2 0 0 1 2-2h12v15H7a2 2 0 0 0 0 4h12v-4M9 6h6"/>',
    "prs": '<circle cx="6" cy="5" r="3"/><circle cx="6" cy="19" r="3"/><circle cx="18" cy="19" r="3"/>'
           '<path d="M6 8v8M18 16V9a4 4 0 0 0-4-4h-2M15 2l-3 3 3 3"/>',
    "issues": '<circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="2"/>',
}
COLORS = {"commits": "#00e5ff", "repos": "#d96bff", "prs": "#ff8a3d", "issues": "#39ff88"}


def svg(name, value):
    color = COLORS[name]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="150" height="48" viewBox="0 0 150 48">
  <defs><filter id="g" x="-50%" y="-50%" width="200%" height="200%">
    <feDropShadow dx="0" dy="0" stdDeviation="2.5" flood-color="{color}"/>
  </filter></defs>
  <g filter="url(#g)">
    <g transform="translate(18 12)" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">{ICONS[name]}</g>
    <text x="54" y="33" fill="{color}" font-family="Segoe UI, Helvetica, Arial, sans-serif" font-size="26" font-weight="700">{value}</text>
  </g>
</svg>
'''


def main():
    stats = {
        "commits": count("commits", f"author:{USER}"),
        "repos": get(f"users/{USER}")["public_repos"],
        "prs": count("issues", f"author:{USER}+type:pr"),
        "issues": count("issues", f"author:{USER}+type:issue"),
    }
    OUT.mkdir(parents=True, exist_ok=True)
    for name, value in stats.items():
        (OUT / f"{name}.svg").write_text(svg(name, value), encoding="utf-8", newline="\n")
    print(stats)


if __name__ == "__main__":
    main()
