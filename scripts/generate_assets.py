#!/usr/bin/env python3
"""
Generates bespoke dark-mode SVG artwork and a live-data GitHub metrics dashboard
for @JaverHEyGG (Egor Bil).

Run anytime with GitHub CLI installed (`gh`) to refresh `assets/metrics-dashboard.svg`
with the latest contribution calendar, commit hours, and language breakdown:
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


def load_cached_or_fetch(refresh: bool):
    temp_dir = Path(os.environ.get("TEMP", "/tmp"))
    stats_path = temp_dir / "gh_stats.json"
    commits_path = temp_dir / "gh_commit_dates.txt"
    if not refresh and stats_path.exists() and commits_path.exists():
        data = json.loads(stats_path.read_text(encoding="utf-8-sig"))["data"]["viewer"]
        commits = [
            l.strip()
            for l in commits_path.read_text(encoding="utf-8-sig").splitlines()
            if l.strip()
        ]
        return data, commits
    return fetch_github_data()


def generate_banner_svg():
    # Dramatic monochrome + silicon emerald hero banner inspired by ref #3
    # with subtle circuit traces, animated data pulses, and crisp terminal frame
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 300" width="1200" height="300" role="img" aria-label="JaverHEyGG — Egor Bil Systems and Emulation Engineer">
  <defs>
    <linearGradient id="bgGrad" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#06090f"/>
      <stop offset="50%" stop-color="#0d1117"/>
      <stop offset="100%" stop-color="#090d14"/>
    </linearGradient>
    <radialGradient id="emeraldGlow" cx="50%" cy="50%" r="55%">
      <stop offset="0%" stop-color="#39d353" stop-opacity="0.16"/>
      <stop offset="55%" stop-color="#238636" stop-opacity="0.05"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="blueGlow" cx="82%" cy="22%" r="40%">
      <stop offset="0%" stop-color="#58a6ff" stop-opacity="0.12"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="traceGradL" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#30363d" stop-opacity="0.1"/>
      <stop offset="70%" stop-color="#8b949e" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#39d353" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="traceGradR" x1="1" y1="0" x2="0" y2="0">
      <stop offset="0%" stop-color="#30363d" stop-opacity="0.1"/>
      <stop offset="70%" stop-color="#8b949e" stop-opacity="0.55"/>
      <stop offset="100%" stop-color="#58a6ff" stop-opacity="0.95"/>
    </linearGradient>
    <linearGradient id="titleGrad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#ffffff"/>
      <stop offset="55%" stop-color="#e6edf3"/>
      <stop offset="100%" stop-color="#39d353"/>
    </linearGradient>
    <pattern id="microGrid" width="32" height="32" patternUnits="userSpaceOnUse">
      <path d="M 32 0 L 0 0 0 32" fill="none" stroke="#21262d" stroke-width="0.7" opacity="0.55"/>
    </pattern>
    <filter id="glow" x="-30%" y="-30%" width="160%" height="160%">
      <feGaussianBlur stdDeviation="3.5" result="blur"/>
      <feMerge>
        <feMergeNode in="blur"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <clipPath id="rounded">
      <rect x="0" y="0" width="1200" height="300" rx="16"/>
    </clipPath>
    <style>
      .mono { font-family: 'JetBrains Mono', 'Cascadia Code', 'Fira Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .sans { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif; }
      .pulse-line {
        stroke-dasharray: 18 180;
        animation: flow 3.8s linear infinite;
      }
      .pulse-line-rev {
        stroke-dasharray: 16 190;
        animation: flowRev 4.4s linear infinite;
      }
      .blink { animation: blinkAnim 1.1s steps(1, end) infinite; }
      .float-frame { animation: floatY 6s ease-in-out infinite; }
      @keyframes flow {
        from { stroke-dashoffset: 198; }
        to { stroke-dashoffset: 0; }
      }
      @keyframes flowRev {
        from { stroke-dashoffset: 0; }
        to { stroke-dashoffset: 206; }
      }
      @keyframes blinkAnim {
        0%, 50% { opacity: 1; }
        51%, 100% { opacity: 0; }
      }
      @keyframes floatY {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-3px); }
      }
    </style>
  </defs>

  <g clip-path="url(#rounded)">
    <!-- Base obsidian background -->
    <rect width="1200" height="300" fill="url(#bgGrad)"/>
    <rect width="1200" height="300" fill="url(#microGrid)"/>
    <rect width="1200" height="300" fill="url(#emeraldGlow)"/>
    <rect width="1200" height="300" fill="url(#blueGlow)"/>

    <!-- Left monochrome PCB / Silicon traces converging into center -->
    <g fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <path d="M -10 68 L 130 68 L 175 112 L 320 112" stroke="url(#traceGradL)"/>
      <path d="M -10 118 L 105 118 L 145 148 L 300 148" stroke="#30363d"/>
      <path d="M -10 165 L 160 165 L 195 190 L 330 190" stroke="url(#traceGradL)" opacity="0.7"/>
      <path d="M -10 228 L 120 228 L 162 212 L 295 212" stroke="#30363d"/>
      <path d="M 45 20 L 45 55 L 78 88 L 220 88" stroke="#21262d"/>

      <!-- Animated emerald signal pulses left -->
      <path d="M -10 68 L 130 68 L 175 112 L 320 112" stroke="#39d353" stroke-width="2.2" class="pulse-line" filter="url(#glow)"/>
      <path d="M -10 165 L 160 165 L 195 190 L 330 190" stroke="#39d353" stroke-width="2" class="pulse-line" style="animation-delay: -1.8s;" filter="url(#glow)"/>
    </g>

    <!-- Left circuit nodes -->
    <g>
      <circle cx="130" cy="68" r="3" fill="#0d1117" stroke="#8b949e" stroke-width="1.5"/>
      <circle cx="320" cy="112" r="4" fill="#39d353" filter="url(#glow)"/>
      <circle cx="300" cy="148" r="3" fill="#484f58"/>
      <circle cx="330" cy="190" r="3.5" fill="#39d353" opacity="0.85"/>
      <circle cx="295" cy="212" r="2.5" fill="#484f58"/>
    </g>

    <!-- Right monochrome PCB / Silicon traces converging into center -->
    <g fill="none" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">
      <path d="M 1210 74 L 1065 74 L 1020 114 L 880 114" stroke="url(#traceGradR)"/>
      <path d="M 1210 132 L 1090 132 L 1052 152 L 900 152" stroke="#30363d"/>
      <path d="M 1210 186 L 1040 186 L 1005 194 L 870 194" stroke="url(#traceGradR)" opacity="0.75"/>
      <path d="M 1210 238 L 1075 238 L 1030 218 L 905 218" stroke="#30363d"/>
      <path d="M 1145 280 L 1145 245 L 1110 210 L 980 210" stroke="#21262d"/>

      <!-- Animated cyan/emerald signal pulses right -->
      <path d="M 1210 74 L 1065 74 L 1020 114 L 880 114" stroke="#58a6ff" stroke-width="2.2" class="pulse-line-rev" filter="url(#glow)"/>
      <path d="M 1210 186 L 1040 186 L 1005 194 L 870 194" stroke="#39d353" stroke-width="2" class="pulse-line-rev" style="animation-delay: -2.1s;" filter="url(#glow)"/>
    </g>

    <!-- Right circuit nodes -->
    <g>
      <circle cx="1065" cy="74" r="3" fill="#0d1117" stroke="#8b949e" stroke-width="1.5"/>
      <circle cx="880" cy="114" r="4" fill="#58a6ff" filter="url(#glow)"/>
      <circle cx="900" cy="152" r="3" fill="#484f58"/>
      <circle cx="870" cy="194" r="3.5" fill="#39d353" opacity="0.85"/>
      <circle cx="905" cy="218" r="2.5" fill="#484f58"/>
    </g>

    <!-- Subtle monochrome corner telemetry markers -->
    <text x="28" y="34" class="mono" font-size="11" fill="#484f58">SYS::BOOT // 0x08000000</text>
    <text x="1172" y="34" class="mono" font-size="11" fill="#484f58" text-anchor="end">ARMv7E-M · x86_64 · VULKAN</text>
    <text x="28" y="276" class="mono" font-size="11" fill="#484f58">CLK: 480 MHz // FPv5-D16</text>
    <text x="1172" y="276" class="mono" font-size="11" fill="#39d353" opacity="0.75" text-anchor="end">● ONLINE — JAVERHEY</text>

    <!-- Center Floating Editorial Terminal Window (homage to ref #3 minimalist framed artwork) -->
    <g class="float-frame">
      <rect x="336" y="48" width="528" height="204" rx="12" fill="#0d1117" fill-opacity="0.9" stroke="#30363d" stroke-width="1.4"/>
      <!-- Window titlebar -->
      <line x1="336" y1="78" x2="864" y2="78" stroke="#21262d" stroke-width="1"/>
      <circle cx="356" cy="63" r="4.5" fill="#484f58"/>
      <circle cx="372" cy="63" r="4.5" fill="#484f58"/>
      <circle cx="388" cy="63" r="4.5" fill="#39d353"/>
      <text x="600" y="67" class="mono" font-size="11.5" fill="#8b949e" text-anchor="middle">javerheygg@bare-metal:~/profile</text>

      <!-- Main Hero Typography -->
      <text x="600" y="138" class="mono" font-size="42" font-weight="800" fill="url(#titleGrad)" text-anchor="middle" letter-spacing="3">JAVERHEYGG</text>
      <text x="600" y="168" class="mono" font-size="14" font-weight="600" fill="#8b949e" text-anchor="middle" letter-spacing="4.5">EGOR BIL // SYSTEMS &amp; EMULATION</text>

      <!-- Subtle glowing divider -->
      <line x1="420" y1="188" x2="780" y2="188" stroke="#21262d" stroke-width="1"/>
      <line x1="535" y1="188" x2="665" y2="188" stroke="#39d353" stroke-width="1.8" opacity="0.85"/>

      <!-- Command prompt line -->
      <text x="600" y="220" class="mono" font-size="13" fill="#c9d1d9" text-anchor="middle">
        <tspan fill="#39d353">$</tspan> ./run --arch=cortex-m7,x86_64 --gfx=vulkan --ai=local<tspan class="blink" fill="#39d353">_</tspan>
      </text>
    </g>

    <!-- Outer crisp border -->
    <rect x="0.75" y="0.75" width="1198.5" height="298.5" rx="15.5" fill="none" stroke="#30363d" stroke-width="1.5"/>
  </g>
</svg>
"""
    (ASSETS / "banner.svg").write_text(svg.strip() + "\n", encoding="utf-8")


def generate_about_chip_svg():
    # Monochrome + emerald hardware/silicon illustration for the right side of "About Me" (ref #3 style)
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="-18 0 398 320" width="398" height="320" role="img" aria-label="STM32H743 Cortex-M7 and Hypervisor Silicon Art">
  <defs>
    <linearGradient id="chipBody" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1c2128"/>
      <stop offset="100%" stop-color="#0d1117"/>
    </linearGradient>
    <radialGradient id="dieGlow" cx="50%" cy="42%" r="48%">
      <stop offset="0%" stop-color="#39d353" stop-opacity="0.22"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </radialGradient>
    <filter id="softGlow" x="-40%" y="-40%" width="180%" height="180%">
      <feGaussianBlur stdDeviation="3" result="b"/>
      <feMerge>
        <feMergeNode in="b"/>
        <feMergeNode in="SourceGraphic"/>
      </feMerge>
    </filter>
    <style>
      .mono { font-family: 'JetBrains Mono', 'Cascadia Code', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
      .pulse { animation: pulseOp 2.4s ease-in-out infinite; }
      .scan { animation: scanY 4s linear infinite; }
      @keyframes pulseOp {
        0%, 100% { opacity: 0.35; }
        50% { opacity: 1; }
      }
      @keyframes scanY {
        0% { transform: translateY(0px); opacity: 0; }
        15% { opacity: 0.7; }
        85% { opacity: 0.7; }
        100% { transform: translateY(84px); opacity: 0; }
      }
    </style>
  </defs>

  <rect width="380" height="320" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="1.2"/>
  <rect width="380" height="320" rx="14" fill="url(#dieGlow)"/>

  <!-- Background subtle radar rings -->
  <circle cx="190" cy="126" r="98" fill="none" stroke="#21262d" stroke-width="1" stroke-dasharray="4 6"/>
  <circle cx="190" cy="126" r="74" fill="none" stroke="#21262d" stroke-width="1"/>

  <!-- Chip pins Top & Bottom -->
  <g stroke="#484f58" stroke-width="2.4" stroke-linecap="round">
    <line x1="142" y1="42" x2="142" y2="58"/><line x1="158" y1="42" x2="158" y2="58"/>
    <line x1="174" y1="42" x2="174" y2="58"/><line x1="190" y1="42" x2="190" y2="58"/>
    <line x1="206" y1="42" x2="206" y2="58"/><line x1="222" y1="42" x2="222" y2="58"/>
    <line x1="238" y1="42" x2="238" y2="58"/>

    <line x1="142" y1="194" x2="142" y2="210"/><line x1="158" y1="194" x2="158" y2="210"/>
    <line x1="174" y1="194" x2="174" y2="210"/><line x1="190" y1="194" x2="190" y2="210"/>
    <line x1="206" y1="194" x2="206" y2="210"/><line x1="222" y1="194" x2="222" y2="210"/>
    <line x1="238" y1="194" x2="238" y2="210"/>

    <!-- Left & Right pins -->
    <line x1="106" y1="78" x2="122" y2="78"/><line x1="106" y1="94" x2="122" y2="94"/>
    <line x1="106" y1="110" x2="122" y2="110"/><line x1="106" y1="126" x2="122" y2="126"/>
    <line x1="106" y1="142" x2="122" y2="142"/><line x1="106" y1="158" x2="122" y2="158"/>
    <line x1="106" y1="174" x2="122" y2="174"/>

    <line x1="258" y1="78" x2="274" y2="78"/><line x1="258" y1="94" x2="274" y2="94"/>
    <line x1="258" y1="110" x2="274" y2="110"/><line x1="258" y1="126" x2="274" y2="126"/>
    <line x1="258" y1="142" x2="274" y2="142"/><line x1="258" y1="158" x2="274" y2="158"/>
    <line x1="258" y1="174" x2="274" y2="174"/>
  </g>

  <!-- Active glowing pins -->
  <g stroke="#39d353" stroke-width="2.6" stroke-linecap="round" filter="url(#softGlow)" class="pulse">
    <line x1="190" y1="42" x2="190" y2="58"/>
    <line x1="106" y1="126" x2="122" y2="126"/>
    <line x1="258" y1="126" x2="274" y2="126"/>
    <line x1="190" y1="194" x2="190" y2="210"/>
  </g>

  <!-- Main IC Package -->
  <rect x="122" y="58" width="136" height="136" rx="12" fill="url(#chipBody)" stroke="#8b949e" stroke-width="1.6"/>
  <!-- Pin 1 orientation dot -->
  <circle cx="136" cy="72" r="3" fill="#39d353"/>

  <!-- Silicon Die inner frame -->
  <rect x="144" y="80" width="92" height="92" rx="6" fill="#090d14" stroke="#30363d" stroke-width="1.2"/>

  <!-- Laser scan line inside die -->
  <line x1="147" y1="84" x2="233" y2="84" stroke="#39d353" stroke-width="1.5" opacity="0.7" class="scan" filter="url(#softGlow)"/>

  <!-- Die markings -->
  <text x="190" y="114" class="mono" font-size="11" font-weight="700" fill="#e6edf3" text-anchor="middle">STM32H743</text>
  <text x="190" y="131" class="mono" font-size="9.5" fill="#39d353" text-anchor="middle">CORTEX-M7</text>
  <text x="190" y="147" class="mono" font-size="8.5" fill="#8b949e" text-anchor="middle">480 MHz · C++20</text>
  <text x="190" y="161" class="mono" font-size="8" fill="#58a6ff" text-anchor="middle">WHP / VULKAN</text>

  <!-- Mini Boot Console at bottom -->
  <rect x="20" y="224" width="340" height="78" rx="8" fill="#161b22" stroke="#30363d" stroke-width="1"/>
  <text x="34" y="244" class="mono" font-size="10.5" fill="#39d353">[OK] <tspan fill="#c9d1d9">boot 0x08000000 -&gt; LTDC 320x240 RGB565</tspan></text>
  <text x="34" y="264" class="mono" font-size="10.5" fill="#58a6ff">[OK] <tspan fill="#c9d1d9">hypervisor: WHP/KVM + Vulkan ready</tspan></text>
  <text x="34" y="284" class="mono" font-size="10.5" fill="#d29922">[AI] <tspan fill="#8b949e">XYZ-Coder local inference :: standby</tspan></text>
</svg>
"""
    (ASSETS / "about-chip.svg").write_text(svg.strip() + "\n", encoding="utf-8")


def generate_footer_svg():
    svg = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1200 116" width="1200" height="116" role="img" aria-label="Footer waveform">
  <defs>
    <linearGradient id="waveStroke" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#0d1117"/>
      <stop offset="22%" stop-color="#238636"/>
      <stop offset="50%" stop-color="#39d353"/>
      <stop offset="78%" stop-color="#58a6ff"/>
      <stop offset="100%" stop-color="#0d1117"/>
    </linearGradient>
    <linearGradient id="waveFill" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#39d353" stop-opacity="0.16"/>
      <stop offset="100%" stop-color="#0d1117" stop-opacity="0"/>
    </linearGradient>
    <style>
      .mono { font-family: 'JetBrains Mono', ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; }
    </style>
  </defs>
  <rect width="1200" height="116" rx="12" fill="#0d1117" stroke="#21262d" stroke-width="1"/>
  <path d="M 0 74 Q 150 52 300 72 T 600 68 T 900 74 T 1200 66 L 1200 116 L 0 116 Z" fill="url(#waveFill)"/>
  <path d="M 0 74 Q 150 52 300 72 T 600 68 T 900 74 T 1200 66" fill="none" stroke="url(#waveStroke)" stroke-width="2"/>
  <path d="M 0 82 Q 180 98 360 78 T 720 84 T 1080 76 T 1200 82" fill="none" stroke="#30363d" stroke-width="1" opacity="0.7"/>
  <text x="600" y="34" class="mono" font-size="13" fill="#c9d1d9" text-anchor="middle" letter-spacing="1.6">"IF IT HAS A CLOCK AND MEMORY, IT CAN RUN ANYTHING."</text>
  <text x="600" y="102" class="mono" font-size="10.5" fill="#6e7681" text-anchor="middle">JAVERHEYGG · BUILT FOR SILICON, EMULATORS &amp; OPEN SOURCE</text>
</svg>
"""
    (ASSETS / "footer.svg").write_text(svg.strip() + "\n", encoding="utf-8")


def iso_cube(cx, cy, h, color_top, color_left, color_right, rx=9.0, ry=4.8):
    """Returns SVG polygons for a single crisp isometric 3D block."""
    # Top diamond shifted up by h
    t_top = (cx, cy - ry - h)
    t_right = (cx + rx, cy - h)
    t_bot = (cx, cy + ry - h)
    t_left = (cx - rx, cy - h)

    # Bottom diamond
    b_right = (cx + rx, cy)
    b_bot = (cx, cy + ry)
    b_left = (cx - rx, cy)

    def pts(ps):
        return " ".join(f"{x:.1f},{y:.1f}" for x, y in ps)

    parts = [
        f'<polygon points="{pts([t_left, t_bot, b_bot, b_left])}" fill="{color_left}"/>',
        f'<polygon points="{pts([t_bot, t_right, b_right, b_bot])}" fill="{color_right}"/>',
        f'<polygon points="{pts([t_top, t_right, t_bot, t_left])}" fill="{color_top}"/>',
    ]
    return "\n".join(parts)


def shade_hex(hex_color, factor):
    hex_color = hex_color.lstrip("#")
    r = max(0, min(255, int(int(hex_color[0:2], 16) * factor)))
    g = max(0, min(255, int(int(hex_color[2:4], 16) * factor)))
    b = max(0, min(255, int(int(hex_color[4:6], 16) * factor)))
    return f"#{r:02x}{g:02x}{b:02x}"


def generate_metrics_dashboard_svg(viewer, commit_dates):
    # Aggregate real metrics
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

    # Languages across non-fork repos
    lang_sizes = defaultdict(int)
    lang_colors = {}
    fallback_colors = {
        "C++": "#f34b7d",
        "C": "#555555",
        "Python": "#3572A5",
        "PowerShell": "#012456",
        "Assembly": "#6E4C13",
        "Linker Script": "#8b949e",
        "HTML": "#e34c26",
        "CMake": "#DA3434",
        "CSS": "#663399",
    }
    for r in own_repos:
        for edge in r["languages"]["edges"]:
            name = edge["node"]["name"]
            lang_sizes[name] += edge["size"]
            lang_colors[name] = edge["node"]["color"] or fallback_colors.get(name, "#8b949e")

    total_bytes = sum(lang_sizes.values()) or 1
    top_langs = sorted(lang_sizes.items(), key=lambda kv: kv[1], reverse=True)[:6]

    # Commit hours in UTC+2
    hour_counts = Counter()
    for ds in commit_dates:
        try:
            dt = datetime.fromisoformat(ds.replace("Z", "+00:00")) + timedelta(hours=TZ_OFFSET_HOURS)
            hour_counts[dt.hour] += 1
        except ValueError:
            pass
    max_hour = max(hour_counts.values()) if hour_counts else 1

    # Streak calculation from calendar days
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

    # Isometric 3D contribution calendar: take last 26 weeks for clean crisp layout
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
            # Scale height subtly by exact count when > 0
            h = base_h if cnt == 0 else min(34.0, 7.0 + math.log1p(cnt) * 10.5)
            # Isometric grid projection
            cx = origin_x + (wi - di) * (rx + 0.8)
            cy = origin_y + (wi + di) * (ry + 0.55)
            iso_cubes_svg.append(iso_cube(cx, cy, h, c_top, c_left, c_right, rx=rx, ry=ry))

    # Build hourly bar chart SVG (24 hours)
    bars_svg = []
    bar_x0 = 36
    bar_y_base = 304
    bar_max_h = 58
    bar_step = 16.5
    for h in range(24):
        c = hour_counts.get(h, 0)
        bh = max(3, int((c / max_hour) * bar_max_h)) if c > 0 else 2
        bx = bar_x0 + h * bar_step
        fill = "#39d353" if c > 0 else "#21262d"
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

    # Build Most Used Languages stacked bar + legend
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

    # Engineering Focus Radar Chart (homage to Screenshot #2's green 4-axis diamond radar!)
    rcx, rcy, rr = 704, 404, 46
    axes = [
        ("C++20 / Systems", 0.96, 0, -1),    # Top
        ("Emulation", 0.92, 1, 0),            # Right
        ("Local AI", 0.68, 0, 1),             # Bottom
        ("Bare-Metal", 0.94, -1, 0),          # Left
    ]
    radar_pts = []
    radar_dots = []
    for label, val, dx, dy in axes:
        px = rcx + dx * rr * val
        py = rcy + dy * rr * val
        radar_pts.append(f"{px:.1f},{py:.1f}")
        radar_dots.append(f'<circle cx="{px:.1f}" cy="{py:.1f}" r="3.4" fill="#e6edf3" stroke="#39d353" stroke-width="1.8"/>')

    # Activity squares bar (top-middle like ref #1, aligned cleanly to right of header)
    mini_squares = []
    recent_14 = all_days[-14:]
    for i, d in enumerate(recent_14):
        c_top = level_palette.get(d["contributionLevel"], level_palette["NONE"])[0]
        mini_squares.append(
            f'<rect x="{274 + i * 11.5:.1f}" y="35" width="8.5" height="8.5" rx="2" fill="{c_top}"/>'
        )

    svg = f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 940 498" width="940" height="498" role="img" aria-label="JaverHEyGG GitHub Metrics Dashboard">
  <defs>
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
    </style>
  </defs>

  <!-- Outer Dark GitHub Card -->
  <rect width="940" height="498" rx="14" fill="#0d1117" stroke="#30363d" stroke-width="1.2"/>

  <!-- Subtle column divider -->
  <line x1="464" y1="24" x2="464" y2="474" stroke="#21262d" stroke-width="1"/>

  <!-- LEFT COLUMN: Header & Metrics (Screenshot #1 aesthetic) -->
  <circle cx="48" cy="48" r="14" fill="#161b22" stroke="#39d353" stroke-width="1.5"/>
  <text x="48" y="53" class="mono" font-size="13" font-weight="700" fill="#39d353" text-anchor="middle">J</text>
  <text x="72" y="45" class="sans" font-size="18" font-weight="700" fill="#58a6ff">{DISPLAY_NAME}</text>
  <text x="72" y="63" class="mono" font-size="10.5" fill="#8b949e">@{USERNAME} · Joined {years_on_gh}y ago</text>

  <!-- Recent 14-day spark strip -->
  {''.join(mini_squares)}
  <text x="434" y="62" class="sans" font-size="10" fill="#8b949e" text-anchor="end">{len(own_repos)} original repositories</text>

  <!-- Core Stats 2x3 Grid -->
  <g class="sans" font-size="12.5" fill="#c9d1d9">
    <text x="36" y="114"><tspan fill="#58a6ff" font-weight="700">{total_repos}</tspan> <tspan fill="#8b949e">Repositories</tspan></text>
    <text x="242" y="114"><tspan fill="#39d353" font-weight="700">{total_contribs}</tspan> <tspan fill="#8b949e">Yearly Contributions</tspan></text>

    <text x="36" y="138"><tspan fill="#e6edf3" font-weight="700">{len(commit_dates)}</tspan> <tspan fill="#8b949e">Tracked Commits</tspan></text>
    <text x="242" y="138"><tspan fill="#e6edf3" font-weight="700">{longest_streak}d</tspan> <tspan fill="#8b949e">Best Streak ({active_days} active days)</tspan></text>

    <text x="36" y="162"><tspan fill="#e6edf3" font-weight="700">{total_stars}</tspan> <tspan fill="#8b949e">Stargazers ·</tspan> <tspan fill="#e6edf3" font-weight="700">{total_forks}</tspan> <tspan fill="#8b949e">Forks</tspan></text>
    <text x="242" y="162"><tspan fill="#e6edf3" font-weight="700">{followers}</tspan> <tspan fill="#8b949e">Followers · MIT License</tspan></text>
  </g>

  <line x1="36" y1="184" x2="436" y2="184" stroke="#21262d" stroke-width="1"/>

  <!-- Commit Activity per Hour of Day (Screenshot #1 middle left) -->
  <text x="36" y="210" class="sans" font-size="13.5" font-weight="600" fill="#58a6ff">Commit activity by time of day</text>
  <text x="436" y="210" class="mono" font-size="10.5" fill="#6e7681" text-anchor="end">UTC+{TZ_OFFSET_HOURS}</text>
  {''.join(bars_svg)}

  <line x1="36" y1="340" x2="436" y2="340" stroke="#21262d" stroke-width="1"/>

  <!-- Most Used Languages (Screenshot #1 bottom right) -->
  <text x="36" y="366" class="sans" font-size="13.5" font-weight="600" fill="#58a6ff">Most used languages</text>
  <text x="436" y="366" class="mono" font-size="10.5" fill="#6e7681" text-anchor="end">{total_bytes / 1024:.0f} KB analyzed</text>
  <rect x="{lang_bar_x}" y="{lang_bar_y}" width="{lang_bar_w}" height="{lang_bar_h}" rx="5" fill="#21262d"/>
  <g clip-path="url(#langClip)">
    {''.join(lang_rects)}
  </g>
  {''.join(lang_legend)}

  <!-- RIGHT COLUMN: Isometric 3D Contributions Calendar (Screenshot #1 top right) -->
  <text x="492" y="45" class="sans" font-size="14" font-weight="600" fill="#58a6ff">Isometric contributions calendar</text>
  <text x="912" y="45" class="mono" font-size="10.5" fill="#39d353" text-anchor="end">Last 26 weeks</text>

  <!-- 3D Isometric Grid -->
  <g>
    {''.join(iso_cubes_svg)}
  </g>

  <!-- Legend for isometric calendar -->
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

  <!-- RIGHT BOTTOM: Engineering Focus Radar (Screenshot #2 green radar homage) -->
  <text x="492" y="306" class="sans" font-size="13.5" font-weight="600" fill="#58a6ff">Engineering focus overview</text>
  <text x="912" y="306" class="mono" font-size="10" fill="#6e7681" text-anchor="end">SYSTEMS RADAR</text>

  <!-- Radar Axes & Rings -->
  <g>
    <polygon points="{rcx},{rcy - rr} {rcx + rr},{rcy} {rcx},{rcy + rr} {rcx - rr},{rcy}" fill="none" stroke="#21262d" stroke-width="1"/>
    <polygon points="{rcx},{rcy - rr*0.55:.1f} {rcx + rr*0.55:.1f},{rcy} {rcx},{rcy + rr*0.55:.1f} {rcx - rr*0.55:.1f},{rcy}" fill="none" stroke="#21262d" stroke-width="1" stroke-dasharray="3 3"/>
    <line x1="{rcx}" y1="{rcy - rr - 6}" x2="{rcx}" y2="{rcy + rr + 6}" stroke="#238636" stroke-width="1.4" opacity="0.8"/>
    <line x1="{rcx - rr - 6}" y1="{rcy}" x2="{rcx + rr + 6}" y2="{rcy}" stroke="#238636" stroke-width="1.4" opacity="0.8"/>

    <!-- Filled Radar Polygon -->
    <polygon points="{' '.join(radar_pts)}" fill="#26a641" fill-opacity="0.34" stroke="#39d353" stroke-width="2" filter="url(#radarGlow)"/>
    {''.join(radar_dots)}

    <!-- Axis Labels -->
    <text x="{rcx}" y="{rcy - rr - 14}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="middle">96% C++20 / Systems</text>
    <text x="{rcx + rr + 14}" y="{rcy + 4}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="start">92% Emulation</text>
    <text x="{rcx}" y="{rcy + rr + 22}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="middle">68% Local AI</text>
    <text x="{rcx - rr - 14}" y="{rcy + 4}" class="mono" font-size="10.5" fill="#c9d1d9" text-anchor="end">94% Bare-Metal</text>
  </g>
</svg>
"""
    (ASSETS / "metrics-dashboard.svg").write_text(svg.strip() + "\n", encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--refresh", action="store_true", help="Fetch fresh data via gh CLI")
    args = parser.parse_args()

    viewer, commits = load_cached_or_fetch(args.refresh)
    generate_banner_svg()
    generate_about_chip_svg()
    generate_footer_svg()
    generate_metrics_dashboard_svg(viewer, commits)
    print(f"Generated 4 SVG assets in {ASSETS}")


if __name__ == "__main__":
    main()
