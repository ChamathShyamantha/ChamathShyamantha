"""Draw the Contribution City cards (hero, population, landmarks) as SVGs.

Runs daily in GitHub Actions. Only uses the Python standard library.
Set GITHUB_TOKEN to get the yearly contribution count (GraphQL needs a token).
"""
import base64
import json
import os
import textwrap
import urllib.request
from collections import Counter
from datetime import datetime, timezone
from html import escape

USER = os.environ.get("PROFILE_USER", "ChamathShyamantha")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
DISPLAY_NAME = os.environ.get("DISPLAY_NAME", "DR Psycho")
ROLE = os.environ.get("ROLE", "Frontend or full-stack engineer")
# The four projects shown under "Landmarks", in order.
LANDMARKS = os.environ.get(
    "LANDMARKS",
    "Discord-AI-chat-bot-Misaki-,maya-ai-desktop,PDF-Filtering-Software,lofi-radio-for-vibe-coding",
).split(",")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")

FONT = "'Segoe UI',Ubuntu,'Helvetica Neue',sans-serif"
MONO = "'JetBrains Mono','Cascadia Code',Consolas,monospace"


def get(url, data=None):
    headers = {"User-Agent": "contribution-city-readme", "Accept": "application/vnd.github+json"}
    if TOKEN:
        headers["Authorization"] = f"Bearer {TOKEN}"
    req = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def get_json(url, data=None):
    return json.loads(get(url, data))


def contributions():
    if not TOKEN:
        return int(os.environ.get("CONTRIBUTIONS", "0"))
    q = {"query": 'query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{totalContributions}}}}',
         "variables": {"u": USER}}
    d = get_json("https://api.github.com/graphql", json.dumps(q).encode())
    return d["data"]["user"]["contributionsCollection"]["contributionCalendar"]["totalContributions"]


def defs():
    return """<defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#06201c"/><stop offset=".55" stop-color="#0a2e29"/><stop offset="1" stop-color="#071a1d"/></linearGradient>
    <linearGradient id="edge" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#2dd4bf"/><stop offset=".5" stop-color="#34d399"/><stop offset="1" stop-color="#22d3ee"/></linearGradient>
    <radialGradient id="aur1" cx=".2" cy="0" r=".7"><stop offset="0" stop-color="#2dd4bf" stop-opacity=".32"/><stop offset="1" stop-color="#2dd4bf" stop-opacity="0"/></radialGradient>
    <radialGradient id="aur2" cx=".85" cy="1" r=".6"><stop offset="0" stop-color="#22d3ee" stop-opacity=".22"/><stop offset="1" stop-color="#22d3ee" stop-opacity="0"/></radialGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="6"/></filter>
  </defs>
  <style>
    .pulse{animation:p 4s ease-in-out infinite}@keyframes p{0%,100%{opacity:.45}50%{opacity:1}}
    .drift{animation:d 12s ease-in-out infinite alternate}@keyframes d{from{transform:translateX(-40px)}to{transform:translateX(60px)}}
  </style>"""


def frame(w, h, body):
    iw, ih = w - 20, h - 20
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" font-family="{FONT}">
  {defs()}
  <clipPath id="card"><rect x="10" y="10" width="{iw}" height="{ih}" rx="22"/></clipPath>
  <rect x="10" y="10" width="{iw}" height="{ih}" rx="22" fill="none" stroke="url(#edge)" stroke-width="3" filter="url(#glow)" class="pulse"/>
  <g clip-path="url(#card)">
    <rect x="10" y="10" width="{iw}" height="{ih}" fill="url(#bg)"/>
    <g class="drift"><rect x="-110" y="10" width="{iw + 240}" height="{ih}" fill="url(#aur1)"/></g>
    <rect x="10" y="10" width="{iw}" height="{ih}" fill="url(#aur2)"/>
  </g>
  <rect x="10" y="10" width="{iw}" height="{ih}" rx="22" fill="none" stroke="url(#edge)" stroke-opacity=".8" stroke-width="1.5"/>
{body}
</svg>
"""


def hero(user, langs, contrib, repos):
    avatar = base64.b64encode(get(user["avatar_url"] + "&s=160" if "?" in user["avatar_url"] else user["avatar_url"] + "?s=160")).decode()
    loc = (user.get("location") or "").upper()
    handle = f"@{USER.upper()}" + (f" · {escape(loc)}" if loc else "")
    pills, x = [], 0
    for lang in langs[:5]:
        w = 18 + len(lang) * 8
        pills.append(f'<rect fill="#0b3a33" stroke="#2dd4bf" stroke-opacity=".45" x="{x}" width="{w}" height="26" rx="13"/>'
                     f'<text fill="#ccfbf1" font-size="12" font-weight="600" x="{x + w / 2}" y="17.5" text-anchor="middle">{escape(lang)}</text>')
        x += w + 10
    lead = langs[0] if langs else "code"
    body = f"""  <clipPath id="avc"><circle cx="108" cy="96" r="50"/></clipPath>
  <circle cx="108" cy="96" r="56" fill="none" stroke="url(#edge)" stroke-width="3" class="pulse"/>
  <image href="data:image/jpeg;base64,{avatar}" x="58" y="46" width="100" height="100" clip-path="url(#avc)" preserveAspectRatio="xMidYMid slice"/>
  <text x="190" y="62" fill="#5eead4" font-size="13" font-weight="700" letter-spacing="1.5">{handle}</text>
  <text x="188" y="112" fill="#f0fdfa" font-size="46" font-weight="800">{escape(DISPLAY_NAME)}</text>
  <text x="190" y="140" fill="#99f6e4" font-size="15">{escape(ROLE)} · building with {escape(lead)} on GitHub</text>
  <g transform="translate(190,160)">{''.join(pills)}</g>
  <line x1="680" y1="50" x2="680" y2="170" stroke="#2dd4bf" stroke-opacity=".25"/>
  <text x="765" y="98" fill="#5eead4" font-size="42" font-weight="800" text-anchor="middle">{contrib:,}</text>
  <text x="765" y="122" fill="#99f6e4" font-size="11" font-weight="700" letter-spacing="2" text-anchor="middle">CONTRIBUTIONS</text>
  <text x="765" y="152" fill="#ccfbf1" font-size="14" font-weight="700" text-anchor="middle">{repos} repos · {user['followers']} followers</text>"""
    return frame(860, 220, body)


def population(stars, contrib, repos, followers):
    tiles = [("Stars", stars, "#2dd4bf", 50), ("Contributions", contrib, "#a78bfa", 1000),
             ("Repos", repos, "#60a5fa", 50), ("Followers", followers, "#34d399", 50)]
    parts = ['  <text x="44" y="58" fill="#f0fdfa" font-size="20" font-weight="800">Profile Signal</text>',
             '  <text x="44" y="78" fill="#5eead4" font-size="12">Live GitHub stats, refreshed every day</text>']
    w, gap, x0 = 186, 14, 44
    for i, (label, val, color, cap) in enumerate(tiles):
        x = x0 + i * (w + gap)
        fill = max(0.06, min(1.0, val / cap)) * (w - 32)
        parts.append(f"""  <g transform="translate({x},96)">
    <rect width="{w}" height="96" rx="14" fill="#041714" fill-opacity=".7" stroke="#2dd4bf" stroke-opacity=".3"/>
    <text x="16" y="26" fill="#99f6e4" font-size="12" font-weight="700">{label}</text>
    <text x="16" y="60" fill="{color}" font-size="28" font-weight="800">{val:,}</text>
    <rect x="16" y="74" width="{w - 32}" height="6" rx="3" fill="#0b3a33"/>
    <rect x="16" y="74" width="{fill:.0f}" height="6" rx="3" fill="{color}"/>
  </g>""")
    return frame(860, 220, "\n".join(parts))


def ago(iso):
    days = (datetime.now(timezone.utc) - datetime.fromisoformat(iso.replace("Z", "+00:00"))).days
    if days < 1:
        return "updated today"
    if days < 30:
        return f"updated {days}d ago"
    if days < 365:
        return f"updated {days // 30}mo ago"
    return f"updated {days // 365}y ago"


def landmarks(repos):
    w, h = 380, 130
    parts = [f'  <text x="44" y="50" fill="#5eead4" font-size="12" font-family="{MONO}" letter-spacing="1">LANDMARKS.LOG</text>',
             f'  <text x="816" y="50" fill="#5eead4" font-size="12" font-family="{MONO}" text-anchor="end">{len(repos)} projects</text>']
    for i, r in enumerate(repos):
        x = 44 + (i % 2) * (w + 16)
        y = 68 + (i // 2) * (h + 16)
        desc = (r.get("description") or "No description provided.").strip().strip("\"' ")
        lines = textwrap.wrap(desc, 50)[:2]
        if len(textwrap.wrap(desc, 50)) > 2:
            lines[1] = lines[1][:47].rstrip() + "…"
        name = r["name"] if len(r["name"]) <= 30 else r["name"][:29] + "…"
        meta = " · ".join(filter(None, [r.get("language"), f"★ {r['stargazers_count']}", ago(r["pushed_at"])]))
        desc_svg = "".join(f'<text x="16" y="{62 + j * 17}" fill="#ccfbf1" font-size="12">{escape(t)}</text>' for j, t in enumerate(lines))
        parts.append(f"""  <a href="{escape(r['html_url'])}"><g transform="translate({x},{y})">
    <rect width="{w}" height="{h}" rx="12" fill="#041714" fill-opacity=".75" stroke="#2dd4bf" stroke-opacity=".35"/>
    <circle cx="20" cy="22" r="4" fill="#2dd4bf" class="pulse"/>
    <text x="32" y="26" fill="#f0fdfa" font-size="14" font-weight="700" font-family="{MONO}">{escape(name)}</text>
    {desc_svg}
    <line x1="16" y1="{h - 34}" x2="{w - 16}" y2="{h - 34}" stroke="#2dd4bf" stroke-opacity=".18"/>
    <text x="16" y="{h - 14}" fill="#5eead4" font-size="11" font-family="{MONO}">{escape(meta)}</text>
  </g></a>""")
    rows = (len(repos) + 1) // 2
    return frame(860, 68 + rows * (h + 16) + 26, "\n".join(parts))


def city():
    """Wrap the 3D skyline in the same rounded aurora frame as the other cards."""
    src = os.path.join(OUT, "..", "profile-3d-contrib", "profile-city-teal.svg")
    if not os.path.exists(src):
        return None
    data = base64.b64encode(open(src, "rb").read()).decode()
    iw = 840
    ih = round(iw * 850 / 1280)
    body = f"""  <clipPath id="cityclip"><rect x="10" y="10" width="{iw}" height="{ih}" rx="22"/></clipPath>
  <image href="data:image/svg+xml;base64,{data}" x="10" y="10" width="{iw}" height="{ih}" clip-path="url(#cityclip)"/>
  <rect x="10" y="10" width="{iw}" height="{ih}" rx="22" fill="none" stroke="url(#edge)" stroke-opacity=".8" stroke-width="1.5"/>"""
    return frame(iw + 20, ih + 20, body)


def main():
    user = get_json(f"https://api.github.com/users/{USER}")
    repos = get_json(f"https://api.github.com/users/{USER}/repos?per_page=100&type=owner")
    own = [r for r in repos if not r["fork"]]
    stars = sum(r["stargazers_count"] for r in own)
    langs = [l for l, _ in Counter(r["language"] for r in own if r["language"]).most_common()]
    contrib = contributions()
    by_name = {r["name"].lower(): r for r in repos}
    picks = []
    for name in LANDMARKS:
        name = name.strip()
        r = by_name.get(name.lower())
        if r is None and name:
            try:
                r = get_json(f"https://api.github.com/repos/{USER}/{name}")
            except Exception:
                r = None
        if r:
            picks.append(r)

    os.makedirs(OUT, exist_ok=True)
    files = {"hero.svg": hero(user, langs, contrib, user["public_repos"]),
             "population.svg": population(stars, contrib, user["public_repos"], user["followers"]),
             "landmarks.svg": landmarks(picks[:4])}
    city_svg = city()
    if city_svg:
        files["city.svg"] = city_svg
    for fname, svg in files.items():
        with open(os.path.join(OUT, fname), "w", encoding="utf-8") as f:
            f.write(svg)
    print(f"stars={stars} contributions={contrib} repos={user['public_repos']} followers={user['followers']} landmarks={len(picks)}")


if __name__ == "__main__":
    main()
