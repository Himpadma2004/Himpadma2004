"""Redraws assets/languages.svg and the 'recently updated' list from your public repos."""
import collections, json, os, re, urllib.request

USER = "Himpadma2004"
COLORS = ["#f08fb8", "#9fd8e8", "#f4c45a", "#b7a6f5", "#8fe0b0", "#eef6fb"]

def fetch():
    repos, page = [], 1
    while True:
        req = urllib.request.Request(f"https://api.github.com/users/{USER}/repos?per_page=100&page={page}&sort=pushed")
        if os.getenv("GITHUB_TOKEN"):
            req.add_header("Authorization", "Bearer " + os.environ["GITHUB_TOKEN"])
        batch = json.load(urllib.request.urlopen(req))
        repos += batch
        if len(batch) < 100:
            return [r for r in repos if not r["fork"] and r["name"] != USER]
        page += 1

def chart(counts):
    total = sum(counts.values())
    rows = counts.most_common(6)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="900" height="{70+36*len(rows)}" font-family="Segoe UI,Arial,sans-serif" font-size="15">',
           '<rect width="100%" height="100%" rx="14" fill="#0f1630"/>',
           f'<text x="28" y="36" fill="#eef6fb" font-size="18" font-weight="600">Main language across {total} public repositories</text>']
    for i, (name, n) in enumerate(rows):
        y = 60 + 36 * i
        out.append(f'<text x="28" y="{y+13}" fill="#eef6fb">{name}</text>'
                   f'<rect x="200" y="{y}" width="580" height="16" rx="8" fill="#1d2849"/>'
                   f'<rect x="200" y="{y}" width="{580*n/total:.0f}" height="16" rx="8" fill="{COLORS[i]}"/>'
                   f'<text x="796" y="{y+13}" fill="#9fd8e8">{n} repos</text>' if n > 1 else
                   f'<text x="28" y="{y+13}" fill="#eef6fb">{name}</text>'
                   f'<rect x="200" y="{y}" width="580" height="16" rx="8" fill="#1d2849"/>'
                   f'<rect x="200" y="{y}" width="{580*n/total:.0f}" height="16" rx="8" fill="{COLORS[i]}"/>'
                   f'<text x="796" y="{y+13}" fill="#9fd8e8">1 repo</text>')
    open("assets/languages.svg", "w").write("".join(out) + "</svg>")

def main():
    repos = fetch()
    label = lambda l: "Python notebooks" if l == "Jupyter Notebook" else l
    chart(collections.Counter(label(r["language"]) for r in repos if r["language"]))
    latest = "\n".join(f"- [{r['name']}]({r['html_url']}) · {label(r['language']) or 'docs'}" for r in repos[:5])
    text = open("README.md", encoding="utf-8").read()
    text = re.sub(r"(<!--latest-->\n).*?(\n<!--/latest-->)", lambda m: m[1] + latest + m[2], text, flags=re.S)
    open("README.md", "w", encoding="utf-8").write(text)

if __name__ == "__main__":
    main()
