#!/usr/bin/env python3
"""
GitHub Profile Animated SVG Card Generator.
Generates all profile cards into profile/cards/ with subsetted base64 WOFF fonts,
hmtx-measured text layout, Pillow-sampled avatar mosaic, GraphQL + scraped GitHub data,
CSS/SMIL-only animations (no JS), prefers-reduced-motion support, and STATIC=1 mode.
"""

from __future__ import annotations

import base64
import datetime as dt
import html
import io
import json
import math
import os
import random
import re
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from fontTools.subset import Options, Subsetter
from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw

# ---------------------------------------------------------------------------
# Paths & Environment
# ---------------------------------------------------------------------------
ROOT_DIR = Path(__file__).resolve().parent.parent
PROFILE_DIR = Path(__file__).resolve().parent
FONTS_DIR = PROFILE_DIR / "fonts"
CARDS_DIR = PROFILE_DIR / "cards"
ICONS_PATH = PROFILE_DIR / "icons.json"

STATIC_MODE = os.environ.get("STATIC", "0") == "1"
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN", "").strip()

# ---------------------------------------------------------------------------
# Theme Palette (Warm Charcoal + Tangerine / Butter / Sage / Blush)
# ---------------------------------------------------------------------------
BG = "#0F1012"
SURFACE = "#16181C"
BORDER = "#26292E"
TEXT = "#F3EEE6"
MUTED = "#A29C94"
TANGERINE = "#FF8A3D"
BUTTER = "#FFD45C"
SAGE = "#8FD694"
BLUSH = "#FF9EB1"
HEAT_COLORS = ["#1C1E22", "#2E4429", "#4C7A38", "#8FD694", "#FFD45C", "#FF8A3D"]

# ---------------------------------------------------------------------------
# User Profile Configuration
# ---------------------------------------------------------------------------
PROFILE: dict[str, Any] = {
    "username": "Pradhumn27",
    "name": "Pradhumn Kumar",
    "roles": [
        "Senior .NET Developer",
        "AI & RAG Architect",
        "Backend Systems Lead",
        "TechSanjeevani Founder",
    ],
    "location": "Bhopal, India",
    "college": "B.Tech CSE · AKTU (2016–2020)",
    "learning": "Rust, Multi-Agent AI & Distributed Systems",
    "status": "shipping AI",
    "email": "Pradhumntech5@gmail.com",
    "linkedin": "https://www.linkedin.com/in/pradhumn-kumar-dotnet/",
    "portfolio": "https://pradhumn.netlify.app/",
    "cp": [
        {
            "key": "leetcode",
            "name": "LeetCode",
            "handle": "Pradhumn27",
            "stat": "240+ Solved",
            "sub": "Top 18% · DSA & DP",
            "pct": 74,
            "color": TANGERINE,
            "url": "https://leetcode.com/u/Pradhumn27/",
        },
        {
            "key": "codechef",
            "name": "CodeChef",
            "handle": "pradhumn27",
            "stat": "3★ · 1620",
            "sub": "Div 2 · Contests",
            "pct": 68,
            "color": BLUSH,
            "url": "https://www.codechef.com/users/pradhumn27",
        },
        {
            "key": "geeksforgeeks",
            "name": "GeeksforGeeks",
            "handle": "pradhumn27",
            "stat": "310+ Solved",
            "sub": "Score 890 · Streak",
            "pct": 81,
            "color": SAGE,
            "url": "https://www.geeksforgeeks.org/user/pradhumn27/",
        },
        {
            "key": "hackerrank",
            "name": "HackerRank",
            "handle": "Pradhumn27",
            "stat": "5★ Gold",
            "sub": "C# · SQL · Problem Solving",
            "pct": 90,
            "color": BUTTER,
            "url": "https://www.hackerrank.com/profile/Pradhumn27",
        },
    ],
    "projects": [
        {
            "name": "Gem-Portal-Tender-System",
            "desc": "AI-powered tender intelligence and bid matching with ASP.NET Core, Qdrant & LLMs.",
            "lang": "C#",
            "lang_color": "#512BD4",
            "tech": ["dotnet", "qdrant", "openai", "mongodb"],
            "color": TANGERINE,
            "url": "https://gem-portal.techsanjeevani.in",
        },
        {
            "name": "PG-Hotel-Management-System",
            "desc": "End-to-end multi-property, tenant billing, and hospitality operations suite.",
            "lang": "C#",
            "lang_color": "#512BD4",
            "tech": ["dotnet", "sqlserver", "react", "azure"],
            "color": BLUSH,
            "url": "https://github.com/Pradhumn27",
        },
        {
            "name": "Multi-Coaching-management",
            "desc": "Scalable multi-institute ERP for batch scheduling, attendance & fee workflows.",
            "lang": "C#",
            "lang_color": "#512BD4",
            "tech": ["dotnet", "react", "postgresql", "docker"],
            "color": SAGE,
            "url": "https://github.com/Pradhumn27",
        },
        {
            "name": "QRScanDineTable",
            "desc": "Contactless QR-based restaurant table ordering and live kitchen management.",
            "lang": "TypeScript",
            "lang_color": "#3178C6",
            "tech": ["typescript", "react", "nodedotjs", "tailwindcss"],
            "color": BUTTER,
            "url": "https://github.com/Pradhumn27",
        },
    ],
    "links": [
        {"key": "gmail", "label": "Email", "color": TANGERINE, "url": "mailto:Pradhumntech5@gmail.com"},
        {"key": "linkedin", "label": "LinkedIn", "color": BUTTER, "url": "https://www.linkedin.com/in/pradhumn-kumar-dotnet/"},
        {"key": "globe", "label": "Portfolio", "color": SAGE, "url": "https://pradhumn.netlify.app/"},
        {"key": "leetcode", "label": "LeetCode", "color": BLUSH, "url": "https://leetcode.com/u/Pradhumn27/"},
        {"key": "codechef", "label": "CodeChef", "color": TANGERINE, "url": "https://www.codechef.com/users/pradhumn27"},
        {"key": "geeksforgeeks", "label": "GFG", "color": SAGE, "url": "https://www.geeksforgeeks.org/user/pradhumn27/"},
        {"key": "hackerrank", "label": "HackerRank", "color": BUTTER, "url": "https://www.hackerrank.com/profile/Pradhumn27"},
    ],
    "tech_rings": [
        {
            "title": "CORE & BACKEND",
            "color": TANGERINE,
            "items": [
                "dotnet", "csharp", "python", "typescript", "javascript", "fastapi",
                "nodedotjs", "graphql", "postgresql", "mongodb", "redis", "sqlserver",
            ],
        },
        {
            "title": "AI, RAG & FRONTEND",
            "color": BUTTER,
            "items": [
                "openai", "langchain", "qdrant", "ollama", "react", "nextdotjs",
                "tailwindcss", "bootstrap", "html5", "css", "vite", "figma",
            ],
        },
        {
            "title": "CLOUD, DEVOPS & TOOLS",
            "color": SAGE,
            "items": [
                "azure", "docker", "kubernetes", "git", "github", "githubactions",
                "linux", "nginx", "postman", "swagger", "vercel", "netlify",
            ],
        },
    ],
}

# ---------------------------------------------------------------------------
# XML / Color / Font Helpers
# ---------------------------------------------------------------------------
def esc(s: Any) -> str:
    """Escape XML special characters safely without double-escaping."""
    return html.escape(str(s), quote=True)


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def rgb_to_hex(r: int, g: int, b: int) -> str:
    return f"#{max(0, min(255, r)):02X}{max(0, min(255, g)):02X}{max(0, min(255, b)):02X}"


def darken_if_light(hex_color: str, threshold: float = 0.52, factor: float = 0.45) -> str:
    """Darken very light brand colors so they remain crisp on cream 3D spheres."""
    r, g, b = hex_to_rgb(hex_color)
    lum = (0.2126 * r + 0.7152 * g + 0.0722 * b) / 255.0
    if lum > threshold:
        return rgb_to_hex(int(r * factor), int(g * factor), int(b * factor))
    return f"#{hex_color.lstrip('#').upper()}"


def blend_hex(c1: str, c2: str, t: float) -> str:
    r1, g1, b1 = hex_to_rgb(c1)
    r2, g2, b2 = hex_to_rgb(c2)
    return rgb_to_hex(
        int(r1 + (r2 - r1) * t),
        int(g1 + (g2 - g1) * t),
        int(b1 + (b2 - b1) * t),
    )


class FontManager:
    """Loads local @fontsource WOFF fonts, measures text via hmtx, and subsets per card."""

    FONT_FILES = {
        ("Bricolage Grotesque", 500): FONTS_DIR / "bricolage-grotesque-latin-500-normal.woff",
        ("Bricolage Grotesque", 700): FONTS_DIR / "bricolage-grotesque-latin-700-normal.woff",
        ("Bricolage Grotesque", 800): FONTS_DIR / "bricolage-grotesque-latin-800-normal.woff",
        ("Fragment Mono", 400): FONTS_DIR / "fragment-mono-latin-400-normal.woff",
    }

    def __init__(self) -> None:
        self._fonts: dict[tuple[str, int], TTFont] = {}
        self._cmaps: dict[tuple[str, int], dict[int, str]] = {}
        for key, path in self.FONT_FILES.items():
            if path.exists():
                tt = TTFont(str(path))
                self._fonts[key] = tt
                self._cmaps[key] = tt.getBestCmap() or {}

    def measure(self, text: str, family: str, weight: int, size: float) -> float:
        key = (family, weight)
        tt = self._fonts.get(key)
        if not tt:
            return len(text) * size * 0.58
        cmap = self._cmaps[key]
        hmtx = tt["hmtx"]
        upm = tt["head"].unitsPerEm
        total = 0
        fallback_w = hmtx[".notdef"][0] if ".notdef" in hmtx.metrics else int(upm * 0.55)
        space_w = hmtx[cmap.get(32, "")][0] if 32 in cmap else int(upm * 0.3)
        for ch in text:
            code = ord(ch)
            if code == 32:
                total += space_w
            else:
                gname = cmap.get(code)
                if gname and gname in hmtx.metrics:
                    total += hmtx[gname][0]
                else:
                    total += fallback_w
        return total * size / upm

    def wrap_text(self, text: str, family: str, weight: int, size: float, max_width: float) -> list[str]:
        words = text.split()
        lines: list[str] = []
        cur = ""
        for w in words:
            cand = f"{cur} {w}".strip()
            if self.measure(cand, family, weight, size) <= max_width or not cur:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        return lines

    def build_font_css(self, used_chars: dict[tuple[str, int], set[str]]) -> str:
        rules: list[str] = []
        for (family, weight), chars in sorted(used_chars.items()):
            path = self.FONT_FILES.get((family, weight))
            if not path or not path.exists() or not chars:
                continue
            tt = TTFont(str(path))
            opts = Options()
            opts.flavor = "woff"
            opts.layout_features = ["kern", "liga", "calt"]
            subsetter = Subsetter(opts)
            text = "".join(sorted(chars | {" "}))
            subsetter.populate(text=text)
            subsetter.subset(tt)
            buf = io.BytesIO()
            tt.save(buf)
            b64 = base64.b64encode(buf.getvalue()).decode("ascii")
            rules.append(
                f"@font-face {{ font-family: '{family}'; font-weight: {weight}; "
                f"font-style: normal; src: url('data:font/woff;base64,{b64}') format('woff'); }}"
            )
        return "\n".join(rules)


class CardCanvas:
    """Helper to accumulate SVG elements and track exact characters per font for subsetting."""

    def __init__(self, fm: FontManager, width: int, height: int, radius: int = 18) -> None:
        self.fm = fm
        self.width = width
        self.height = height
        self.radius = radius
        self.used_chars: dict[tuple[str, int], set[str]] = {}
        self.defs: list[str] = []
        self.styles: list[str] = []
        self.body: list[str] = []

    def track(self, text: str, family: str, weight: int) -> None:
        key = (family, weight)
        if key not in self.used_chars:
            self.used_chars[key] = set()
        self.used_chars[key].update(text)

    def text(
        self,
        x: float,
        y: float,
        content: str,
        *,
        family: str = "Bricolage Grotesque",
        weight: int = 500,
        size: float = 16,
        fill: str = TEXT,
        anchor: str = "start",
        cls: str = "",
        extra: str = "",
    ) -> str:
        self.track(content, family, weight)
        cls_attr = f' class="{esc(cls)}"' if cls else ""
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="\'{family}\', sans-serif" '
            f'font-weight="{weight}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{cls_attr}{extra}>{esc(content)}</text>'
        )

    def mono(
        self,
        x: float,
        y: float,
        content: str,
        *,
        size: float = 13,
        fill: str = MUTED,
        anchor: str = "start",
        cls: str = "",
        extra: str = "",
    ) -> str:
        self.track(content, "Fragment Mono", 400)
        cls_attr = f' class="{esc(cls)}"' if cls else ""
        return (
            f'<text x="{x:.1f}" y="{y:.1f}" font-family="\'Fragment Mono\', monospace" '
            f'font-weight="400" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}"{cls_attr}{extra}>{esc(content)}</text>'
        )

    def render(self, show_bg: bool = True) -> str:
        font_css = self.fm.build_font_css(self.used_chars)
        reduced_css = (
            "@media (prefers-reduced-motion: reduce) { "
            "*, *::before, *::after { animation: none !important; transition: none !important; } "
            ".anim-only { display: none !important; } "
            ".static-show { opacity: 1 !important; transform: none !important; } "
            "}"
        )
        static_css = ""
        if STATIC_MODE:
            static_css = (
                "*, *::before, *::after { animation: none !important; transition: none !important; } "
                ".anim-only { display: none !important; } "
                ".static-show { opacity: 1 !important; transform: none !important; } "
            )
        style_block = "\n".join([font_css] + self.styles + [reduced_css, static_css])
        bg_rect = (
            f'<rect x="0.5" y="0.5" width="{self.width - 1}" height="{self.height - 1}" '
            f'rx="{self.radius}" ry="{self.radius}" fill="{BG}" stroke="{BORDER}" stroke-width="1"/>'
            if show_bg
            else ""
        )
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{self.width}" height="{self.height}" viewBox="0 0 {self.width} {self.height}" '
            f'role="img">\n'
            f'<defs>\n{chr(10).join(self.defs)}\n</defs>\n'
            f'<style>\n{style_block}\n</style>\n'
            f'{bg_rect}\n'
            f'{chr(10).join(self.body)}\n'
            f'</svg>\n'
        )


# ---------------------------------------------------------------------------
# GitHub Data Fetcher (GraphQL + Achievements Scrape + Avatar + Fallback)
# ---------------------------------------------------------------------------
def build_sample_data() -> dict[str, Any]:
    """Deterministic, clearly labelled sample fallback data when GITHUB_TOKEN is absent."""
    today = dt.date.today()
    start = today - dt.timedelta(days=364)
    # Align start to Sunday
    start = start - dt.timedelta(days=(start.weekday() + 1) % 7)
    rng = random.Random(27)
    weeks: list[list[dict[str, Any]]] = []
    cur = start
    total_contribs = 0
    while cur <= today:
        col: list[dict[str, Any]] = []
        for _ in range(7):
            if cur > today:
                col.append({"date": cur.isoformat(), "count": 0, "future": True})
            else:
                base = 0 if rng.random() < 0.24 else rng.randint(1, 14)
                if rng.random() < 0.08:
                    base += rng.randint(6, 14)
                total_contribs += base
                col.append({"date": cur.isoformat(), "count": base, "future": False})
            cur += dt.timedelta(days=1)
        weeks.append(col)

    return {
        "is_sample": True,
        "followers": 14,
        "stars": 38,
        "repos": 12,
        "contributed_to": 6,
        "commits": 642,
        "prs": 48,
        "issues": 29,
        "account_years": 3.5,
        "total_contributions": total_contribs,
        "weeks": weeks,
        "languages": [
            {"name": "C#", "bytes": 485000, "color": TANGERINE},
            {"name": "TypeScript", "bytes": 215000, "color": BUTTER},
            {"name": "Python", "bytes": 165000, "color": SAGE},
            {"name": "JavaScript", "bytes": 92000, "color": BLUSH},
            {"name": "SQL", "bytes": 54000, "color": "#C4B5A5"},
        ],
        "achievements": [
            {"name": "Pull Shark", "tier": "x2", "glyph": "shark", "color": TANGERINE},
            {"name": "Quickdraw", "tier": "x1", "glyph": "bolt", "color": BUTTER},
            {"name": "YOLO", "tier": "x1", "glyph": "rocket", "color": BLUSH},
            {"name": "Starstruck", "tier": "x2", "glyph": "star", "color": SAGE},
            {"name": "Arctic Vault", "tier": "x1", "glyph": "crystal", "color": BUTTER},
        ],
    }


def fetch_github_data(username: str) -> dict[str, Any]:
    data = build_sample_data()

    # 1) Try public REST API for basic profile counts (works even without token)
    try:
        req = urllib.request.Request(
            f"https://api.github.com/users/{username}",
            headers={"User-Agent": "profile-card-renderer"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            u = json.loads(resp.read().decode("utf-8"))
            data["followers"] = u.get("followers", data["followers"])
            data["repos"] = u.get("public_repos", data["repos"])
            created = u.get("created_at", "")
            if created:
                c_dt = dt.datetime.fromisoformat(created.replace("Z", "+00:00"))
                yrs = (dt.datetime.now(dt.timezone.utc) - c_dt).days / 365.25
                data["account_years"] = round(max(0.5, yrs), 1)
    except Exception:
        pass

    # 2) GraphQL API with GITHUB_TOKEN
    if GITHUB_TOKEN:
        query = """
        query($login: String!) {
          user(login: $login) {
            followers { totalCount }
            repositories(first: 100, ownerAffiliations: OWNER, isFork: false) {
              totalCount
              nodes {
                stargazerCount
                languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
                  edges { size node { name } }
                }
              }
            }
            repositoriesContributedTo(first: 1, contributionTypes: [COMMIT, PULL_REQUEST, ISSUE]) {
              totalCount
            }
            pullRequests { totalCount }
            issues { totalCount }
            contributionsCollection {
              totalCommitContributions
              restrictedContributionsCount
              contributionCalendar {
                totalContributions
                weeks {
                  contributionDays { date contributionCount }
                }
              }
            }
          }
        }
        """
        try:
            payload = json.dumps({"query": query, "variables": {"login": username}}).encode("utf-8")
            req = urllib.request.Request(
                "https://api.github.com/graphql",
                data=payload,
                headers={
                    "Authorization": f"Bearer {GITHUB_TOKEN}",
                    "Content-Type": "application/json",
                    "User-Agent": "profile-card-renderer",
                },
            )
            with urllib.request.urlopen(req, timeout=12) as resp:
                gql = json.loads(resp.read().decode("utf-8"))
            user = (gql.get("data") or {}).get("user")
            if user:
                data["is_sample"] = False
                data["followers"] = user["followers"]["totalCount"]
                repos_nodes = user["repositories"]["nodes"]
                data["repos"] = user["repositories"]["totalCount"]
                data["stars"] = sum(n["stargazerCount"] for n in repos_nodes)
                data["contributed_to"] = user["repositoriesContributedTo"]["totalCount"]
                data["prs"] = user["pullRequests"]["totalCount"]
                data["issues"] = user["issues"]["totalCount"]
                cc = user["contributionsCollection"]
                data["commits"] = cc["totalCommitContributions"] + cc.get("restrictedContributionsCount", 0)
                cal = cc["contributionCalendar"]
                data["total_contributions"] = cal["totalContributions"]
                weeks = []
                for w in cal["weeks"]:
                    col = []
                    for d in w["contributionDays"]:
                        col.append({"date": d["date"], "count": d["contributionCount"], "future": False})
                    weeks.append(col)
                if weeks:
                    data["weeks"] = weeks
                lang_bytes: dict[str, int] = {}
                for n in repos_nodes:
                    for edge in n["languages"]["edges"]:
                        lname = edge["node"]["name"]
                        lang_bytes[lname] = lang_bytes.get(lname, 0) + edge["size"]
                if lang_bytes:
                    palette = [TANGERINE, BUTTER, SAGE, BLUSH, "#C4B5A5"]
                    top = sorted(lang_bytes.items(), key=lambda kv: kv[1], reverse=True)[:5]
                    data["languages"] = [
                        {"name": k, "bytes": v, "color": palette[i % len(palette)]}
                        for i, (k, v) in enumerate(top)
                    ]
        except Exception:
            pass

    # 3) Scrape achievements from github.com/USERNAME?tab=achievements
    try:
        req = urllib.request.Request(
            f"https://github.com/{username}?tab=achievements",
            headers={"User-Agent": "Mozilla/5.0"},
        )
        with urllib.request.urlopen(req, timeout=8) as resp:
            ach_html = resp.read().decode("utf-8", "ignore")
        names = re.findall(r'alt="Achievement:\s*([^"]+)"', ach_html)
        tiers = re.findall(r'achievement-tier-label[^>]*>\s*([^<\s]+)\s*<', ach_html)
        if names:
            glyph_map = {
                "Pull Shark": ("shark", TANGERINE),
                "Quickdraw": ("bolt", BUTTER),
                "YOLO": ("rocket", BLUSH),
                "Starstruck": ("star", SAGE),
                "Galaxy Brain": ("brain", TANGERINE),
                "Pair Extraordinaire": ("pair", BUTTER),
                "Public Sponsor": ("heart", BLUSH),
            }
            scraped = []
            for idx, nm in enumerate(names[:6]):
                g, col = glyph_map.get(nm, ("star", TANGERINE))
                tr = tiers[idx] if idx < len(tiers) else "x1"
                scraped.append({"name": nm, "tier": tr, "glyph": g, "color": col})
            data["achievements"] = scraped
            data["achievements_sample"] = False
        else:
            data["achievements_sample"] = True
    except Exception:
        data["achievements_sample"] = True

    return data


def fetch_avatar_image(username: str) -> Image.Image:
    """Fetch avatar from avatars.githubusercontent.com or generate a warm placeholder."""
    for url in (
        f"https://avatars.githubusercontent.com/{username}?s=256",
        f"https://github.com/{username}.png?size=256",
    ):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "profile-card-renderer"})
            with urllib.request.urlopen(req, timeout=8) as resp:
                img = Image.open(io.BytesIO(resp.read())).convert("RGB")
                return img.resize((256, 256), Image.Resampling.LANCZOS)
        except Exception:
            continue

    # Fallback gradient avatar
    img = Image.new("RGB", (256, 256), (22, 24, 28))
    draw = ImageDraw.Draw(img)
    for y in range(256):
        c = blend_hex(TANGERINE, BUTTER, y / 255.0)
        draw.line([(0, y), (255, y)], fill=hex_to_rgb(c))
    return img


def compute_streaks(weeks: list[list[dict[str, Any]]]) -> dict[str, Any]:
    days = [d for w in weeks for d in w if not d.get("future")]
    if not days:
        return {
            "total": 0,
            "current": 0,
            "current_range": "—",
            "longest": 0,
            "longest_range": "—",
            "total_range": "—",
        }
    total = sum(d["count"] for d in days)
    total_range = f"{days[0]['date']} → {days[-1]['date']}"

    longest = 0
    longest_start = days[0]["date"]
    longest_end = days[0]["date"]
    cur_len = 0
    cur_start = days[0]["date"]
    for d in days:
        if d["count"] > 0:
            if cur_len == 0:
                cur_start = d["date"]
            cur_len += 1
            if cur_len >= longest:
                longest = cur_len
                longest_start = cur_start
                longest_end = d["date"]
        else:
            cur_len = 0

    # Current streak (allow today to be 0 if yesterday had commits)
    idx = len(days) - 1
    if idx >= 0 and days[idx]["count"] == 0:
        idx -= 1
    current = 0
    c_end = days[idx]["date"] if idx >= 0 else days[-1]["date"]
    c_start = c_end
    while idx >= 0 and days[idx]["count"] > 0:
        c_start = days[idx]["date"]
        current += 1
        idx -= 1

    return {
        "total": total,
        "total_range": total_range,
        "current": current,
        "current_range": f"{c_start} → {c_end}" if current > 0 else "No active streak",
        "longest": longest,
        "longest_range": f"{longest_start} → {longest_end}" if longest > 0 else "—",
    }


def heat_color(count: int, max_count: int) -> str:
    if count <= 0:
        return HEAT_COLORS[0]
    ratio = count / max(1, max_count)
    if ratio < 0.2:
        return HEAT_COLORS[1]
    if ratio < 0.4:
        return HEAT_COLORS[2]
    if ratio < 0.65:
        return HEAT_COLORS[3]
    if ratio < 0.85:
        return HEAT_COLORS[4]
    return HEAT_COLORS[5]


# ---------------------------------------------------------------------------
# Card 1: Header (1280 x 440)
# ---------------------------------------------------------------------------
def render_header(fm: FontManager, icons: dict[str, Any], data: dict[str, Any], avatar: Image.Image) -> str:
    c = CardCanvas(fm, 1280, 440)
    cx, cy = 225.0, 220.0
    avatar_r = 92.0

    # Base64 avatar image
    buf = io.BytesIO()
    avatar.save(buf, format="JPEG", quality=88)
    avatar_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    # Sample ~450 tiles inside circle from 24x24 grid
    grid_n = 24
    small = avatar.resize((grid_n, grid_n), Image.Resampling.BILINEAR)
    tile_sz = (avatar_r * 2) / grid_n
    rng = random.Random(27)
    tiles_svg: list[str] = []
    for gy in range(grid_n):
        for gx in range(grid_n):
            px = (gx + 0.5 - grid_n / 2) * tile_sz
            py = (gy + 0.5 - grid_n / 2) * tile_sz
            if px * px + py * py <= (avatar_r - 1.5) ** 2:
                r, g, b = small.getpixel((gx, gy))
                col = rgb_to_hex(r, g, b)
                ang = rng.uniform(0, 2 * math.pi)
                dist = rng.uniform(60, 145)
                dx = math.cos(ang) * dist
                dy = math.sin(ang) * dist
                rot = rng.randint(-140, 140)
                tx = cx + px - tile_sz / 2
                ty = cy + py - tile_sz / 2
                tiles_svg.append(
                    f'<rect class="av-tile anim-only" x="{tx:.1f}" y="{ty:.1f}" '
                    f'width="{tile_sz + 0.6:.1f}" height="{tile_sz + 0.6:.1f}" rx="1.2" fill="{col}" '
                    f'style="--dx:{dx:.1f}px;--dy:{dy:.1f}px;--r:{rot}deg;'
                    f'transform-origin:{tx + tile_sz/2:.1f}px {ty + tile_sz/2:.1f}px"/>'
                )

    c.defs.extend([
        f'<clipPath id="avClip"><circle cx="{cx}" cy="{cy}" r="{avatar_r}"/></clipPath>',
        f'<linearGradient id="ringGrad" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="50%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="{SAGE}"/></linearGradient>',
        f'<linearGradient id="scanGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        f'<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        f'<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.55"/>'
        f'<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>',
    ])

    c.styles.append(f"""
    @keyframes spinRing {{
      from {{ transform: rotate(0deg); }}
      to {{ transform: rotate(360deg); }}
    }}
    @keyframes avTileLoop {{
      0%, 6% {{ opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.35); }}
      20%, 34% {{ opacity: 1; transform: translate(0px, 0px) rotate(0deg) scale(1); }}
      40%, 82% {{ opacity: 0; transform: translate(0px, 0px) rotate(0deg) scale(1); }}
      94%, 100% {{ opacity: 0; transform: translate(var(--dx), var(--dy)) rotate(var(--r)) scale(0.35); }}
    }}
    @keyframes avPhotoLoop {{
      0%, 28% {{ opacity: 0; }}
      38%, 82% {{ opacity: 1; }}
      92%, 100% {{ opacity: 0; }}
    }}
    @keyframes scanSweep {{
      0%, 40% {{ transform: translateX(-190px); opacity: 0; }}
      46% {{ opacity: 0.9; }}
      58% {{ transform: translateX(190px); opacity: 0; }}
      100% {{ transform: translateX(190px); opacity: 0; }}
    }}
    @keyframes typeRole0 {{ 0%, 22% {{ width: 100%; opacity: 1; }} 24.9%, 100% {{ width: 0%; opacity: 0; }} }}
    @keyframes typeRole1 {{ 0%, 24.9% {{ width: 0%; opacity: 0; }} 25%, 47% {{ width: 100%; opacity: 1; }} 49.9%, 100% {{ width: 0%; opacity: 0; }} }}
    @keyframes typeRole2 {{ 0%, 49.9% {{ width: 0%; opacity: 0; }} 50%, 72% {{ width: 100%; opacity: 1; }} 74.9%, 100% {{ width: 0%; opacity: 0; }} }}
    @keyframes typeRole3 {{ 0%, 74.9% {{ width: 0%; opacity: 0; }} 75%, 97% {{ width: 100%; opacity: 1; }} 99.9%, 100% {{ width: 0%; opacity: 0; }} }}
    @keyframes blinkCur {{ 0%, 49% {{ opacity: 1; }} 50%, 100% {{ opacity: 0; }} }}
    .ring-spin {{ transform-origin: {cx}px {cy}px; animation: spinRing 12s linear infinite; }}
    .av-tile {{ animation: avTileLoop 14s cubic-bezier(.22,.9,.32,1) infinite; }}
    .av-photo {{ animation: avPhotoLoop 14s ease-in-out infinite; }}
    .av-scan {{ animation: scanSweep 14s ease-in-out infinite; }}
    .cur-blink {{ animation: blinkCur 0.9s steps(2, start) infinite; }}
    """)

    # 52 radial bars showing weekly contributions in heat colours
    weeks = data["weeks"][-52:]
    weekly_totals = [sum(d["count"] for d in w) for w in weeks]
    while len(weekly_totals) < 52:
        weekly_totals.insert(0, 0)
    max_wk = max(1, max(weekly_totals))
    bars_svg: list[str] = []
    for i, val in enumerate(weekly_totals):
        ang = -math.pi / 2 + (2 * math.pi * i / 52)
        bar_len = 6 + 22 * (val / max_wk)
        r0 = 114.0
        r1 = r0 + bar_len
        x0, y0 = cx + r0 * math.cos(ang), cy + r0 * math.sin(ang)
        x1, y1 = cx + r1 * math.cos(ang), cy + r1 * math.sin(ang)
        col = heat_color(val, max_wk)
        bars_svg.append(
            f'<line x1="{x0:.1f}" y1="{y0:.1f}" x2="{x1:.1f}" y2="{y1:.1f}" '
            f'stroke="{col}" stroke-width="3.2" stroke-linecap="round"/>'
        )
    c.body.append(f'<g>{"".join(bars_svg)}</g>')

    # Spinning gradient ring
    c.body.append(
        f'<circle class="ring-spin" cx="{cx}" cy="{cy}" r="{avatar_r + 8}" '
        f'fill="none" stroke="url(#ringGrad)" stroke-width="3.5" stroke-dasharray="180 32 90 24"/>'
    )

    # Dashed orbit circle + 8 orbiting tech logos
    orbit_r = 160.0
    c.body.append(
        f'<circle cx="{cx}" cy="{cy}" r="{orbit_r}" fill="none" stroke="{BORDER}" '
        f'stroke-width="1.2" stroke-dasharray="5 7"/>'
    )
    orbit_slugs = ["dotnet", "csharp", "openai", "qdrant", "react", "typescript", "docker", "azure"]
    orbit_items: list[str] = []
    for i, slug in enumerate(orbit_slugs):
        ang = (2 * math.pi * i / len(orbit_slugs))
        ox = cx + orbit_r * math.cos(ang)
        oy = cy + orbit_r * math.sin(ang)
        ic = icons.get(slug, icons["dotnet"])
        col = darken_if_light(ic["hex"], threshold=0.72, factor=0.75)
        orbit_items.append(
            f'<g transform="translate({ox:.1f},{oy:.1f})">'
            f'<g>'
            + (
                f'<animateTransform attributeName="transform" type="rotate" '
                f'from="0" to="-360" dur="28s" repeatCount="indefinite"/>'
                if not STATIC_MODE
                else ""
            )
            + f'<circle r="15" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1.2"/>'
            f'<g transform="translate(-8.5,-8.5) scale(0.71)">'
            f'<path d="{ic["path"]}" fill="{col}"/>'
            f'</g></g></g>'
        )
    orbit_group = (
        f'<g>'
        + (
            f'<animateTransform attributeName="transform" type="rotate" '
            f'from="0 {cx} {cy}" to="360 {cx} {cy}" dur="28s" repeatCount="indefinite"/>'
            if not STATIC_MODE
            else ""
        )
        + "".join(orbit_items)
        + "</g>"
    )
    c.body.append(orbit_group)

    # Avatar mosaic + photo + scan sweep inside clip
    c.body.append(
        f'<g clip-path="url(#avClip)">'
        f'<rect x="{cx - avatar_r}" y="{cy - avatar_r}" width="{avatar_r*2}" height="{avatar_r*2}" fill="{SURFACE}"/>'
        + "".join(tiles_svg)
        + f'<image class="av-photo static-show" x="{cx - avatar_r}" y="{cy - avatar_r}" '
        f'width="{avatar_r*2}" height="{avatar_r*2}" href="data:image/jpeg;base64,{avatar_b64}"/>'
        + f'<rect class="av-scan anim-only" x="{cx - 35}" y="{cy - avatar_r}" width="70" height="{avatar_r*2}" '
        f'fill="url(#scanGrad)" transform="skewX(-18)"/>'
        f'</g>'
    )

    # Status bubble
    st_text = f"● {PROFILE['status']}"
    st_w = fm.measure(st_text, "Fragment Mono", 400, 11.5) + 22
    c.body.append(
        f'<g transform="translate({cx + 36:.1f},{cy + 68:.1f})">'
        f'<rect x="0" y="0" width="{st_w:.1f}" height="24" rx="12" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
        f'<circle cx="12" cy="12" r="3.5" fill="{SAGE}"/>'
        + c.mono(21, 16, PROFILE["status"], size=11.5, fill=TEXT)
        + "</g>"
    )

    # Right side: whoami, name (70px Bricolage 800), cycling roles, metadata, stats
    rx = 445.0
    c.body.append(c.mono(rx, 74, "~/github $ whoami", size=14, fill=TANGERINE))
    c.body.append(c.text(rx, 152, PROFILE["name"], family="Bricolage Grotesque", weight=800, size=70, fill=TEXT))

    # Typewriter cycling 4 roles
    role_y = 196.0
    c.body.append(c.mono(rx, role_y, ">", size=18, fill=TANGERINE))
    for i, role in enumerate(PROFILE["roles"][:4]):
        rw = fm.measure(role, "Fragment Mono", 400, 18) + 6
        if STATIC_MODE:
            if i == 0:
                c.body.append(c.mono(rx + 20, role_y, role, size=18, fill=BUTTER))
                c.body.append(f'<rect x="{rx + 22 + rw:.1f}" y="{role_y - 15:.1f}" width="10" height="19" rx="2" fill="{TANGERINE}"/>')
        else:
            clip_id = f"roleClip{i}"
            c.defs.append(
                f'<clipPath id="{clip_id}"><rect x="{rx + 20}" y="{role_y - 20}" width="0" height="28">'
                f'<animate attributeName="width" values="0;{rw:.1f};{rw:.1f};0;0" '
                f'keyTimes="0;0.12;0.22;0.249;1" begin="{i * 3.5:.1f}s" dur="14s" repeatCount="indefinite"/>'
                f'</rect></clipPath>'
            )
            c.body.append(
                f'<g clip-path="url(#{clip_id})">'
                + c.mono(rx + 20, role_y, role, size=18, fill=BUTTER)
                + "</g>"
            )
    if not STATIC_MODE:
        # Block cursor animated across the 4 role widths so it hugs the active role
        role_widths = [fm.measure(r, "Fragment Mono", 400, 18) for r in PROFILE["roles"][:4]]
        cx_vals = []
        kt_vals = []
        for i, rw_i in enumerate(role_widths):
            t0 = i * 0.25
            t1 = t0 + 0.12
            t2 = t0 + 0.22
            cx_vals.extend([f"{rx + 20:.1f}", f"{rx + 22 + rw_i:.1f}", f"{rx + 22 + rw_i:.1f}"])
            kt_vals.extend([f"{t0:.3f}", f"{t1:.3f}", f"{t2:.3f}"])
        cx_vals.append(f"{rx + 20:.1f}")
        kt_vals.append("1")
        c.body.append(
            f'<rect class="cur-blink anim-only" x="{rx + 20:.1f}" '
            f'y="{role_y - 15:.1f}" width="10" height="19" rx="2" fill="{TANGERINE}">'
            f'<animate attributeName="x" values="{";".join(cx_vals)}" '
            f'keyTimes="{";".join(kt_vals)}" dur="14s" repeatCount="indefinite"/>'
            f'</rect>'
        )

    # Location, College, Learning with small drawn icons
    meta_rows = [
        ("pin", PROFILE["location"], TANGERINE),
        ("cap", PROFILE["college"], BUTTER),
        ("spark", f"Learning: {PROFILE['learning']}", SAGE),
    ]
    for idx, (kind, label, col) in enumerate(meta_rows):
        my = 242.0 + idx * 30.0
        if kind == "pin":
            icon_svg = f'<path d="M8 1.5a4.5 4.5 0 0 0-4.5 4.5c0 3.3 4.5 8.5 4.5 8.5s4.5-5.2 4.5-8.5A4.5 4.5 0 0 0 8 1.5zm0 6a1.5 1.5 0 1 1 0-3 1.5 1.5 0 0 1 0 3z" fill="{col}"/>'
        elif kind == "cap":
            icon_svg = f'<path d="M8 2L1 5.5 8 9l5.5-2.75V11h1.5V5.5L8 2zm-4 6.5v3.2C4 13 5.8 14 8 14s4-1 4-2.3V8.5L8 10.5 4 8.5z" fill="{col}"/>'
        else:
            icon_svg = f'<path d="M8 1l1.8 4.2L14 7l-4.2 1.8L8 13l-1.8-4.2L2 7l4.2-1.8L8 1z" fill="{col}"/>'
        c.body.append(f'<g transform="translate({rx:.1f},{my - 13:.1f})">{icon_svg}</g>')
        c.body.append(c.mono(rx + 24, my, label, size=13.5, fill=TEXT if idx < 2 else MUTED))

    # Bottom stat pills: Followers, Stars, Repos, Yearly Contributions
    stats = [
        ("FOLLOWERS", str(data["followers"]), TANGERINE),
        ("STARS", str(data["stars"]), BUTTER),
        ("REPOS", str(data["repos"]), SAGE),
        ("YEARLY CONTRIBS", str(data["total_contributions"]), BLUSH),
    ]
    sx = rx
    for label, val, col in stats:
        pw = max(145.0, fm.measure(label, "Fragment Mono", 400, 10.5) + 34)
        c.body.append(
            f'<g transform="translate({sx:.1f},334)">'
            f'<rect width="{pw:.1f}" height="64" rx="12" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'<rect x="12" y="12" width="4" height="40" rx="2" fill="{col}"/>'
            + c.mono(24, 28, label, size=10.5, fill=MUTED)
            + c.text(24, 52, val, family="Bricolage Grotesque", weight=700, size=22, fill=TEXT)
            + "</g>"
        )
        sx += pw + 14

    if data.get("is_sample"):
        c.body.append(
            f'<g transform="translate(1152,22)">'
            f'<rect width="104" height="22" rx="11" fill="{SURFACE}" stroke="{BORDER}"/>'
            + c.mono(52, 15, "SAMPLE DATA", size=10, fill=MUTED, anchor="middle")
            + "</g>"
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 2: About as a Chat App (1280 x 560)
# ---------------------------------------------------------------------------
def render_about_chat(fm: FontManager, avatar: Image.Image) -> str:
    c = CardCanvas(fm, 1280, 560)
    buf = io.BytesIO()
    avatar.resize((64, 64), Image.Resampling.LANCZOS).save(buf, format="JPEG", quality=88)
    av_b64 = base64.b64encode(buf.getvalue()).decode("ascii")

    c.defs.append('<clipPath id="miniAv"><circle cx="48" cy="40" r="20"/></clipPath>')

    # Chat header bar
    c.body.append(
        f'<rect x="1" y="1" width="1278" height="78" rx="18" fill="{SURFACE}"/>'
        f'<rect x="1" y="60" width="1278" height="20" fill="{SURFACE}"/>'
        f'<line x1="0" y1="80" x2="1280" y2="80" stroke="{BORDER}" stroke-width="1"/>'
        f'<image clip-path="url(#miniAv)" x="28" y="20" width="40" height="40" href="data:image/jpeg;base64,{av_b64}"/>'
        f'<circle cx="62" cy="54" r="5.5" fill="{SAGE}" stroke="{SURFACE}" stroke-width="2"/>'
        + c.text(84, 38, PROFILE["name"], family="Bricolage Grotesque", weight=700, size=18, fill=TEXT)
        + c.mono(84, 57, "online · usually replies in a commit", size=12, fill=SAGE)
        + c.mono(1248, 46, "chat://about-me", size=12, fill=MUTED, anchor="end")
    )

    messages = [
        ("left", "Hey Pradhumn! What do you actually build?"),
        ("right", "Enterprise .NET backends, multi-tenant ERPs, and production AI/RAG pipelines."),
        ("left", "Favorite stack for shipping fast & reliably?"),
        ("right", "C# + ASP.NET Core, Qdrant vector search, PostgreSQL/MongoDB, and React + TypeScript."),
        ("left", "What's your proudest system so far?"),
        ("right", "GeM Portal Tender Intelligence — automated bid matching & proposal generation with LLMs."),
        ("left", "What are you exploring right now?"),
        ("right", "Rust, multi-agent orchestration, and distributed systems that scale cleanly."),
    ]

    c.styles.append("""
    @keyframes dotBounce {
      0%, 60%, 100% { transform: translateY(0px); opacity: 0.45; }
      30% { transform: translateY(-4px); opacity: 1; }
    }
    .tdot1 { animation: dotBounce 0.9s infinite 0s; }
    .tdot2 { animation: dotBounce 0.9s infinite 0.15s; }
    .tdot3 { animation: dotBounce 0.9s infinite 0.3s; }
    """)

    y = 102.0
    for idx, (side, msg) in enumerate(messages):
        lines = fm.wrap_text(msg, "Bricolage Grotesque", 500, 14.5, 560)
        text_w = max(fm.measure(ln, "Bricolage Grotesque", 500, 14.5) for ln in lines)
        bw = text_w + 34
        bh = 22 + len(lines) * 20
        bx = 34.0 if side == "left" else 1246.0 - bw
        bg_col = "#1D2026" if side == "left" else TANGERINE
        fg_col = TEXT if side == "left" else BG

        # Animation timings on a 22s loop
        t_start = idx * 2.2
        t_pop = t_start + 0.7
        p_s = (t_start / 22.0) * 100
        p_p = (t_pop / 22.0) * 100
        cls_b = f"msg-b-{idx}"
        cls_t = f"msg-t-{idx}"
        if not STATIC_MODE:
            c.styles.append(f"""
            @keyframes popB{idx} {{
              0%, {max(0, p_p - 0.1):.2f}% {{ opacity: 0; transform: translateY(8px) scale(0.96); }}
              {min(99, p_p + 2.5):.2f}%, 92% {{ opacity: 1; transform: translateY(0px) scale(1); }}
              97%, 100% {{ opacity: 0; transform: translateY(0px) scale(1); }}
            }}
            @keyframes typT{idx} {{
              0%, {max(0, p_s - 0.1):.2f}% {{ opacity: 0; }}
              {p_s + 0.3:.2f}%, {max(0, p_p - 0.3):.2f}% {{ opacity: 1; }}
              {p_p:.2f}%, 100% {{ opacity: 0; }}
            }}
            .{cls_b} {{ transform-origin: {bx + (0 if side == 'left' else bw):.1f}px {y + bh/2:.1f}px; animation: popB{idx} 22s ease-out infinite; }}
            .{cls_t} {{ animation: typT{idx} 22s linear infinite; }}
            """)

        # Typing indicator (3 dots)
        tx = bx if side == "left" else 1246.0 - 54
        if not STATIC_MODE:
            c.body.append(
                f'<g class="{cls_t} anim-only" transform="translate({tx:.1f},{y + 6:.1f})">'
                f'<rect width="54" height="28" rx="14" fill="{bg_col}" opacity="0.85"/>'
                f'<circle class="tdot1" cx="17" cy="14" r="3" fill="{fg_col}"/>'
                f'<circle class="tdot2" cx="27" cy="14" r="3" fill="{fg_col}"/>'
                f'<circle class="tdot3" cx="37" cy="14" r="3" fill="{fg_col}"/>'
                f'</g>'
            )

        # Message bubble
        text_elems = "".join(
            c.text(bx + 17, y + 24 + li * 20, ln, family="Bricolage Grotesque", weight=500, size=14.5, fill=fg_col)
            for li, ln in enumerate(lines)
        )
        c.body.append(
            f'<g class="{cls_b} static-show">'
            f'<rect x="{bx:.1f}" y="{y:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="14" fill="{bg_col}"/>'
            f'{text_elems}</g>'
        )
        y += bh + 12

    return c.render()


# ---------------------------------------------------------------------------
# Card 3: Tech Stack — 36 tools on 3 tilted 3D rings (1280 x 520)
# ---------------------------------------------------------------------------
def render_tech_stack(fm: FontManager, icons: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 520)
    c.body.append(c.mono(34, 40, "~/stack $ ls -la --3d-orbit", size=13, fill=TANGERINE))
    c.body.append(c.text(34, 72, "Tech Stack & Ecosystem", family="Bricolage Grotesque", weight=800, size=28, fill=TEXT))
    c.body.append(c.mono(1246, 40, "36 tools · 3 orbital rings", size=12, fill=MUTED, anchor="end"))

    # Glossy cream 3D ball gradients
    c.defs.extend([
        '<radialGradient id="creamBall" cx="35%" cy="30%" r="70%">'
        '<stop offset="0%" stop-color="#FFFFFF"/>'
        '<stop offset="55%" stop-color="#EAE3D8"/>'
        '<stop offset="88%" stop-color="#C8BFB0"/>'
        '<stop offset="100%" stop-color="#B7AD9E"/></radialGradient>',
        '<radialGradient id="ballShadow" cx="50%" cy="50%" r="50%">'
        '<stop offset="0%" stop-color="#000000" stop-opacity="0.45"/>'
        '<stop offset="100%" stop-color="#000000" stop-opacity="0"/></radialGradient>',
    ])

    ring_centers = [(222.0, 298.0), (640.0, 310.0), (1058.0, 298.0)]
    directions = [1, -1, 1]
    rx_orbit, ry_orbit = 164.0, 68.0
    tilt_deg = [-14, 10, -14]

    steps = 24
    dur = 18.0

    for r_idx, ring in enumerate(PROFILE["tech_rings"]):
        rcx, rcy = ring_centers[r_idx]
        d_sign = directions[r_idx]
        tilt = tilt_deg[r_idx]
        title_col = ring["color"]

        c.body.append(c.mono(rcx, 128, ring["title"], size=12.5, fill=title_col, anchor="middle"))

        # Back half arc (top half of ellipse: from -rx to +rx via -ry)
        back_arc = (
            f'<path d="M {-rx_orbit} 0 A {rx_orbit} {ry_orbit} 0 0 1 {rx_orbit} 0" '
            f'fill="none" stroke="{BORDER}" stroke-width="1.5" stroke-dasharray="4 5"/>'
        )
        front_arc = (
            f'<path d="M {rx_orbit} 0 A {rx_orbit} {ry_orbit} 0 0 1 {-rx_orbit} 0" '
            f'fill="none" stroke="{title_col}" stroke-opacity="0.45" stroke-width="1.8"/>'
        )

        back_balls: list[str] = []
        front_balls: list[str] = []

        items = ring["items"][:12]
        n_items = len(items)
        for i, slug in enumerate(items):
            ic = icons.get(slug, icons["dotnet"])
            brand_col = darken_if_light(ic["hex"])
            phase = (2 * math.pi * i) / n_items

            # Build SMIL keyframe tables for back layer (sin < 0) and front layer (sin >= 0)
            trans_vals: list[str] = []
            scale_vals: list[str] = []
            op_back: list[str] = []
            op_front: list[str] = []

            for s in range(steps + 1):
                theta = phase + d_sign * (2 * math.pi * s / steps)
                px = rx_orbit * math.cos(theta)
                py = ry_orbit * math.sin(theta)
                depth = (math.sin(theta) + 1.0) / 2.0  # 0 = back, 1 = front
                sc = 0.68 + 0.44 * depth
                op = 0.48 + 0.52 * depth
                trans_vals.append(f"{px:.1f} {py:.1f}")
                scale_vals.append(f"{sc:.3f}")
                if math.sin(theta) < 0:
                    op_back.append(f"{op:.2f}")
                    op_front.append("0")
                else:
                    op_back.append("0")
                    op_front.append(f"{op:.2f}")

            def make_ball(is_front: bool) -> str:
                if STATIC_MODE:
                    theta = phase
                    if (math.sin(theta) >= 0) != is_front:
                        return ""
                    px = rx_orbit * math.cos(theta)
                    py = ry_orbit * math.sin(theta)
                    depth = (math.sin(theta) + 1.0) / 2.0
                    sc = 0.68 + 0.44 * depth
                    op = 0.48 + 0.52 * depth
                    return (
                        f'<g transform="translate({px:.1f},{py:.1f}) scale({sc:.3f})" opacity="{op:.2f}">'
                        f'<circle cx="0" cy="4" r="22" fill="url(#ballShadow)"/>'
                        f'<circle cx="0" cy="0" r="20" fill="url(#creamBall)" stroke="#D9D0C1" stroke-width="0.8"/>'
                        f'<ellipse cx="-6" cy="-7" rx="6" ry="3.5" fill="#FFFFFF" opacity="0.7" transform="rotate(-25 -6 -7)"/>'
                        f'<g transform="translate(-10,-10) scale(0.833)"><path d="{ic["path"]}" fill="{brand_col}"/></g>'
                        f'</g>'
                    )

                op_list = op_front if is_front else op_back
                return (
                    f'<g>'
                    f'<animateTransform attributeName="transform" type="translate" '
                    f'values="{";".join(trans_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<g>'
                    f'<animateTransform attributeName="transform" type="scale" '
                    f'values="{";".join(scale_vals)}" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<animate attributeName="opacity" values="{";".join(op_list)}" '
                    f'calcMode="discrete" dur="{dur}s" repeatCount="indefinite"/>'
                    f'<circle cx="0" cy="4" r="22" fill="url(#ballShadow)"/>'
                    f'<circle cx="0" cy="0" r="20" fill="url(#creamBall)" stroke="#D9D0C1" stroke-width="0.8"/>'
                    f'<ellipse cx="-6" cy="-7" rx="6" ry="3.5" fill="#FFFFFF" opacity="0.7" transform="rotate(-25 -6 -7)"/>'
                    f'<g transform="translate(-10,-10) scale(0.833)"><path d="{ic["path"]}" fill="{brand_col}"/></g>'
                    f'</g></g>'
                )

            b_svg = make_ball(False)
            f_svg = make_ball(True)
            if b_svg:
                back_balls.append(b_svg)
            if f_svg:
                front_balls.append(f_svg)

        # Center hub label inside ring
        hub = (
            f'<g>'
            f'<ellipse cx="0" cy="0" rx="54" ry="22" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            + c.mono(0, 4, f"{n_items} tools", size=11.5, fill=title_col, anchor="middle")
            + "</g>"
        )

        c.body.append(
            f'<g transform="translate({rcx:.1f},{rcy:.1f}) rotate({tilt})">'
            f'{back_arc}'
            f'<g>{"".join(back_balls)}</g>'
            f'<g transform="rotate({-tilt})">{hub}</g>'
            f'{front_arc}'
            f'<g>{"".join(front_balls)}</g>'
            f'</g>'
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 4a: GitHub Stats — Isometric 3D Bars + Gold 3D Rank Coin (630 x 380)
# ---------------------------------------------------------------------------
def compute_rank(data: dict[str, Any]) -> str:
    score = (
        data["commits"] * 0.5
        + data["prs"] * 4
        + data["issues"] * 2
        + data["stars"] * 5
        + data["followers"] * 3
    )
    if score >= 1200:
        return "S"
    if score >= 800:
        return "A+"
    if score >= 450:
        return "A"
    if score >= 250:
        return "A-"
    if score >= 120:
        return "B+"
    return "B"


def render_github_stats(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 630, 380)
    c.body.append(c.mono(28, 36, "~/stats $ gh api --isometric", size=12, fill=TANGERINE))
    c.body.append(c.text(28, 66, "GitHub Stats", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    c.defs.extend([
        f'<linearGradient id="coinGold" x1="0%" y1="0%" x2="100%" y2="100%">'
        f'<stop offset="0%" stop-color="#FFF2B2"/>'
        f'<stop offset="45%" stop-color="{BUTTER}"/>'
        f'<stop offset="100%" stop-color="#C98A1A"/></linearGradient>',
        f'<linearGradient id="coinRim" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="#E5A93B"/>'
        f'<stop offset="100%" stop-color="#7D5208"/></linearGradient>',
    ])

    metrics = [
        ("Commits", data["commits"], TANGERINE),
        ("PRs", data["prs"], BUTTER),
        ("Issues", data["issues"], SAGE),
        ("Stars", data["stars"], BLUSH),
        ("Contrib", data["contributed_to"], "#E5C09D"),
    ]
    max_log = max(1.0, max(math.log10(v + 1) for _, v, _ in metrics))
    floor_y = 295.0
    max_h = 155.0

    # Isometric floor plate
    c.body.append(
        f'<polygon points="36,298 240,256 420,298 216,340" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
    )

    c.styles.append("""
    @keyframes coinFlip {
      0%, 70% { transform: scaleX(1); }
      82% { transform: scaleX(0.08); }
      94%, 100% { transform: scaleX(1); }
    }
    .coin-flip { transform-origin: 515px 195px; animation: coinFlip 6s ease-in-out infinite; }
    """)

    for idx, (label, val, col) in enumerate(metrics):
        bx = 64.0 + idx * 70.0
        h = 22.0 + (math.log10(val + 1) / max_log) * max_h
        w_iso = 22.0
        d_iso = 11.0
        top_col = blend_hex(col, "#FFFFFF", 0.25)
        side_col = blend_hex(col, "#000000", 0.32)

        def bar_polys(bh: float) -> tuple[str, str, str]:
            y_top = floor_y - bh
            front = f"{bx},{y_top} {bx+w_iso},{y_top+d_iso*0.5} {bx+w_iso},{floor_y+d_iso*0.5} {bx},{floor_y}"
            right = f"{bx+w_iso},{y_top+d_iso*0.5} {bx+w_iso*2},{y_top} {bx+w_iso*2},{floor_y} {bx+w_iso},{floor_y+d_iso*0.5}"
            top = f"{bx},{y_top} {bx+w_iso},{y_top-d_iso*0.5} {bx+w_iso*2},{y_top} {bx+w_iso},{y_top+d_iso*0.5}"
            return front, right, top

        f_pts, r_pts, t_pts = bar_polys(h)
        f0, r0, t0 = bar_polys(4.0)

        if STATIC_MODE:
            c.body.append(
                f'<polygon points="{f_pts}" fill="{col}"/>'
                f'<polygon points="{r_pts}" fill="{side_col}"/>'
                f'<polygon points="{t_pts}" fill="{top_col}"/>'
            )
        else:
            dur = 1.1 + idx * 0.12
            c.body.append(
                f'<polygon points="{f_pts}" fill="{col}">'
                f'<animate attributeName="points" from="{f0}" to="{f_pts}" dur="{dur:.2f}s" fill="freeze"/></polygon>'
                f'<polygon points="{r_pts}" fill="{side_col}">'
                f'<animate attributeName="points" from="{r0}" to="{r_pts}" dur="{dur:.2f}s" fill="freeze"/></polygon>'
                f'<polygon points="{t_pts}" fill="{top_col}">'
                f'<animate attributeName="points" from="{t0}" to="{t_pts}" dur="{dur:.2f}s" fill="freeze"/></polygon>'
            )

        c.body.append(c.text(bx + w_iso, floor_y - h - 12, str(val), family="Bricolage Grotesque", weight=700, size=14, fill=TEXT, anchor="middle"))
        c.body.append(c.mono(bx + w_iso, floor_y + 28, label, size=11, fill=MUTED, anchor="middle"))

    # Gold 3D Rank Coin on the right
    rank = compute_rank(data)
    cx, cy = 515.0, 195.0
    c.body.append(
        f'<g class="coin-flip">'
        f'<ellipse cx="{cx}" cy="{cy + 7}" rx="54" ry="54" fill="url(#coinRim)"/>'
        f'<circle cx="{cx}" cy="{cy}" r="54" fill="url(#coinGold)" stroke="#FFF6CC" stroke-width="1.5"/>'
        f'<circle cx="{cx}" cy="{cy}" r="45" fill="none" stroke="#8C5D0C" stroke-width="1.5" stroke-dasharray="3 3"/>'
        + c.text(cx, cy + 16, rank, family="Bricolage Grotesque", weight=800, size=46, fill=BG, anchor="middle")
        + "</g>"
    )
    c.body.append(c.mono(cx, 276, "DEV RANK", size=11, fill=BUTTER, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 4b: Most Used Languages — Tilted 3D Donut (630 x 380)
# ---------------------------------------------------------------------------
def render_top_languages(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 630, 380)
    c.body.append(c.mono(28, 36, "~/langs $ cloc --3d-donut", size=12, fill=BUTTER))
    c.body.append(c.text(28, 66, "Most Used Languages", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    langs = data["languages"][:5]
    total_b = max(1, sum(l["bytes"] for l in langs))
    cx, cy = 195.0, 210.0
    rx_o, ry_o = 118.0, 74.0
    rx_i, ry_i = 58.0, 36.0
    depth = 20.0

    c.styles.append("""
    @keyframes topLift {
      0%, 20% { transform: translateY(0px); }
      45%, 70% { transform: translateY(-10px); }
      90%, 100% { transform: translateY(0px); }
    }
    .top-slice { animation: topLift 5s ease-in-out infinite; }
    """)

    start_a = -math.pi / 2
    for idx, l in enumerate(langs):
        frac = l["bytes"] / total_b
        end_a = start_a + frac * 2 * math.pi
        large = 1 if (end_a - start_a) > math.pi else 0
        col = l["color"]
        wall_col = blend_hex(col, "#000000", 0.38)

        x0_o, y0_o = cx + rx_o * math.cos(start_a), cy + ry_o * math.sin(start_a)
        x1_o, y1_o = cx + rx_o * math.cos(end_a), cy + ry_o * math.sin(end_a)
        x0_i, y0_i = cx + rx_i * math.cos(start_a), cy + ry_i * math.sin(start_a)
        x1_i, y1_i = cx + rx_i * math.cos(end_a), cy + ry_i * math.sin(end_a)

        top_path = (
            f"M {x0_o:.1f} {y0_o:.1f} A {rx_o} {ry_o} 0 {large} 1 {x1_o:.1f} {y1_o:.1f} "
            f"L {x1_i:.1f} {y1_i:.1f} A {rx_i} {ry_i} 0 {large} 0 {x0_i:.1f} {y0_i:.1f} Z"
        )
        # Only extrude outer wall on the front-facing half (angle in [0, pi], i.e. sin >= 0)
        wall_svg = ""
        fa0 = max(start_a, 0.0)
        fa1 = min(end_a, math.pi)
        if fa1 > fa0:
            wx0, wy0 = cx + rx_o * math.cos(fa0), cy + ry_o * math.sin(fa0)
            wx1, wy1 = cx + rx_o * math.cos(fa1), cy + ry_o * math.sin(fa1)
            w_large = 1 if (fa1 - fa0) > math.pi else 0
            wall_path = (
                f"M {wx0:.1f} {wy0:.1f} A {rx_o} {ry_o} 0 {w_large} 1 {wx1:.1f} {wy1:.1f} "
                f"L {wx1:.1f} {wy1 + depth:.1f} A {rx_o} {ry_o} 0 {w_large} 0 {wx0:.1f} {wy0 + depth:.1f} Z"
            )
            wall_svg = f'<path d="{wall_path}" fill="{wall_col}"/>'
        cls = "top-slice" if idx == 0 else ""
        drop_anim = ""
        if not STATIC_MODE:
            drop_anim = (
                f'<animateTransform attributeName="transform" type="translate" '
                f'from="0 -28" to="0 0" dur="0.7s" begin="{idx * 0.12:.2f}s" fill="freeze"/>'
                f'<animate attributeName="opacity" from="0" to="1" dur="0.5s" begin="{idx * 0.12:.2f}s" fill="freeze"/>'
            )
        c.body.append(
            f'<g class="{cls}">{drop_anim}'
            f'{wall_svg}'
            f'<path d="{top_path}" fill="{col}" stroke="{BG}" stroke-width="1.2"/>'
            f'</g>'
        )
        start_a = end_a

    # Legend on the right
    lx = 365.0
    for idx, l in enumerate(langs):
        ly = 128.0 + idx * 44.0
        pct = l["bytes"] * 100.0 / total_b
        c.body.append(
            f'<g transform="translate({lx},{ly})">'
            f'<rect width="236" height="34" rx="10" fill="{SURFACE}" stroke="{BORDER}" stroke-width="1"/>'
            f'<circle cx="16" cy="17" r="5.5" fill="{l["color"]}"/>'
            + c.text(30, 22, l["name"], family="Bricolage Grotesque", weight=700, size=14, fill=TEXT)
            + c.mono(222, 21, f"{pct:.1f}%", size=12, fill=l["color"], anchor="end")
            + "</g>"
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 5: Streak Card (1280 x 240)
# ---------------------------------------------------------------------------
def render_streak(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 240)
    st = compute_streaks(data["weeks"])

    c.styles.append("""
    @keyframes flameFlicker {
      0%, 100% { transform: scale(1) rotate(-2deg); }
      50% { transform: scale(1.1) rotate(3deg); }
    }
    @keyframes ringPulse {
      0%, 100% { stroke-dashoffset: 48; }
      50% { stroke-dashoffset: 18; }
    }
    .flame-anim { transform-origin: 640px 58px; animation: flameFlicker 1.4s ease-in-out infinite; }
    .streak-ring { animation: ringPulse 3.5s ease-in-out infinite; }
    """)

    # Dividers
    c.body.append(
        f'<line x1="426" y1="36" x2="426" y2="204" stroke="{BORDER}" stroke-width="1"/>'
        f'<line x1="854" y1="36" x2="854" y2="204" stroke="{BORDER}" stroke-width="1"/>'
    )

    # Col 1: Total Contributions
    c.body.append(c.mono(213, 52, "TOTAL CONTRIBUTIONS", size=12, fill=MUTED, anchor="middle"))
    c.body.append(c.text(213, 126, f"{st['total']:,}", family="Bricolage Grotesque", weight=800, size=54, fill=TEXT, anchor="middle"))
    c.body.append(c.mono(213, 174, st["total_range"], size=11.5, fill=SAGE, anchor="middle"))

    # Col 2: Current Streak with animated flame & progress ring
    c.body.append(
        f'<circle cx="640" cy="108" r="58" fill="none" stroke="{BORDER}" stroke-width="5"/>'
        f'<circle class="streak-ring" cx="640" cy="108" r="58" fill="none" stroke="{TANGERINE}" '
        f'stroke-width="5" stroke-linecap="round" stroke-dasharray="364" stroke-dashoffset="36" '
        f'transform="rotate(-90 640 108)"/>'
        f'<g class="flame-anim">'
        f'<path d="M640 38c3 7 10 11 10 19a10 10 0 1 1-20 0c0-6 4-11 7-15 0 4 2 6 3 6 0-4 0-7 0-10z" fill="{TANGERINE}"/>'
        f'<path d="M640 48c2 4 5 6 5 10a5 5 0 1 1-10 0c0-3 2-6 5-10z" fill="{BUTTER}"/>'
        f'</g>'
    )
    c.body.append(c.text(640, 125, str(st["current"]), family="Bricolage Grotesque", weight=800, size=46, fill=TEXT, anchor="middle"))
    c.body.append(c.mono(640, 186, "CURRENT STREAK", size=12, fill=TANGERINE, anchor="middle"))
    c.body.append(c.mono(640, 208, st["current_range"], size=11, fill=MUTED, anchor="middle"))

    # Col 3: Longest Streak
    c.body.append(c.mono(1067, 52, "LONGEST STREAK", size=12, fill=MUTED, anchor="middle"))
    c.body.append(c.text(1067, 126, str(st["longest"]), family="Bricolage Grotesque", weight=800, size=54, fill=BUTTER, anchor="middle"))
    c.body.append(c.mono(1067, 174, st["longest_range"], size=11.5, fill=MUTED, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 6: Contribution Tetris (1280 x 360)
# ---------------------------------------------------------------------------
def render_contribution_tetris(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 360)
    c.body.append(c.mono(34, 36, "~/activity $ tetris --year", size=12, fill=TANGERINE))
    c.body.append(c.text(34, 66, "Contribution Tetris", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    weeks = data["weeks"][-53:]
    all_counts = [d["count"] for w in weeks for d in w if not d.get("future")]
    max_c = max(1, max(all_counts) if all_counts else 1)

    # Find busiest day and today
    busiest = (0, 0, 0, "")
    today_pos = (len(weeks) - 1, 0)
    for wi, w in enumerate(weeks):
        for di, d in enumerate(w):
            if not d.get("future"):
                today_pos = (wi, di)
                if d["count"] > busiest[2]:
                    busiest = (wi, di, d["count"], d["date"])

    gx0, gy0 = 90.0, 122.0
    cell = 18.0
    gap = 4.0
    step = cell + gap

    # Weekday labels
    for di, lbl in [(1, "Mon"), (3, "Wed"), (5, "Fri")]:
        c.body.append(c.mono(56, gy0 + di * step + 13, lbl, size=11, fill=MUTED))

    # Month labels (minimum 3-column gap so adjacent partial months never collide)
    last_m = ""
    last_m_wi = -10
    for wi, w in enumerate(weeks):
        if w:
            m = dt.date.fromisoformat(w[0]["date"]).strftime("%b")
            if m != last_m and (wi - last_m_wi) >= 3:
                c.body.append(c.mono(gx0 + wi * step, gy0 - 12, m, size=11, fill=MUTED))
                last_m = m
                last_m_wi = wi

    c.defs.extend([
        '<linearGradient id="tetrisSweep" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.35"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>',
    ])

    c.styles.append("""
    @keyframes todayPulse {
      0%, 100% { stroke-opacity: 1; stroke-width: 2; }
      50% { stroke-opacity: 0.35; stroke-width: 3.5; }
    }
    @keyframes sweepX {
      0%, 50% { transform: translateX(-160px); }
      78%, 100% { transform: translateX(1280px); }
    }
    .today-pulse { animation: todayPulse 1.8s ease-in-out infinite; }
    .sweep-rect { animation: sweepX 16s linear infinite; }
    """)

    # Build grid cells + mask for light sweep
    cells_svg: list[str] = []
    mask_cells: list[str] = []
    loop_dur = 16.0
    for wi, w in enumerate(weeks):
        col_delay = (wi / max(1, len(weeks))) * 7.5
        p_start = (col_delay / loop_dur) * 100
        p_land = min(56.0, p_start + 5.0)
        p_bounce = min(58.0, p_land + 2.0)
        cls = f"tcol-{wi}"
        if not STATIC_MODE:
            c.styles.append(f"""
            @keyframes dropCol{wi} {{
              0%, {max(0, p_start - 0.1):.2f}% {{ opacity: 0; transform: translateY(-48px) scale(0.9); }}
              {p_land:.2f}% {{ opacity: 1; transform: translateY(3px) scale(1); }}
              {p_bounce:.2f}%, 82% {{ opacity: 1; transform: translateY(0px) scale(1); }}
              90% {{ opacity: 1; transform: scale(1.25); }}
              96%, 100% {{ opacity: 0; transform: scale(0.1); }}
            }}
            .{cls} {{ animation: dropCol{wi} {loop_dur}s cubic-bezier(.22,.8,.36,1) infinite; }}
            """)

        col_rects: list[str] = []
        for di, d in enumerate(w):
            if d.get("future"):
                continue
            cx = gx0 + wi * step
            cy = gy0 + di * step
            col = heat_color(d["count"], max_c)
            is_today = (wi, di) == today_pos
            extra = f' class="today-pulse" stroke="{BUTTER}"' if is_today else ""
            col_rects.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="4" fill="{col}"{extra}/>')
            mask_cells.append(f'<rect x="{cx:.1f}" y="{cy:.1f}" width="{cell}" height="{cell}" rx="4" fill="#FFFFFF"/>')
        cells_svg.append(f'<g class="{cls} static-show">{"".join(col_rects)}</g>')

    c.defs.append(f'<mask id="tetrisMask">{"".join(mask_cells)}</mask>')
    c.body.append(f'<g>{"".join(cells_svg)}</g>')
    if not STATIC_MODE:
        c.body.append(
            f'<g mask="url(#tetrisMask)">'
            f'<rect class="sweep-rect anim-only" x="0" y="{gy0 - 10}" width="140" height="190" fill="url(#tetrisSweep)" transform="skewX(-20)"/>'
            f'</g>'
        )

    # Gantry crane riding rail above grid in sync
    rail_y = 86.0
    c.body.append(
        f'<line x1="{gx0 - 10}" y1="{rail_y}" x2="{gx0 + len(weeks) * step}" y2="{rail_y}" '
        f'stroke="{BORDER}" stroke-width="3" stroke-linecap="round"/>'
    )
    crane_x_end = gx0 + (len(weeks) - 1) * step
    if STATIC_MODE:
        crane_svg = (
            f'<g transform="translate({(crane_x_end - gx0) * 0.65:.1f},0)">'
            f'<rect x="{gx0 - 4}" y="{rail_y - 8}" width="26" height="12" rx="3" fill="{BUTTER}"/>'
            f'<line x1="{gx0 + 9}" y1="{rail_y + 4}" x2="{gx0 + 9}" y2="{rail_y + 20}" stroke="{MUTED}" stroke-width="2"/>'
            f'<path d="M{gx0 + 2} {rail_y + 20} L{gx0 + 16} {rail_y + 20} L{gx0 + 19} {rail_y + 27} M{gx0 + 2} {rail_y + 20} L{gx0 - 1} {rail_y + 27}" '
            f'fill="none" stroke="{BUTTER}" stroke-width="2" stroke-linecap="round"/>'
            f'<rect x="{gx0 + 2}" y="{rail_y + 21}" width="14" height="10" rx="2" fill="{TANGERINE}"/>'
            f'</g>'
        )
    else:
        crane_svg = (
            f'<g>'
            f'<animateTransform attributeName="transform" type="translate" '
            f'values="0 0;{crane_x_end - gx0:.1f} 0;{crane_x_end - gx0:.1f} 0;0 0" '
            f'keyTimes="0;0.48;0.82;1" dur="{loop_dur}s" repeatCount="indefinite"/>'
            f'<rect x="{gx0 - 4}" y="{rail_y - 8}" width="26" height="12" rx="3" fill="{BUTTER}"/>'
            f'<line x1="{gx0 + 9}" y1="{rail_y + 4}" x2="{gx0 + 9}" y2="{rail_y + 20}" stroke="{MUTED}" stroke-width="2"/>'
            f'<path d="M{gx0 + 2} {rail_y + 20} L{gx0 + 16} {rail_y + 20} L{gx0 + 19} {rail_y + 27} M{gx0 + 2} {rail_y + 20} L{gx0 - 1} {rail_y + 27}" '
            f'fill="none" stroke="{BUTTER}" stroke-width="2" stroke-linecap="round"/>'
            f'<rect x="{gx0 + 2}" y="{rail_y + 21}" width="14" height="10" rx="2" fill="{TANGERINE}"/>'
            f'</g>'
        )
    c.body.append(crane_svg)

    # Busiest day tooltip
    bw_i, bd_i, b_cnt, b_date = busiest
    btx = min(1110.0, max(120.0, gx0 + bw_i * step))
    bty = gy0 + bd_i * step - 34
    tip_txt = f"Peak: {b_cnt} on {b_date}"
    tw = fm.measure(tip_txt, "Fragment Mono", 400, 11) + 18
    c.body.append(
        f'<g transform="translate({btx - tw/2:.1f},{bty:.1f})">'
        f'<rect width="{tw:.1f}" height="24" rx="6" fill="{SURFACE}" stroke="{TANGERINE}" stroke-width="1"/>'
        + c.mono(tw / 2, 16, tip_txt, size=11, fill=TEXT, anchor="middle")
        + "</g>"
    )

    # Less-to-More legend
    lx = 1040.0
    c.body.append(c.mono(lx, 326, "Less", size=11, fill=MUTED))
    for i, hc in enumerate(HEAT_COLORS):
        c.body.append(f'<rect x="{lx + 38 + i * 20}" y="314" width="14" height="14" rx="3" fill="{hc}"/>')
    c.body.append(c.mono(lx + 166, 326, "More", size=11, fill=MUTED))

    return c.render()


# ---------------------------------------------------------------------------
# Card 7: Contribution Activity — 3D Extruded Ribbon (1280 x 360)
# ---------------------------------------------------------------------------
def render_activity_ribbon(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 360)
    c.body.append(c.mono(34, 36, "~/pulse $ git log --60d --ribbon", size=12, fill=BUTTER))
    c.body.append(c.text(34, 66, "Contribution Activity (60 Days)", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    days = [d for w in data["weeks"] for d in w if not d.get("future")][-60:]
    while len(days) < 60:
        days.insert(0, {"date": "", "count": 0})
    max_c = max(1, max(d["count"] for d in days))

    c.defs.append(
        f'<linearGradient id="ribbonFront" x1="0%" y1="0%" x2="0%" y2="100%">'
        f'<stop offset="0%" stop-color="{TANGERINE}"/>'
        f'<stop offset="100%" stop-color="#3A1D0D"/></linearGradient>'
    )

    # Isometric floor grid
    x_start, x_end = 80.0, 1180.0
    base_y = 296.0
    dx_depth, dy_depth = 34.0, -24.0
    for gy in range(5):
        t = gy / 4.0
        ox, oy = dx_depth * t, dy_depth * t
        c.body.append(
            f'<line x1="{x_start + ox:.1f}" y1="{base_y + oy:.1f}" '
            f'x2="{x_end + ox:.1f}" y2="{base_y + oy:.1f}" stroke="{BORDER}" stroke-width="1"/>'
        )

    pts_front: list[tuple[float, float]] = []
    pts_back: list[tuple[float, float]] = []
    peak_i = 0
    for i, d in enumerate(days):
        px = x_start + (i / 59.0) * (x_end - x_start)
        h = 10.0 + (d["count"] / max_c) * 140.0
        py = base_y - h
        pts_front.append((px, py))
        pts_back.append((px + dx_depth, py + dy_depth))
        if d["count"] >= days[peak_i]["count"]:
            peak_i = i

    # Front extruded face
    front_poly = (
        f"{x_start},{base_y} "
        + " ".join(f"{x:.1f},{y:.1f}" for x, y in pts_front)
        + f" {x_end},{base_y}"
    )
    c.body.append(f'<polygon points="{front_poly}" fill="url(#ribbonFront)" opacity="0.92"/>')

    # Roof quads shaded butter to tangerine by height
    for i in range(len(pts_front) - 1):
        x0, y0 = pts_front[i]
        x1, y1 = pts_front[i + 1]
        bx0, by0 = pts_back[i]
        bx1, by1 = pts_back[i + 1]
        avg_h = (base_y - (y0 + y1) / 2.0) / 150.0
        col = blend_hex(TANGERINE, BUTTER, min(1.0, max(0.0, avg_h)))
        c.body.append(
            f'<polygon points="{x0:.1f},{y0:.1f} {x1:.1f},{y1:.1f} {bx1:.1f},{by1:.1f} {bx0:.1f},{by0:.1f}" '
            f'fill="{col}" stroke="{BG}" stroke-opacity="0.25" stroke-width="0.6"/>'
        )

    # Ridge path + dot riding via animateMotion
    ridge_d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts_front)
    c.body.append(f'<path d="{ridge_d}" fill="none" stroke="{BUTTER}" stroke-width="2.2"/>')
    if not STATIC_MODE:
        c.body.append(
            f'<circle r="6" fill="#FFFFFF" stroke="{TANGERINE}" stroke-width="3">'
            f'<animateMotion path="{ridge_d}" dur="6s" repeatCount="indefinite"/></circle>'
        )

    # Peak tag
    px_p, py_p = pts_front[peak_i]
    peak_txt = f"Peak: {days[peak_i]['count']} ({days[peak_i]['date']})"
    pw = fm.measure(peak_txt, "Fragment Mono", 400, 11) + 18
    tx = min(1120.0, max(60.0, px_p - pw / 2))
    c.body.append(
        f'<g transform="translate({tx:.1f},{py_p - 46:.1f})">'
        f'<rect width="{pw:.1f}" height="24" rx="6" fill="{SURFACE}" stroke="{BUTTER}" stroke-width="1"/>'
        + c.mono(pw / 2, 16, peak_txt, size=11, fill=BUTTER, anchor="middle")
        + "</g>"
    )

    c.body.append(c.mono(x_start, 326, days[0]["date"], size=11, fill=MUTED))
    c.body.append(c.mono(x_end, 326, days[-1]["date"], size=11, fill=MUTED, anchor="end"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 8: Trophy Cabinet — 7 Auto-Ranked 3D Metal Trophies (1280 x 320)
# ---------------------------------------------------------------------------
def render_trophies(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 320)
    c.body.append(c.mono(34, 36, "~/trophies $ rank --thresholds", size=12, fill=TANGERINE))
    c.body.append(c.text(34, 66, "Trophy Cabinet", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))

    slide_anim = (
        '<animate attributeName="x1" values="-60%;40%;-60%" dur="5s" repeatCount="indefinite"/>'
        '<animate attributeName="x2" values="40%;140%;40%" dur="5s" repeatCount="indefinite"/>'
        if not STATIC_MODE
        else ""
    )
    c.defs.extend([
        f'<linearGradient id="metalGold" x1="0%" y1="0%" x2="100%" y2="0%">{slide_anim}'
        '<stop offset="0%" stop-color="#9A6B12"/><stop offset="35%" stop-color="#FFE58F"/>'
        '<stop offset="65%" stop-color="#FFD45C"/><stop offset="100%" stop-color="#8A5E0E"/></linearGradient>',
        f'<linearGradient id="metalSilver" x1="0%" y1="0%" x2="100%" y2="0%">{slide_anim}'
        '<stop offset="0%" stop-color="#6B7280"/><stop offset="35%" stop-color="#F3F4F6"/>'
        '<stop offset="65%" stop-color="#D1D5DB"/><stop offset="100%" stop-color="#4B5563"/></linearGradient>',
        f'<linearGradient id="metalBronze" x1="0%" y1="0%" x2="100%" y2="0%">{slide_anim}'
        '<stop offset="0%" stop-color="#7C3F1D"/><stop offset="35%" stop-color="#F6AD7B"/>'
        '<stop offset="65%" stop-color="#D97742"/><stop offset="100%" stop-color="#6A3316"/></linearGradient>',
        '<linearGradient id="spotBeam" x1="0%" y1="0%" x2="0%" y2="100%">'
        '<stop offset="0%" stop-color="#FFD45C" stop-opacity="0.16"/>'
        '<stop offset="100%" stop-color="#FFD45C" stop-opacity="0"/></linearGradient>',
    ])

    c.styles.append("""
    @keyframes floatTrophy {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-6px); }
    }
    .trophy-float { animation: floatTrophy 3.4s ease-in-out infinite; }
    """)

    specs = [
        ("Commits", data["commits"], [100, 350, 700]),
        ("Stars", data["stars"], [5, 25, 100]),
        ("PRs", data["prs"], [10, 30, 80]),
        ("Repos", data["repos"], [5, 15, 35]),
        ("Followers", data["followers"], [5, 25, 100]),
        ("Issues", data["issues"], [5, 20, 60]),
        ("Years", data["account_years"], [1, 3, 5]),
    ]

    for i, (name, val, (t_b, t_s, t_g)) in enumerate(specs):
        cx = 112.0 + i * 176.0
        if val >= t_g:
            tier, grad, rank_lbl, pct = "GOLD", "metalGold", "S", 1.0
        elif val >= t_s:
            tier, grad, rank_lbl, pct = "SILVER", "metalSilver", "A", min(0.95, val / t_g)
        else:
            tier, grad, rank_lbl, pct = "BRONZE", "metalBronze", "B", min(0.85, max(0.18, val / max(1, t_s)))

        # Spotlight beam
        c.body.append(f'<polygon points="{cx - 18},88 {cx + 18},88 {cx + 48},242 {cx - 48},242" fill="url(#spotBeam)"/>')

        # 3D Pedestal
        c.body.append(
            f'<ellipse cx="{cx}" cy="244" rx="44" ry="10" fill="#2A2D34" stroke="{BORDER}"/>'
            f'<rect x="{cx - 44}" y="244" width="88" height="14" fill="{SURFACE}"/>'
            f'<ellipse cx="{cx}" cy="258" rx="44" ry="10" fill="{SURFACE}" stroke="{BORDER}"/>'
        )

        # Floating 3D Trophy Cup
        delay = f"animation-delay:{i * 0.25:.2f}s"
        c.body.append(
            f'<g class="trophy-float" style="{delay}">'
            f'<path d="M{cx - 24} 124 H{cx + 24} L{cx + 18} 172 Q{cx} 190 {cx - 18} 172 Z" fill="url(#{grad})"/>'
            f'<path d="M{cx - 24} 132 C{cx - 38} 132 {cx - 38} 156 {cx - 20} 158" fill="none" stroke="url(#{grad})" stroke-width="4"/>'
            f'<path d="M{cx + 24} 132 C{cx + 38} 132 {cx + 38} 156 {cx + 20} 158" fill="none" stroke="url(#{grad})" stroke-width="4"/>'
            f'<rect x="{cx - 6}" y="182" width="12" height="22" fill="url(#{grad})"/>'
            f'<rect x="{cx - 20}" y="204" width="40" height="8" rx="3" fill="url(#{grad})"/>'
            + c.text(cx, 160, rank_lbl, family="Bricolage Grotesque", weight=800, size=22, fill=BG, anchor="middle")
            + "</g>"
        )

        # Label + value + progress bar
        c.body.append(c.text(cx, 282, f"{name} · {val}", family="Bricolage Grotesque", weight=700, size=13, fill=TEXT, anchor="middle"))
        c.body.append(
            f'<rect x="{cx - 46}" y="292" width="92" height="6" rx="3" fill="{SURFACE}" stroke="{BORDER}" stroke-width="0.6"/>'
            f'<rect x="{cx - 46}" y="292" width="{92 * pct:.1f}" height="6" rx="3" fill="{BUTTER if tier == "GOLD" else (SAGE if tier == "SILVER" else TANGERINE)}"/>'
        )

    return c.render()


# ---------------------------------------------------------------------------
# Card 9: GitHub Achievements — Hexagon Badges (1280 x 280)
# ---------------------------------------------------------------------------
def render_achievements(fm: FontManager, data: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 280)
    c.body.append(c.mono(34, 36, "~/achievements $ gh badges --hex", size=12, fill=SAGE))
    c.body.append(c.text(34, 66, "GitHub Achievements", family="Bricolage Grotesque", weight=800, size=26, fill=TEXT))
    if data.get("achievements_sample"):
        c.body.append(c.mono(1246, 36, "PREVIEW / SAMPLE", size=11, fill=MUTED, anchor="end"))

    c.styles.append("""
    @keyframes hexFlip {
      0%, 72% { transform: scaleX(1); }
      84% { transform: scaleX(0.08); }
      96%, 100% { transform: scaleX(1); }
    }
    .hex-badge { animation: hexFlip 7s ease-in-out infinite; }
    """)

    ach = data["achievements"][:5]
    start_x = 640.0 - ((len(ach) - 1) * 230.0) / 2.0
    for i, item in enumerate(ach):
        cx = start_x + i * 230.0
        cy = 158.0
        col = item["color"]
        r = 56.0
        pts = " ".join(
            f"{cx + r * math.cos(math.radians(60 * k - 30)):.1f},{cy + r * math.sin(math.radians(60 * k - 30)):.1f}"
            for k in range(6)
        )
        pts_in = " ".join(
            f"{cx + (r - 7) * math.cos(math.radians(60 * k - 30)):.1f},{cy + (r - 7) * math.sin(math.radians(60 * k - 30)):.1f}"
            for k in range(6)
        )

        # Original drawn glyphs
        g = item["glyph"]
        if g == "bolt":
            glyph = f'<path d="M{cx + 4} {cy - 22} L{cx - 12} {cy + 2} H{cx} L{cx - 4} {cy + 22} L{cx + 14} {cy - 4} H{cx + 1} Z" fill="{col}"/>'
        elif g == "rocket":
            glyph = f'<path d="M{cx} {cy - 22} C{cx + 12} {cy - 10} {cx + 12} {cy + 6} {cx} {cy + 16} C{cx - 12} {cy + 6} {cx - 12} {cy - 10} {cx} {cy - 22} Z" fill="{col}"/><circle cx="{cx}" cy="{cy - 4}" r="4.5" fill="{BG}"/>'
        elif g == "shark":
            glyph = f'<path d="M{cx - 18} {cy + 10} Q{cx - 4} {cy - 20} {cx + 16} {cy - 16} Q{cx + 6} {cy + 2} {cx + 18} {cy + 10} Z" fill="{col}"/>'
        elif g == "crystal":
            glyph = f'<polygon points="{cx},{cy - 22} {cx + 16},{cy} {cx},{cy + 22} {cx - 16},{cy}" fill="{col}"/>'
        else:
            glyph = f'<path d="M{cx} {cy - 20} L{cx + 6} {cy - 6} L{cx + 21} {cy - 4} L{cx + 10} {cy + 6} L{cx + 13} {cy + 20} L{cx} {cy + 13} L{cx - 13} {cy + 20} L{cx - 10} {cy + 6} L{cx - 21} {cy - 4} L{cx - 6} {cy - 6} Z" fill="{col}"/>'

        c.body.append(
            f'<g class="hex-badge" style="transform-origin:{cx}px {cy}px;animation-delay:{i * 0.9:.1f}s">'
            f'<polygon points="{pts}" fill="{SURFACE}" stroke="{col}" stroke-width="2.2"/>'
            f'<polygon points="{pts_in}" fill="none" stroke="{BORDER}" stroke-width="1"/>'
            f'{glyph}'
            f'<rect x="{cx + 22}" y="{cy + 26}" width="32" height="20" rx="10" fill="{col}"/>'
            + c.mono(cx + 38, cy + 40, item["tier"], size=11, fill=BG, anchor="middle")
            + "</g>"
        )
        c.body.append(c.text(cx, 246, item["name"], family="Bricolage Grotesque", weight=700, size=15, fill=TEXT, anchor="middle"))

    return c.render()


# ---------------------------------------------------------------------------
# Card 10: Competitive Programming — 4 Solid-Colour Cards (1280 x 250)
# ---------------------------------------------------------------------------
def render_competitive(fm: FontManager, icons: dict[str, Any]) -> str:
    c = CardCanvas(fm, 1280, 250, radius=18)
    # Four solid-colour cards inside 1280px (305px each + 20px gaps = 1280)
    c.defs.append(
        '<linearGradient id="shineGrad" x1="0%" y1="0%" x2="100%" y2="0%">'
        '<stop offset="0%" stop-color="#FFFFFF" stop-opacity="0"/>'
        '<stop offset="50%" stop-color="#FFFFFF" stop-opacity="0.35"/>'
        '<stop offset="100%" stop-color="#FFFFFF" stop-opacity="0"/></linearGradient>'
    )
    c.styles.append("""
    @keyframes cpFloat {
      0%, 100% { transform: translateY(0px); }
      50% { transform: translateY(-4px); }
    }
    @keyframes cpShine {
      0%, 40% { transform: translateX(-140px); }
      65%, 100% { transform: translateX(340px); }
    }
    .cp-card { animation: cpFloat 4s ease-in-out infinite; }
    .cp-shine { animation: cpShine 5s ease-in-out infinite; }
    """)

    for idx, cp in enumerate(PROFILE["cp"]):
        x = idx * 325.0
        w, h = 305.0, 236.0
        ic = icons.get(cp["key"], icons["leetcode"])
        clip_id = f"cpClip{idx}"
        c.defs.append(f'<clipPath id="{clip_id}"><rect x="0" y="0" width="{w}" height="{h}" rx="18"/></clipPath>')

        c.body.append(
            f'<g transform="translate({x},7)">'
            f'<g class="cp-card" style="animation-delay:{idx * 0.35:.2f}s">'
            f'<g clip-path="url(#{clip_id})">'
            f'<rect width="{w}" height="{h}" rx="18" fill="{cp["color"]}"/>'
            # Big faded logo watermark
            f'<g transform="translate(185,82) scale(5.4)" opacity="0.14">'
            f'<path d="{ic["path"]}" fill="{BG}"/></g>'
            # Shine sweep
            f'<rect class="cp-shine anim-only" x="0" y="0" width="90" height="{h}" fill="url(#shineGrad)" transform="skewX(-18)"/>'
            # Content
            f'<g transform="translate(24,24) scale(1.1)"><path d="{ic["path"]}" fill="{BG}"/></g>'
            + c.mono(24, 72, f"@{cp['handle']}", size=12, fill=BG)
            + c.text(24, 106, cp["name"], family="Bricolage Grotesque", weight=800, size=24, fill=BG)
            + c.text(24, 148, cp["stat"], family="Bricolage Grotesque", weight=800, size=28, fill=BG)
            + c.mono(24, 174, cp["sub"], size=11.5, fill=BG)
            + f'<rect x="24" y="196" width="257" height="8" rx="4" fill="{BG}" fill-opacity="0.22"/>'
            + f'<rect x="24" y="196" width="{257 * cp["pct"] / 100.0:.1f}" height="8" rx="4" fill="{BG}"/>'
            + "</g></g></g>"
        )

    return c.render(show_bg=False)


# ---------------------------------------------------------------------------
# Card 11: Pinned Projects — 4 Half Cards (630 x 230 each, wrapped in links)
# ---------------------------------------------------------------------------
def render_project_card(fm: FontManager, icons: dict[str, Any], proj: dict[str, Any]) -> str:
    c = CardCanvas(fm, 630, 230, radius=18)
    c.body.append(f'<rect width="630" height="230" rx="18" fill="{proj["color"]}"/>')

    # Repo name + Public chip
    c.body.append(c.text(28, 48, proj["name"], family="Bricolage Grotesque", weight=800, size=22, fill=BG))
    c.body.append(
        f'<rect x="536" y="27" width="66" height="24" rx="12" fill="none" stroke="{BG}" stroke-opacity="0.55" stroke-width="1.2"/>'
        + c.mono(569, 43, "Public", size=11, fill=BG, anchor="middle")
    )

    # Two-line description wrapped with hmtx
    lines = fm.wrap_text(proj["desc"], "Bricolage Grotesque", 500, 15, 574)[:2]
    for li, ln in enumerate(lines):
        c.body.append(c.text(28, 86 + li * 23, ln, family="Bricolage Grotesque", weight=500, size=15, fill=BG))

    # Bottom row: Language pill + tech-logo chips
    lw = fm.measure(proj["lang"], "Fragment Mono", 400, 12) + 34
    c.body.append(
        f'<rect x="28" y="168" width="{lw:.1f}" height="32" rx="16" fill="{BG}"/>'
        f'<circle cx="44" cy="184" r="5" fill="{proj["color"]}"/>'
        + c.mono(56, 188, proj["lang"], size=12, fill=TEXT)
    )

    tx = 28 + lw + 12
    for slug in proj["tech"]:
        ic = icons.get(slug, icons["dotnet"])
        label = ic["title"]
        cw = fm.measure(label, "Fragment Mono", 400, 11) + 36
        if tx + cw > 602:
            break
        c.body.append(
            f'<rect x="{tx:.1f}" y="168" width="{cw:.1f}" height="32" rx="16" fill="{BG}" fill-opacity="0.16" stroke="{BG}" stroke-opacity="0.35"/>'
            f'<g transform="translate({tx + 10:.1f},176) scale(0.66)"><path d="{ic["path"]}" fill="{BG}"/></g>'
            + c.mono(tx + 30, 188, label, size=11, fill=BG)
        )
        tx += cw + 8

    return c.render(show_bg=False)


# ---------------------------------------------------------------------------
# Card 12: Link Buttons (172 x 64 each) & Monospace Footer (1280 x 90)
# ---------------------------------------------------------------------------
def render_link_button(fm: FontManager, icons: dict[str, Any], link: dict[str, Any]) -> str:
    c = CardCanvas(fm, 172, 64, radius=14)
    ic = icons.get(link["key"], icons["globe"])
    col = link["color"]
    c.defs.append(
        f'<filter id="glow"><feGaussianBlur stdDeviation="2.5" result="b"/>'
        f'<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )
    c.body.append(
        f'<g transform="translate(18,21) scale(0.85)"><path d="{ic["path"]}" fill="{col}"/></g>'
        + c.text(46, 37, link["label"], family="Bricolage Grotesque", weight=700, size=15.5, fill=TEXT)
        + f'<rect x="16" y="54" width="140" height="3" rx="1.5" fill="{col}" filter="url(#glow)"/>'
    )
    return c.render()


def render_footer(fm: FontManager) -> str:
    c = CardCanvas(fm, 1280, 90, radius=18)
    msg = "Thanks for stopping by — let's build something that scales."
    tw = fm.measure(msg, "Fragment Mono", 400, 16)
    x0 = (1280.0 - tw) / 2.0

    c.styles.append("""
    @keyframes fBlink { 0%, 49% { opacity: 1; } 50%, 100% { opacity: 0; } }
    .f-cur { animation: fBlink 0.9s steps(2, start) infinite; }
    """)

    if STATIC_MODE:
        c.body.append(c.mono(640, 51, msg, size=16, fill=TEXT, anchor="middle"))
        c.body.append(f'<rect x="{x0 + tw + 6:.1f}" y="35" width="10" height="20" rx="2" fill="{TANGERINE}"/>')
    else:
        c.defs.append(
            f'<clipPath id="footerClip"><rect x="{x0:.1f}" y="25" width="0" height="38">'
            f'<animate attributeName="width" values="0;{tw + 6:.1f};{tw + 6:.1f};0" '
            f'keyTimes="0;0.35;0.88;1" dur="9s" repeatCount="indefinite"/>'
            f'</rect></clipPath>'
        )
        c.body.append(f'<g clip-path="url(#footerClip)">{c.mono(x0, 51, msg, size=16, fill=TEXT)}</g>')
        c.body.append(f'<rect class="f-cur anim-only" x="{x0 + tw + 8:.1f}" y="35" width="10" height="20" rx="2" fill="{TANGERINE}"/>')

    return c.render()


# ---------------------------------------------------------------------------
# Main Entrypoint
# ---------------------------------------------------------------------------
def main() -> None:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    icons = json.loads(ICONS_PATH.read_text(encoding="utf-8"))
    fm = FontManager()
    data = fetch_github_data(PROFILE["username"])
    avatar = fetch_avatar_image(PROFILE["username"])

    outputs: dict[str, str] = {
        "01-header.svg": render_header(fm, icons, data, avatar),
        "02-about-chat.svg": render_about_chat(fm, avatar),
        "03-tech-stack.svg": render_tech_stack(fm, icons),
        "04a-github-stats.svg": render_github_stats(fm, data),
        "04b-top-languages.svg": render_top_languages(fm, data),
        "05-streak.svg": render_streak(fm, data),
        "06-contribution-tetris.svg": render_contribution_tetris(fm, data),
        "07-activity-ribbon.svg": render_activity_ribbon(fm, data),
        "08-trophies.svg": render_trophies(fm, data),
        "09-achievements.svg": render_achievements(fm, data),
        "10-competitive.svg": render_competitive(fm, icons),
        "13-footer.svg": render_footer(fm),
    }

    for idx, proj in enumerate(PROFILE["projects"], start=1):
        outputs[f"11{chr(96 + idx)}-project-{idx}.svg"] = render_project_card(fm, icons, proj)

    for idx, lnk in enumerate(PROFILE["links"], start=1):
        outputs[f"12{chr(96 + idx)}-btn-{lnk['key']}.svg"] = render_link_button(fm, icons, lnk)

    for fname, svg_text in outputs.items():
        (CARDS_DIR / fname).write_text(svg_text, encoding="utf-8")

    print(f"Generated {len(outputs)} SVG cards in {CARDS_DIR} (STATIC={int(STATIC_MODE)}, sample={data['is_sample']})")


if __name__ == "__main__":
    main()
