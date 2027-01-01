"""Refresh the GitHub stat counts in the README.md count badges."""
import json, os, pathlib, re, urllib.request

USER = os.environ.get("GH_USER", "MainakVerse")
TOKEN = os.environ.get("GH_TOKEN")
README = pathlib.Path("README.md")


def get(path):
    headers = {"Accept": "application/vnd.github+json", "User-Agent": "readme-stats"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request("https://api.github.com/" + path, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)


def count(kind, query):
    return get(f"search/{kind}?q={query}&per_page=1")["total_count"]


def main():
    stats = {
        "commits": count("commits", f"author:{USER}"),
        "repos": get(f"users/{USER}")["public_repos"],
        "prs": count("issues", f"author:{USER}+type:pr"),
        "issues": count("issues", f"author:{USER}+type:issue"),
    }
    text = README.read_text(encoding="utf-8")
    for name, value in stats.items():
        pattern = rf'(img\.shields\.io/badge/)\d+(-[0-9a-f]{{6}}\?[^"]*" alt="{name} count")'
        text, found = re.subn(pattern, rf"\g<1>{value}\g<2>", text)
        if not found:
            raise SystemExit(f"badge for {name} missing in README.md")
    README.write_text(text, encoding="utf-8", newline="\n")
    print(stats)


if __name__ == "__main__":
    main()
