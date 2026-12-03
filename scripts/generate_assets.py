#!/usr/bin/env python3
"""
Generates dark-anime GitHub profile SVG metrics dashboard & footer
for @JaverHEyGG (Egor Bil).

Refresh anytime with GitHub CLI installed (`gh`):
    python scripts/generate_assets.py --refresh
"""

import argparse
import json
import math
import os
import subprocess
from collections import Counter, defaultdict
from datetime import datetime, timezone, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
ASSETS.mkdir(parents=True, exist_ok=True)

USERNAME = "JaverHEyGG"
DISPLAY_NAME = "Egor Bil"
TZ_OFFSET_HOURS = 2


def fetch_github_data():
    query = """
    query {
      viewer {
        login
        name
        createdAt
        followers { totalCount }
        following { totalCount }
        repositories(first: 50, ownerAffiliations: OWNER) {
          totalCount
          nodes {
            name
            isFork
            isPrivate
            stargazerCount
            forkCount
            primaryLanguage { name color }
            languages(first: 10) {
              edges {
                size
                node { name color }
              }
            }
          }
        }
        contributionsCollection {
          totalCommitContributions
          totalRepositoryContributions
          contributionCalendar {
            totalContributions
            weeks {
              contributionDays {
                date
                contributionCount
                color
                contributionLevel
              }
            }
          }
        }
      }
    }
    """
    raw = subprocess.check_output(
        ["gh", "api", "graphql", "-f", f"query={query}"],
        text=True,
        encoding="utf-8",
    )
    data = json.loads(raw)["data"]["viewer"]

    commit_dates = []
    for repo in data["repositories"]["nodes"]:
        if repo["isFork"]:
            continue
        try:
            out = subprocess.check_output(
                [
                    "gh",
                    "api",
                    f"repos/{USERNAME}/{repo['name']}/commits?per_page=100",
                    "--jq",
                    ".[].commit.author.date",
                ],
                text=True,
                encoding="utf-8",
                stderr=subprocess.DEVNULL,
            )
            commit_dates.extend([line.strip() for line in out.splitlines() if line.strip()])
        except subprocess.CalledProcessError:
            pass
    return data, commit_dates


def generate_anime_footer_svg():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 108" width="1200" height="108" role="img" aria-label="Dark Anime Footer">
  <defs>
    <linearGradient id="neonWave" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="22%" stop-color="#9d174d"/>
      <stop offset="50%" stop-color="#ff3b5c"/>
      <stop offset="78%" stop-color="#818cf8"/>
      <stop offset="100%" stop-color="#0d1117"/>
    </linearGradient>
    <linearGradient id="neonFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ff3b5c" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .jp { font-family: 'Yu Gothic UI', 'Meiryo', 'Segoe UI', sans-serif; }
    </style>
  </defs>
  <rect width="1200" height="108" rx="12" fill="#0d1117" stroke="#21262d" stroke-width="1"/>
  <path d="M 0 70 Q 160 48 320 68 T 640 64 T 960 70 T 1200 62 L 1200 108 L 0 108 Z" fill="url(#neonFill)"/>
  <path d="M 0 70 Q 160 48 320 68 T 640 64 T 960 70 T 1200 62" fill="none" stroke="url(#neonWave)" stroke-width="2"/>
  <path d="M 0 78 Q 200 94 400 74 T 800 80 T 1200 74" fill="none" stroke="#30363d" stroke-width="1" opacity="0.6"/>
  <text x="600" y="34" class="jp" font-size="14" fill="#e6edf3" text-anchor="middle" letter-spacing="3">「 現実か、それともコードか 」</text>
  <text x="600" y="94" class="mono" font-size="10.5" fill="#6e7681" text-anchor="middle" letter-spacing="2">WIRED OR WEIRD?  ·  JAVERHEYGG</text>
</svg>
"""
    (ASSETS / "anime-footer.svg").write_text(svg.strip() + "\n", encoding="utf-8")


def iso_cube(cx, cy, h, color_top, color_left, color_right, rx=7.4, ry=3.9):
    t_top = (cx, cy - ry - h)
    t_right = (cx + rx, cy - h)
    t_bot = (cx, cy + ry - h)
    t_left = (cx - rx, cy - h)

    b_right = (cx + rx, cy)
    b_bot = (cx, cy + ry)
    b_left = (cx - rx, cy)

    def pts(ps):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

    return "\n".join([
        f'<polygon points="{pts([t_left, t_bot, b_bot, b_left])}" fill="{color_left}"/>',
        f'<polygon points="{pts([t_bot, t_right, b_right, b_bot])}" fill="{color_right}"/>',
        f'<polygon points="{pts([t_top, t_right, t_bot, t_left])}" fill="{color_top}"/>',
    ])


def generate_metrics_dashboard_svg(viewer, commit_dates):
    created_year = int(viewer["createdAt"][:4])
    now_year = datetime.now(timezone.utc).year
    years_on_gh = max(1, now_year - created_year)

    repos = viewer["repositories"]["nodes"]
    own_repos = [r for r in repos if not r["isFork"]]
    total_repos = viewer["repositories"]["totalCount"]
    total_stars = sum(r["stargazerCount"] for r in repos)
    total_forks = sum(r["forkCount"] for r in repos)
    followers = viewer["followers"]["totalCount"]

    calendar = viewer["contributionsCollection"]["contributionCalendar"]
    total_contribs = calendar["totalContributions"]
    weeks = calendar["weeks"]

    lang_sizes = defaultdict(int)
    lang_colors = {}
    fallback_colors = {
        "C++": "#ff3b5c",
        "C": "#818cf8",
        "Python": "#38bdf8",
        "PowerShell": "#a855f7",
        "Assembly": "#f59e0b",
        "Linker Script": "#8b949e",
        "HTML": "#fb7185",
        "CMake": "#f43f5e",
        "CSS": "#c084fc",
    }
    for r in own_repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_sizes[name] += edge["size"]
            lang_colors[name] = fallback_colors.get(name, edge["node"]["color"] or "#8b949e")

    total_bytes = sum(lang_sizes.values()) or 1
    top_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)[:6]

    hour_counts = Counter()
    for ds in commit_dates:
        try:
            dt = datetime.fromisoformat(ds.replace("Z", "+00:00")) + timedelta(hours=TZ_OFFSET_HOURS)
            hour_counts[dt.hour] += 1
        except ValueError:
            pass
    max_hour = max(hour_counts.values()) if hour_counts else 1

    all_days = [d for w in weeks for d in w["contributionDays"]]
    longest_streak = 0
    run = 0
    for d in all_days:
        if d["contributionCount"] > 0:
            run += 1
            longest_streak = max(longest_streak, run)
        else:
            run = 0
    active_days = sum(1 for d in all_days if d["contributionCount"] > 0)

    # Isometric 3D calendar — iconic dark GitHub green blocks like Screenshot #1!
    iso_weeks = weeks[-26:]
    level_palette = {
        "NONE": ("#1b222c", "#131820", "#161c25", 2.5),
        "FIRST_QUARTILE": ("#0e4429", "#092d1b", "#0b3821", 8.0),
        "SECOND_QUARTILE": ("#006d32", "#004b22", "#005c2a", 15.0),
        "THIRD_QUARTILE": ("#26a641", "#1a752e", "#208e37", 23.0),
        "FOURTH_QUARTILE": ("#39d353", "#249438", "#2eb346", 31.0),
    }

    iso_cubes_svg = []
    origin_x = 562.0
    origin_y = 104.0
    rx, ry = 7.4, 3.9
    for wi, w in enumerate(iso_weeks):
        for di, day in enumerate(w["contributionDays"]):
            cnt = day["contributionCount"]
            lvl = day["contributionLevel"]
            c_top, c_left, c_right, base_h = level_palette.get(lvl, level_palette["NONE"])
            h = base_h if cnt == 0 else min(34.0, 7.0 + math.log1p(cnt) * 10.5)
            cx = origin_x + (wi - di) * (rx + 0.8)
            cy = origin_y + (wi + di) * (ry + 0.55)
            iso_cubes_svg.append(iso_cube(cx, cy, h, c_top, c_left, c_right, rx=rx, ry=ry))

    # Hourly commit bars (neon crimson-to-rose anime aesthetic)
    bars_svg = []
    bar_x0 = 36
    bar_y_base = 304
    bar_max_h = 58
    bar_step = 16.5
    for h in range(24):
        c = hour_counts.get(h, 0)
        bh = max(3, int((c / max_hour) * bar_max_h)) if c > 0 else 2
        bx = bar_x0 + h * bar_step
        fill = "url(#barGrad)" if c > 0 else "#21262d"
        bars_svg.append(
            f'<rect x="{bx:.1f}" y="{bar_y_base - bh}" width="10" height="{bh}" rx="3" fill="{fill}"/>'
        )
        if c > 0:
            bars_svg.append(
                f'<text x="{bx + 5:.1f}" y="{bar_y_base - bh - 5}" class="mono" font-size="8.5" fill="#8b949e" text-anchor="middle">{c}</text>'
            )
        if h % 3 == 0:
            bars_svg.append(
                f'<text x="{bx + 5:.1f}" y="{bar_y_base + 14}" class="mono" font-size="8.5" fill="#6e7681" text-anchor="middle">{h:02d}</text>'
            )

    # Most Used Languages bar + legend
    lang_bar_x = 36
    lang_bar_y = 384
    lang_bar_w = 396
    lang_bar_h = 10
    cur_x = lang_bar_x
    lang_rects = []
    lang_legend = []
    for idx, (lname, lsize) in enumerate(top_langs):
        pct = (lsize / total_bytes) * 100.0
        seg_w = max(4.0, (lsize / total_bytes) * lang_bar_w)
        if cur_x + seg_w > lang_bar_x + lang_bar_w:
            seg_w = max(0.0, (lang_bar_x + lang_bar_w) - cur_x)
        col = lang_colors.get(lname, "#8b949e")
        lang_rects.append(
            f'<rect x="{cur_x:.1f}" y="{lang_bar_y}" width="{seg_w:.1f}" height="{lang_bar_h}" fill="{col}"/>'
        )
        cur_x += seg_w

        col_idx = idx % 3
        row_idx = idx // 3
        lx = 36 + col_idx * 136
        ly = 418 + row_idx * 24
        lang_legend.append(
            f'<circle cx="{lx + 4}" cy="{ly - 3.5}" r="4" fill="{col}"/>'
            f'<text x="{lx + 14}" y="{ly}" class="sans" font-size="11.5" fill="#c9d1d9">{lname} <tspan fill="#8b949e">{pct:.1f}%</tspan></text>'
        )

    # Glowing Crimson Anime Radar Chart (Screenshot #2 homage!)
    rcx, rcy, rr = 704, 404, 46
    axes = [
        ("Night Coding", 0.96, 0, -1),
        ("C++ / Systems", 0.92, 1, 0),
        ("Experiments", 0.80, 0, 1),
        ("Low-Level", 0.90, -1, 0),
    ]
    radar_pts = []
    radar_dots = []
    for label, val, dx, dy in axes:
        px = rcx + dx * rr * val
        py = rcy + dy * rr * val
        radar_pts.append(f"{px:.1f},{py:.1f}")
        radar_dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="#fff0f3" stroke="#ff3b5c" stroke-width="1.8"/>')

    mini_squares = []
    recent_14 = all_days[-14:]
    for i, d in enumerate(recent_14):
        c_top = level_palette.get(d["contributionLevel"], level_palette["NONE"])[0]
        mini_squares.append(
            f'<rect x="{274 + i * 11.5:.1f}" y="35" width="8.5" height="8.5" rx="2" fill="{c_top}"/>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 498" width="940" height="498" role="img" aria-label="JaverHEyGG Dark Anime Metrics Dashboard">
  <defs>
    <linearGradient id="topAccent" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ff3b5c"/>
      <stop offset="50%" stop-color="#a855f7"/>
      <stop offset="100%" stop-color="#39d353"/>
    </linearGradient>
    <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#ff3b5c"/>
      <stop offset="100%" stop-color="#9d174d"/>
    </linearGradient>
    <clipPath id="langClip">
      <rect x="{lang_bar_x}" y="{lang_bar_y}" width="{lang_bar_w}" height="{lang_bar_h}" rx="5"/>
    </clipPath>
    <filter id="radarGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="4" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <style>
      .sans {{ font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }}
      .mono {{ font-family: 'JetBrains Mono', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }}
      .jp {{ font-family: 'Yu Gothic UI', 'Meiryo', 'Segoe UI', sans-serif; }}
    </style>
  </defs>

  <!-- Outer Dark Card -->
  <rect width="940" height="498" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="1.2"/>
  <rect x="24" y="0.6" width="892" height="2" rx="1" fill="url(#topAccent)" opacity="0.85"/>

  <!-- Column divider -->
  <line x1="464" y1="24" x2="464" y2="474" stroke="#21262d" stroke-width="1"/>

  <!-- LEFT COLUMN: Header & Metrics -->
  <circle cx="48" cy="48" r="14" fill="#161b22" stroke="#ff3b5c" stroke-width="1.5"/>
  <text x="48" y="53" class="jp" font-size="13" font-weight="700" fill="#ff3b5c" text-anchor="middle">闇</text>
  <text x="72" y="45" class="sans" font-size="18" font-weight="700" fill="#f0f6fc">{DISPLAY_NAME}</text>
  <text x="72" y="63" class="mono" font-size="10.5" fill="#8b949e">@{USERNAME} · {years_on_gh}y on GitHub</text>

  <!-- Recent 14-day spark strip -->
  {''.join(mini_squares)}
  <text x="434" y="62" class="jp" font-size="10" fill="#6e7681" text-anchor="end">メトリクス // {len(own_repos)} repos</text>

  <!-- Core Stats 2x3 Grid -->
  <g class="sans" font-size="12.5" fill="#c9d1d9">
    <text x="36" y="114"><tspan fill="#ff3b5c" font-weight="700">{total_repos}</tspan> <tspan fill="#8b949e">Repositories</tspan></text>
    <text x="242" y="114"><tspan fill="#39d353" font-weight="700">{total_contribs}</tspan> <tspan fill="#8b949e">Yearly Contributions</tspan></text>

    <text x="36" y="138"><tspan fill="#e6edf3" font-weight="700">{len(commit_dates)}</tspan> <tspan fill="#8b949e">Tracked Commits</tspan></text>
    <text x="242" y="138"><tspan fill="#e6edf3" font-weight="700">{longest_streak}d</tspan> <tspan fill="#8b949e">Best Streak ({active_days} active)</tspan></text>

    <text x="36" y="162"><tspan fill="#e6edf3" font-weight="700">{total_stars}</tspan> <tspan fill="#8b949e">Stars ·</tspan> <tspan fill="#e6edf3" font-weight="700">{total_forks}</tspan> <tspan fill="#8b949e">Forks</tspan></text>
    <text x="242" y="162"><tspan fill="#e6edf3" font-weight="700">{followers}</tspan> <tspan fill="#8b949e">Followers · Night Owl</tspan></text>
  </g>

  <line x1="36" y1="184" x2="436" y2="184" stroke="#21262d" stroke-width="1"/>

  <!-- Commit Activity per Hour -->
  <text x="36" y="210" class="sans" font-size="13.5" font-weight="600" fill="#ff3b5c">Commit activity by time of day</text>
  <text x="436" y="210" class="mono" font-size="10.5" fill="#6e7681" text-anchor="end">UTC+{TZ_OFFSET_HOURS}</text>
  {''.join(bars_svg)}

  <line x1="36" y1="340" x2="436" y2="340" stroke="#21262d" stroke-width="1"/>

  <!-- Most Used Languages -->
  <text x="36" y="366" class="sans" font-size="13.5" font-weight="600" fill="#818cf8">Most used languages</text>
  <text x="436" y="366" class="mono" font-size="10.5" fill="#6e7681" text-anchor="end">{total_bytes / 1024:.0f} KB</text>
  <rect x="{lang_bar_x}" y="{lang_bar_y}" width="{lang_bar_w}" height="{lang_bar_h}" rx="5" fill="#21262d"/>
  <g clip-path="url(#langClip)">
    {''.join(lang_rects)}
  </g>
  {''.join(lang_legend)}

  <!-- RIGHT COLUMN: Isometric 3D Contributions Calendar -->
  <text x="492" y="45" class="sans" font-size="14" font-weight="600" fill="#39d353">Isometric contributions calendar</text>
  <text x="912" y="45" class="mono" font-size="10.5" fill="#6e7681" text-anchor="end">Last 26 weeks</text>

  <g>
    {''.join(iso_cubes_svg)}
  </g>

  <!-- Legend -->
  <g transform="translate(768, 254)">
    <text x="0" y="9" class="sans" font-size="10" fill="#6e7681">Less</text>
    <rect x="28" y="0" width="10" height="10" rx="2" fill="#1b222c"/>
    <rect x="42" y="0" width="10" height="10" rx="2" fill="#0e4429"/>
    <rect x="56" y="0" width="10" height="10" rx="2" fill="#006d32"/>
    <rect x="70" y="0" width="10" height="10" rx="2" fill="#26a641"/>
    <rect x="84" y="0" width="10" height="10" rx="2" fill="#39d353"/>
    <text x="100" y="9" class="sans" font-size="10" fill="#6e7681">More</text>
  </g>

  <line x1="492" y1="280" x2="912" y2="280" stroke="#21262d" stroke-width="1"/>

  <!-- RIGHT BOTTOM: Crimson Anime Activity Radar -->
  <text x="492" y="306" class="sans" font-size="13.5" font-weight="600" fill="#ff3b5c">Activity &amp; vibe radar</text>
  <text x="912" y="306" class="jp" font-size="10" fill="#6e7681" text-anchor="end">アクティビティ</text>

  <g>
    <polygon points="{rcx},{rcy - rr} {rcx + rr},{rcy} {rcx},{rcy + rr} {rcx - rr},{rcy}" fill="none" stroke="#21262d" stroke-width="1"/>
    <polygon points="{rcx},{rcy - rr*0.55:.1f} {rcx + rr*0.55:.1f},{rcy} {rcx},{rcy + rr*0.55:.1f} {rcx - rr*0.55:.1f},{rcy}" fill="none" stroke="#21262d" stroke-width="1" stroke-dasharray="3 3"/>
    <line x1="{rcx}" y1="{rcy - rr - 6}" x2="{rcx}" y2="{rcy + rr + 6}" stroke="#ff3b5c" stroke-width="1.3" opacity="0.65"/>
    <line x1="{rcx - rr - 6}" y1="{rcy}" x2="{rcx + rr + 6}" y2="{rcy}" stroke="#ff3b5c" stroke-width="1.3" opacity="0.65"/>

    <polygon points="{' '.join(radar_pts)}" fill="#ff3b5c" fill-opacity="0.28" stroke="#ff3b5c" stroke-width="2" filter="url(#radarGlow)"/>
    {''.join(radar_dots)}

    <text x="{rcx}" y="{rcy - rr - 14}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="middle">96% Night Coding</text>
    <text x="{rcx + rr + 14}" y="{rcy + 4}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="start">92% C++ / Systems</text>
    <text x="{rcx}" y="{rcy + rr + 22}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="middle">80% Experiments</text>
    <text x="{rcx - rr - 14}" y="{rcy + 4}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="end">90% Low-Level</text>
  </g>
</svg>
"""
    (ASSETS / "metrics-dashboard.svg").write_text(svg.strip() + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Fetch fresh data via gh CLI")
    parser.parse_args()

    viewer, commits = fetch_github_data()
    generate_anime_footer_svg()
    generate_metrics_dashboard_svg(viewer, commits)
    print(f"Generated anime SVG assets in {ASSETS}")


if __name__ == "__main__":
    main()
