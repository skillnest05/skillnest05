"""Cyber-Arcade Synthgrid SVG builders (pure Python stdlib, GitHub-safe)."""

from __future__ import annotations

import html
import re
import urllib.parse

BG_CANVAS = "#090414"
BG_SURFACE = "#140928"
BG_PANEL = "#0e0620"
BORDER_GRID = "#2d1759"
VIOLET = "#a855f7"
MAGENTA = "#ec4899"
AMBER = "#f59e0b"
CYAN = "#22d3ee"
GREEN = "#10b981"
TEXT_PRIMARY = "#f8fafc"
TEXT_SECONDARY = "#cbd5e1"
TEXT_MUTED = "#94a3b8"

FONT_SANS = "system-ui, -apple-system, 'Segoe UI', Roboto, Helvetica, Arial, sans-serif"
FONT_MONO = "ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', monospace"

_HEX_COLOR_RE = re.compile(r"^#[0-9a-fA-F]{6}$")

_REDUCED_MOTION_CSS = (
    "@media (prefers-reduced-motion: reduce) {\n"
    "  * { animation: none !important; transition: none !important; }\n"
    "}"
)


def _esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def _truncate(value: object, max_len: int) -> str:
    text = str(value)
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + "..."


def _safe_hex(color: object, fallback: str = VIOLET) -> str:
    candidate = str(color or "").strip()
    if _HEX_COLOR_RE.fullmatch(candidate):
        return candidate
    return fallback


def _safe_int(value: object, default: int = 0) -> int:
    if isinstance(value, bool):
        return default
    try:
        return int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default


def _extract_host(url: object) -> str:
    raw = str(url or "").strip()
    if not raw:
        return ""
    parsed = urllib.parse.urlparse(raw)
    if parsed.netloc:
        return parsed.netloc
    return raw


def _corner_reticles(x: int, y: int, w: int, h: int, color: str, size: int = 12) -> str:
    x2 = x + w
    y2 = y + h
    return (
        f'<g stroke="{color}" stroke-width="2" fill="none" stroke-linecap="square" opacity="0.88">'
        f'<path d="M {x} {y + size} L {x} {y} L {x + size} {y}" />'
        f'<path d="M {x2 - size} {y} L {x2} {y} L {x2} {y + size}" />'
        f'<path d="M {x} {y2 - size} L {x} {y2} L {x + size} {y2}" />'
        f'<path d="M {x2 - size} {y2} L {x2} {y2} L {x2} {y2 - size}" />'
        f"</g>"
    )


def _wrap_svg(width: int, height: int, title: str, css: str, defs: str, body: str) -> str:
    safe_title = _esc(title)
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
        f'width="{width}" height="{height}" role="img" aria-label="{safe_title}">\n'
        f"  <title>{safe_title}</title>\n"
        f"  <defs>\n{defs}\n  </defs>\n"
        f"  <style>\n{_REDUCED_MOTION_CSS}\n{css}\n  </style>\n"
        f"{body}\n"
        f"</svg>\n"
    )


def _pixel_runner_group(x: int, y: int, cls: str = "") -> str:
    class_attr = f' class="{cls}"' if cls else ""
    return (
        f'<g{class_attr} transform="translate({x}, {y})">'
        f'<rect x="-14" y="10" width="12" height="4" rx="1" fill="{MAGENTA}" opacity="0.78" />'
        f'<rect x="-22" y="15" width="10" height="3" rx="1" fill="{CYAN}" opacity="0.65" />'
        f'<rect x="2" y="0" width="14" height="11" rx="2" fill="{AMBER}" />'
        f'<rect x="9" y="3" width="7" height="4" rx="1" fill="{CYAN}" />'
        f'<rect x="0" y="11" width="16" height="12" rx="2" fill="{MAGENTA}" />'
        f'<rect x="4" y="13" width="8" height="6" rx="1" fill="{VIOLET}" />'
        f'<rect x="2" y="23" width="5" height="7" rx="1" fill="{CYAN}" />'
        f'<rect x="10" y="23" width="5" height="7" rx="1" fill="{AMBER}" />'
        f"</g>"
    )


def build_hero_banner_svg(
    owner: str,
    project_count: int = 4,
    arcade_url: str = "https://skillnest-arcade.vercel.app",
) -> str:
    """Build the 1200x320 Cyber-Arcade Synthgrid hero banner SVG."""
    safe_owner = _esc(_truncate(owner, 24))
    safe_arcade_host = _esc(_truncate(_extract_host(arcade_url), 32))
    safe_count = max(0, _safe_int(project_count, 4))

    defs = f"""    <linearGradient id="hero-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#090414" />
      <stop offset="55%" stop-color="#15082d" />
      <stop offset="100%" stop-color="#0b0519" />
    </linearGradient>
    <linearGradient id="synth-sun" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{AMBER}" />
      <stop offset="52%" stop-color="{MAGENTA}" />
      <stop offset="100%" stop-color="{VIOLET}" />
    </linearGradient>
    <linearGradient id="hero-accent-line" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CYAN}" />
      <stop offset="50%" stop-color="{MAGENTA}" />
      <stop offset="100%" stop-color="{AMBER}" />
    </linearGradient>
    <pattern id="hero-scanlines" width="4" height="4" patternUnits="userSpaceOnUse">
      <rect width="4" height="2" fill="#000000" fill-opacity="0.16" />
    </pattern>
    <clipPath id="sun-clip">
      <circle cx="980" cy="166" r="82" />
    </clipPath>"""

    css = """    @keyframes ledPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.48; }
    }
    @keyframes sunGlow {
      0%, 100% { opacity: 0.88; }
      50% { opacity: 1; }
    }
    @keyframes eqBar {
      0%, 100% { transform: scaleY(0.58); }
      50% { transform: scaleY(1); }
    }
    @keyframes scanSweep {
      0% { transform: translateY(0px); opacity: 0.08; }
      50% { transform: translateY(250px); opacity: 0.16; }
      100% { transform: translateY(0px); opacity: 0.08; }
    }
    .led { animation: ledPulse 2.2s ease-in-out infinite; }
    .sun-disc { animation: sunGlow 4s ease-in-out infinite; }
    .scan-beam { animation: scanSweep 7s linear infinite; }
    .eq { transform-box: fill-box; transform-origin: bottom; }
    .eq1 { animation: eqBar 1.1s ease-in-out infinite; }
    .eq2 { animation: eqBar 1.4s ease-in-out 0.2s infinite; }
    .eq3 { animation: eqBar 0.95s ease-in-out 0.4s infinite; }
    .eq4 { animation: eqBar 1.3s ease-in-out 0.1s infinite; }
    .eq5 { animation: eqBar 1.05s ease-in-out 0.3s infinite; }
    .eq6 { animation: eqBar 1.5s ease-in-out 0.5s infinite; }"""

    # Perspective synthgrid lines across bottom floor
    grid_lines = []
    for gx in range(-240, 1450, 90):
        grid_lines.append(
            f'<line x1="600" y1="210" x2="{gx}" y2="312" stroke="{VIOLET}" stroke-width="1" opacity="0.22" />'
        )
    for gy in (224, 240, 260, 284, 306):
        grid_lines.append(
            f'<line x1="12" y1="{gy}" x2="1188" y2="{gy}" stroke="{MAGENTA}" stroke-width="1" opacity="0.16" />'
        )

    # Synthwave sun slices
    sun_slices = "".join(
        f'<rect x="890" y="{y_pos}" width="180" height="{h_px}" fill="{BG_CANVAS}" />'
        for y_pos, h_px in ((170, 4), (182, 5), (196, 6), (212, 8), (230, 10))
    )

    chips = [
        ("PYTHON", AMBER, 44, 248, 86),
        ("TYPESCRIPT", CYAN, 140, 248, 114),
        ("NEXT.JS", VIOLET, 264, 248, 92),
        ("FASTAPI", MAGENTA, 366, 248, 92),
        ("PHP / MYSQL", GREEN, 468, 248, 118),
    ]
    chip_svg = "".join(
        f'<g transform="translate({cx}, {cy})">'
        f'<rect x="0" y="0" width="{cw}" height="28" rx="6" fill="{BG_PANEL}" stroke="{col}" stroke-width="1.2" opacity="0.95" />'
        f'<circle cx="14" cy="14" r="3.5" fill="{col}" />'
        f'<text x="24" y="18" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">{lbl}</text>'
        f"</g>"
        for lbl, col, cx, cy, cw in chips
    )

    eq_bars = "".join(
        f'<rect class="eq eq{(idx % 6) + 1}" x="{882 + idx * 18}" y="{218 - h}" width="11" height="{h}" rx="2" fill="{col}" opacity="0.92" />'
        for idx, (h, col) in enumerate(
            [
                (28, CYAN),
                (44, VIOLET),
                (34, MAGENTA),
                (52, AMBER),
                (38, GREEN),
                (48, CYAN),
                (30, MAGENTA),
                (42, VIOLET),
                (56, AMBER),
                (32, GREEN),
            ]
        )
    )

    body = f"""  <rect x="2" y="2" width="1196" height="316" rx="16" fill="url(#hero-bg)" stroke="{BORDER_GRID}" stroke-width="2" />
  <g>{"".join(grid_lines)}</g>
  <g class="sun-disc" clip-path="url(#sun-clip)">
    <circle cx="980" cy="166" r="82" fill="url(#synth-sun)" opacity="0.88" />
    {sun_slices}
  </g>
  <rect x="12" y="12" width="1176" height="296" rx="12" fill="url(#hero-scanlines)" opacity="0.45" />
  <rect class="scan-beam" x="14" y="22" width="1172" height="14" fill="url(#hero-accent-line)" opacity="0.08" />

  <!-- Top OS Telemetry Chrome -->
  <rect x="20" y="18" width="1160" height="36" rx="8" fill="{BG_PANEL}" stroke="{BORDER_GRID}" stroke-width="1" opacity="0.92" />
  <circle class="led" cx="38" cy="36" r="5" fill="{GREEN}" />
  <text x="52" y="40" fill="{CYAN}" font-family="{FONT_MONO}" font-size="12" font-weight="700" letter-spacing="1.2">SKILLNEST OS // v2026.12</text>
  <text x="262" y="40" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11.5">PLAYER 1: @{safe_owner} · JAIPUR, IN</text>

  <g transform="translate(964, 23)">
    <rect x="0" y="0" width="204" height="26" rx="6" fill="{BG_SURFACE}" stroke="{AMBER}" stroke-width="1.4" />
    <circle class="led" cx="15" cy="13" r="3.5" fill="{AMBER}" />
    <text x="27" y="17" fill="{AMBER}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="0.8">HIRE / COLLAB (EMAIL) ↗</text>
  </g>

  <!-- Primary Hero Typography -->
  <rect x="44" y="74" width="388" height="24" rx="5" fill="{BG_SURFACE}" stroke="{VIOLET}" stroke-width="1" />
  <text x="56" y="90" fill="{CYAN}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1.3">FULL-STACK ENGINEER · AI &amp; SYSTEMS ARCHITECT</text>

  <text x="44" y="152" fill="{TEXT_PRIMARY}" font-family="{FONT_SANS}" font-size="48" font-weight="800" letter-spacing="1.5">DHEERAJ TOLANI</text>
  <rect x="44" y="164" width="416" height="4" rx="2" fill="url(#hero-accent-line)" />

  <text x="44" y="196" fill="{TEXT_SECONDARY}" font-family="{FONT_SANS}" font-size="17" font-weight="500">Building real-time data pipelines, semantic AI evaluators &amp; gov-grade middleware.</text>
  <text x="44" y="222" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="12.5">4 PRODUCTION STAGES · 60FPS PLAYABLE ARCADE ({safe_arcade_host})</text>

  {chip_svg}

  <!-- Right Telemetry Cabinet Module -->
  <rect x="854" y="76" width="302" height="198" rx="12" fill="{BG_PANEL}" fill-opacity="0.86" stroke="{VIOLET}" stroke-width="1.5" />
  <text x="874" y="100" fill="{MAGENTA}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1">SYNTH TELEMETRY // READY</text>
  <text x="874" y="122" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="15" font-weight="700">{safe_count} FEATURED BUILDS</text>
  <text x="874" y="142" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11">GITHUB + VERCEL + RENDER + RAILWAY</text>
  <line x1="874" y1="154" x2="1136" y2="154" stroke="{BORDER_GRID}" stroke-width="1" />
  {eq_bars}
  <rect x="874" y="224" width="262" height="34" rx="6" fill="{BG_SURFACE}" stroke="{BORDER_GRID}" stroke-width="1" />
  {_pixel_runner_group(904, 226)}
  <text x="932" y="245" fill="{CYAN}" font-family="{FONT_MONO}" font-size="10.8" font-weight="700">SCROLL DOWN TO PLAY CABINET ↓</text>

  {_corner_reticles(10, 10, 1180, 300, CYAN, 14)}"""

    return _wrap_svg(
        1200,
        320,
        f"SkillNest OS Hero Banner — Dheeraj Tolani (@{owner})",
        css,
        defs,
        body,
    )


def build_stage_card_svg(project: dict, stats: dict | None, owner: str) -> str:
    """Build a 580x230 Cyber-Arcade Stage card SVG for a featured project."""
    accent = _safe_hex(project.get("accent"), VIOLET)
    stage = _esc(_truncate(project.get("stage", "01"), 6))
    repo = _esc(_truncate(project.get("repo", "repo"), 28))
    title = _esc(_truncate(project.get("title", "Project"), 28))
    subtitle = _esc(_truncate(project.get("subtitle", ""), 46))
    stack_label = _esc(_truncate(project.get("stackLabel", "FULL STACK"), 28))
    safe_owner = _esc(_truncate(owner, 24))

    # Build sparkline points varied cleanly by stage index
    stage_seed = sum(ord(c) for c in str(project.get("stage", "01"))) % 4
    wave_presets = [
        [(0, 44), (20, 34), (40, 38), (60, 18), (80, 24), (100, 10), (120, 16)],
        [(0, 40), (20, 22), (40, 30), (60, 14), (80, 26), (100, 8), (120, 12)],
        [(0, 46), (20, 36), (40, 20), (60, 24), (80, 12), (100, 18), (120, 9)],
        [(0, 42), (20, 28), (40, 34), (60, 16), (80, 20), (100, 12), (120, 14)],
    ]
    pts = wave_presets[stage_seed]
    polyline_pts = " ".join(f"{424 + px},{92 + py}" for px, py in pts)
    area_pts = f"424,148 {polyline_pts} 544,148"
    end_x = 424 + pts[-1][0]
    end_y = 92 + pts[-1][1]

    # Telemetry badges from live GitHub API or offline fallback
    if stats is not None:
        stars = max(0, _safe_int(stats.get("stargazers_count"), 0))
        lang_raw = stats.get("language")
        pushed_raw = stats.get("pushed_at")
        badge_1 = f"★ {stars}"
        badge_2 = _esc(_truncate(lang_raw, 14)) if lang_raw else "REPO"
        badge_3 = f"SYNC {_esc(str(pushed_raw)[:10])}" if pushed_raw else "LIVE STATS"
    else:
        badge_1 = "★ REPO"
        badge_2 = "VERIFIED"
        badge_3 = "SOURCE CODE"

    defs = f"""    <linearGradient id="card-bg-{stage}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{BG_SURFACE}" />
      <stop offset="100%" stop-color="{BG_PANEL}" />
    </linearGradient>
    <linearGradient id="spark-fill-{stage}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.34" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.02" />
    </linearGradient>"""

    css = """    @keyframes beaconPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .beacon { animation: beaconPulse 2s ease-in-out infinite; }"""

    body = f"""  <rect x="2" y="2" width="576" height="226" rx="14" fill="url(#card-bg-{stage})" stroke="{BORDER_GRID}" stroke-width="2" />
  <rect x="2" y="2" width="576" height="5" rx="3" fill="{accent}" />

  <!-- Top Stage Header -->
  <rect x="22" y="22" width="102" height="26" rx="6" fill="{BG_CANVAS}" stroke="{accent}" stroke-width="1.3" />
  <text x="33" y="39" fill="{accent}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700" letter-spacing="1">STAGE {stage}</text>

  <rect x="282" y="22" width="66" height="24" rx="5" fill="{BG_CANVAS}" stroke="{BORDER_GRID}" stroke-width="1" />
  <text x="315" y="38" text-anchor="middle" fill="{AMBER}" font-family="{FONT_MONO}" font-size="11" font-weight="700">{badge_1}</text>

  <rect x="356" y="22" width="90" height="24" rx="5" fill="{BG_CANVAS}" stroke="{BORDER_GRID}" stroke-width="1" />
  <text x="401" y="38" text-anchor="middle" fill="{CYAN}" font-family="{FONT_MONO}" font-size="11" font-weight="700">{badge_2}</text>

  <rect x="454" y="22" width="104" height="24" rx="5" fill="{BG_CANVAS}" stroke="{BORDER_GRID}" stroke-width="1" />
  <text x="506" y="38" text-anchor="middle" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="9.5" font-weight="700">{badge_3}</text>

  <!-- Main Title & Subtitle -->
  <text x="24" y="96" fill="{TEXT_PRIMARY}" font-family="{FONT_SANS}" font-size="30" font-weight="800" letter-spacing="0.4">{title}</text>
  <text x="24" y="126" fill="{TEXT_SECONDARY}" font-family="{FONT_SANS}" font-size="13.5" font-weight="500">{subtitle}</text>
  <text x="24" y="152" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11.5">github.com/{safe_owner}/{repo}</text>

  <!-- Right Sparkline Telemetry Panel -->
  <rect x="412" y="72" width="146" height="86" rx="8" fill="{BG_CANVAS}" stroke="{BORDER_GRID}" stroke-width="1" />
  <text x="422" y="88" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="0.8">TELEMETRY PULSE</text>
  <polygon points="{area_pts}" fill="url(#spark-fill-{stage})" />
  <polyline points="{polyline_pts}" fill="none" stroke="{accent}" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" />
  <circle class="beacon" cx="{end_x}" cy="{end_y}" r="4.5" fill="{accent}" />

  <!-- Bottom Strip -->
  <line x1="22" y1="174" x2="558" y2="174" stroke="{BORDER_GRID}" stroke-width="1" />
  <rect x="22" y="185" width="218" height="26" rx="6" fill="{BG_CANVAS}" stroke="{accent}" stroke-width="1" opacity="0.95" />
  <circle class="beacon" cx="36" cy="198" r="3.5" fill="{accent}" />
  <text x="48" y="202" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="11" font-weight="700">{stack_label}</text>

  <text x="556" y="202" text-anchor="end" fill="{accent}" font-family="{FONT_MONO}" font-size="12" font-weight="700">VIEW REPOSITORY ↗</text>

  {_corner_reticles(10, 10, 560, 210, accent, 10)}"""

    return _wrap_svg(
        580,
        230,
        f"Stage {project.get('stage', '01')}: {project.get('title', 'Project')}",
        css,
        defs,
        body,
    )


def build_stage_live_svg(project: dict) -> str:
    """Build a 580x56 clickable live deployment pill SVG for a featured project."""
    accent = _safe_hex(project.get("accent"), VIOLET)
    stage = _esc(_truncate(project.get("stage", "01"), 6))
    host = _esc(_truncate(_extract_host(project.get("liveUrl", "")), 34))

    defs = f"""    <linearGradient id="live-bg-{stage}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{BG_PANEL}" />
      <stop offset="100%" stop-color="{BG_SURFACE}" />
    </linearGradient>"""

    css = """    @keyframes liveDot {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .live-dot { animation: liveDot 1.8s ease-in-out infinite; }"""

    body = f"""  <rect x="2" y="2" width="576" height="52" rx="10" fill="url(#live-bg-{stage})" stroke="{BORDER_GRID}" stroke-width="1.8" />
  <rect x="2" y="2" width="6" height="52" rx="3" fill="{accent}" />
  <circle class="live-dot" cx="26" cy="28" r="5" fill="{GREEN}" />
  <text x="42" y="24" fill="{GREEN}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700" letter-spacing="0.9">LIVE DEPLOYMENT</text>
  <text x="42" y="40" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="12">{host}</text>

  <rect x="410" y="11" width="152" height="34" rx="7" fill="{BG_CANVAS}" stroke="{accent}" stroke-width="1.4" />
  <text x="486" y="32" text-anchor="middle" fill="{accent}" font-family="{FONT_MONO}" font-size="12" font-weight="700">LAUNCH APP ↗</text>"""

    return _wrap_svg(
        580,
        56,
        f"Live Deployment — {project.get('title', 'Project')}",
        css,
        defs,
        body,
    )


def build_commit_horizon_svg(
    bars: list[int],
    owner: str,
    arcade_url: str = "https://skillnest-arcade.vercel.app",
) -> str:
    """Build the 1200x220 Commit Horizon animated skyline SVG."""
    normalized = [max(0, _safe_int(b, 0)) for b in (bars or [])]
    if len(normalized) < 32:
        normalized = [0] * (32 - len(normalized)) + normalized
    elif len(normalized) > 32:
        normalized = normalized[-32:]

    total = sum(normalized)
    peak = max(normalized) if normalized else 0
    scale_max = max(peak, 1)

    safe_owner = _esc(_truncate(owner, 24))
    safe_host = _esc(_truncate(_extract_host(arcade_url), 32))

    defs = f"""    <linearGradient id="horizon-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#090414" />
      <stop offset="100%" stop-color="#140928" />
    </linearGradient>
    <linearGradient id="rail-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{CYAN}" />
      <stop offset="50%" stop-color="{VIOLET}" />
      <stop offset="100%" stop-color="{MAGENTA}" />
    </linearGradient>"""

    css = """    @keyframes runnerGlide {
      0% { transform: translate(0px, 0px); }
      18% { transform: translate(185px, -28px); }
      35% { transform: translate(370px, 0px); }
      52% { transform: translate(555px, -32px); }
      72% { transform: translate(760px, 0px); }
      88% { transform: translate(920px, -22px); }
      100% { transform: translate(0px, 0px); }
    }
    @keyframes cubeBob {
      0%, 100% { transform: translateY(0px); opacity: 0.92; }
      50% { transform: translateY(-5px); opacity: 1; }
    }
    @keyframes pillarPulse {
      0%, 100% { opacity: 0.88; }
      50% { opacity: 1; }
    }
    .runner-track { animation: runnerGlide 11s ease-in-out infinite; }
    .cube { animation: cubeBob 2.1s ease-in-out infinite; }
    .pillar { animation: pillarPulse 3.2s ease-in-out infinite; }"""

    pillar_svgs = []
    baseline_y = 178
    max_height = 96
    for idx, val in enumerate(normalized):
        px = 42 + idx * 35
        ratio = val / scale_max
        bar_h = 8 if val == 0 else max(12, int(round(12 + ratio * (max_height - 12))))
        py = baseline_y - bar_h
        if val == 0:
            col = "#28154d"
            cap = "#4c2889"
        elif ratio >= 0.7:
            col = MAGENTA
            cap = AMBER
        elif ratio >= 0.35:
            col = GREEN
            cap = CYAN
        else:
            col = VIOLET
            cap = CYAN
        delay = (idx % 6) * 0.25
        pillar_svgs.append(
            f'<g class="pillar" style="animation-delay: {delay:.2f}s">'
            f'<rect x="{px}" y="{py}" width="24" height="{bar_h}" rx="3" fill="{col}" opacity="0.78" />'
            f'<rect x="{px}" y="{py}" width="24" height="3" rx="1" fill="{cap}" />'
            f"</g>"
        )

    cubes = "".join(
        f'<g class="cube" transform="translate({cx}, {cy})">'
        f'<polygon points="0,-8 8,0 0,8 -8,0" fill="{GREEN}" stroke="{CYAN}" stroke-width="1.2" />'
        f"</g>"
        for cx, cy in ((265, 118), (580, 106), (895, 120))
    )

    body = f"""  <rect x="2" y="2" width="1196" height="216" rx="14" fill="url(#horizon-bg)" stroke="{BORDER_GRID}" stroke-width="2" />

  <!-- Top Telemetry Header -->
  <text x="38" y="34" fill="{CYAN}" font-family="{FONT_MONO}" font-size="13" font-weight="700" letter-spacing="1.2">COMMIT HORIZON // CONTRIBUTION SKYLINE</text>
  <text x="38" y="54" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11.5">@{safe_owner} · WINDOW TOTAL: {total:,} CONTRIBUTIONS · PEAK BAR: {peak}</text>

  <rect x="936" y="18" width="228" height="34" rx="8" fill="{BG_PANEL}" stroke="{MAGENTA}" stroke-width="1.4" />
  <text x="1050" y="39" text-anchor="middle" fill="{MAGENTA}" font-family="{FONT_MONO}" font-size="12" font-weight="700">▶ RUN THIS SKYLINE ↗</text>

  <!-- Subtle Horizon Grid -->
  <line x1="36" y1="98" x2="1164" y2="98" stroke="{BORDER_GRID}" stroke-width="1" stroke-dasharray="4 6" opacity="0.55" />
  <line x1="36" y1="138" x2="1164" y2="138" stroke="{BORDER_GRID}" stroke-width="1" stroke-dasharray="4 6" opacity="0.55" />

  <!-- 32 Contribution Skyline Pillars -->
  {"".join(pillar_svgs)}

  <!-- Neon Ground Rail -->
  <rect x="34" y="178" width="1132" height="3" rx="1.5" fill="url(#rail-grad)" />

  <!-- Collectible Commit Cubes + Animated Cyber Runner (visible at t=0s) -->
  {cubes}
  {_pixel_runner_group(100, 146, cls="runner-track")}

  <text x="38" y="202" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="10.5">60FPS HTML5 ENGINE: DODGE MERGE CONFLICTS · COLLECT GREEN COMMITS · {safe_host}</text>
  {_corner_reticles(10, 10, 1180, 200, VIOLET, 12)}"""

    return _wrap_svg(
        1200,
        220,
        f"Commit Horizon Contribution Skyline — @{owner}",
        css,
        defs,
        body,
    )


def build_arcade_cabinet_svg(
    leaderboard: dict,
    arcade_url: str = "https://skillnest-arcade.vercel.app",
) -> str:
    """Build the 1200x360 Commit Runner Hall of Fame Top-5 Arcade Cabinet SVG."""
    entries = list((leaderboard or {}).get("entries", []))[:5]
    updated_raw = str((leaderboard or {}).get("updatedAt", "")).strip()
    updated_date = _esc(updated_raw[:10]) if updated_raw else "LIVE"
    safe_host = _esc(_truncate(_extract_host(arcade_url), 34))

    if entries:
        top_handle = _esc(_truncate(entries[0].get("handle", "skillnest05"), 22))
        top_score = max(0, _safe_int(entries[0].get("score"), 0))
        target_text = f"TARGET TO BEAT: @{top_handle} ({top_score:,} PTS)"
    else:
        target_text = "OPEN CABINET — SET THE FIRST HIGH SCORE"

    defs = f"""    <linearGradient id="cabinet-bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#090414" />
      <stop offset="60%" stop-color="#140928" />
      <stop offset="100%" stop-color="#0d051d" />
    </linearGradient>
    <linearGradient id="play-btn-grad" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{MAGENTA}" />
      <stop offset="100%" stop-color="{VIOLET}" />
    </linearGradient>"""

    css = """    @keyframes ctaPulse {
      0%, 100% { opacity: 0.94; }
      50% { opacity: 1; }
    }
    @keyframes crtBlink {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.55; }
    }
    @keyframes miniHop {
      0%, 100% { transform: translate(0px, 0px); }
      50% { transform: translate(28px, -16px); }
    }
    .play-cta { animation: ctaPulse 2s ease-in-out infinite; }
    .crt-led { animation: crtBlink 1.8s ease-in-out infinite; }
    .mini-runner { animation: miniHop 2.8s ease-in-out infinite; }"""

    rank_colors = [AMBER, CYAN, MAGENTA, VIOLET, VIOLET]
    rows_svg = []
    for idx in range(5):
        row_y = 84 + idx * 48
        rank_label = f"#0{idx + 1}"
        rank_col = rank_colors[idx]

        if idx < len(entries):
            entry = entries[idx]
            handle = _esc(_truncate(entry.get("handle", "player"), 26))
            score = max(0, _safe_int(entry.get("score"), 0))
            combo = max(1, _safe_int(entry.get("maxCombo"), 1))
            is_benchmark = bool(entry.get("isCreatorBenchmark"))

            row_border = AMBER if idx == 0 else BORDER_GRID
            row_fill = "#190b33" if idx == 0 else BG_PANEL
            badge_svg = ""
            if is_benchmark:
                badge_svg = (
                    f'<rect x="372" y="{row_y + 9}" width="154" height="22" rx="5" '
                    f'fill="{BG_CANVAS}" stroke="{MAGENTA}" stroke-width="1.2" />'
                    f'<text x="449" y="{row_y + 24}" text-anchor="middle" fill="{MAGENTA}" '
                    f'font-family="{FONT_MONO}" font-size="10" font-weight="700">CREATOR BENCHMARK</text>'
                )

            rows_svg.append(
                f'<g>'
                f'<rect x="30" y="{row_y}" width="788" height="40" rx="8" fill="{row_fill}" stroke="{row_border}" stroke-width="1.4" />'
                f'<rect x="40" y="{row_y + 8}" width="44" height="24" rx="5" fill="{BG_CANVAS}" stroke="{rank_col}" stroke-width="1.2" />'
                f'<text x="62" y="{row_y + 24}" text-anchor="middle" fill="{rank_col}" font-family="{FONT_MONO}" font-size="12" font-weight="700">{rank_label}</text>'
                f'<text x="98" y="{row_y + 25}" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="14" font-weight="700">@{handle}</text>'
                f"{badge_svg}"
                f'<rect x="542" y="{row_y + 9}" width="92" height="22" rx="5" fill="{BG_CANVAS}" stroke="{CYAN}" stroke-width="1" />'
                f'<text x="588" y="{row_y + 24}" text-anchor="middle" fill="{CYAN}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">x{combo} COMBO</text>'
                f'<text x="800" y="{row_y + 25}" text-anchor="end" fill="{rank_col if idx == 0 else TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="15" font-weight="800">{score:,} PTS</text>'
                f"</g>"
            )
        else:
            rows_svg.append(
                f'<g>'
                f'<rect x="30" y="{row_y}" width="788" height="40" rx="8" fill="{BG_CANVAS}" stroke="{BORDER_GRID}" stroke-width="1.2" stroke-dasharray="6 4" />'
                f'<rect x="40" y="{row_y + 8}" width="44" height="24" rx="5" fill="{BG_PANEL}" stroke="{BORDER_GRID}" stroke-width="1" />'
                f'<text x="62" y="{row_y + 24}" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="12" font-weight="700">{rank_label}</text>'
                f'<text x="98" y="{row_y + 25}" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700">OPEN CHALLENGER SLOT — CLAIM THIS ↗</text>'
                f'<text x="800" y="{row_y + 25}" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="13">--- PTS</text>'
                f"</g>"
            )

    body = f"""  <rect x="2" y="2" width="1196" height="356" rx="16" fill="url(#cabinet-bg)" stroke="{MAGENTA}" stroke-width="2" />

  <!-- Arcade Marquee Header -->
  <rect x="20" y="16" width="1160" height="48" rx="10" fill="{BG_PANEL}" stroke="{BORDER_GRID}" stroke-width="1.4" />
  <circle class="crt-led" cx="42" cy="40" r="5.5" fill="{AMBER}" />
  <text x="58" y="37" fill="{AMBER}" font-family="{FONT_MONO}" font-size="15" font-weight="800" letter-spacing="1.2">COMMIT RUNNER // HALL OF FAME</text>
  <text x="58" y="53" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5">TOP 5 VERIFIED RUNS · PERSONAL BEST PER HANDLE · SYNCED VIA GITHUB ACTIONS</text>

  <text x="1162" y="36" text-anchor="end" fill="{CYAN}" font-family="{FONT_MONO}" font-size="12" font-weight="700">{target_text}</text>
  <text x="1162" y="52" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5">UPDATED: {updated_date}</text>

  <!-- Left: Top-5 Leaderboard Rows -->
  {"".join(rows_svg)}

  <!-- Right: Playable Arcade Console -->
  <rect x="838" y="84" width="334" height="232" rx="12" fill="{BG_PANEL}" stroke="{VIOLET}" stroke-width="1.6" />

  <!-- Mini CRT Game Preview -->
  <rect x="854" y="98" width="302" height="118" rx="8" fill="{BG_CANVAS}" stroke="{CYAN}" stroke-width="1.2" />
  <text x="868" y="118" fill="{CYAN}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">ARCADE CRT // 60FPS CANVAS</text>
  <line x1="862" y1="192" x2="1148" y2="192" stroke="{MAGENTA}" stroke-width="2" />
  <polygon points="1038,192 1048,172 1058,192" fill="{MAGENTA}" />
  <polygon points="1096,154 1104,162 1096,170 1088,162" fill="{GREEN}" stroke="{CYAN}" stroke-width="1" />
  {_pixel_runner_group(918, 160, cls="mini-runner")}
  <text x="868" y="208" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="9.5">DODGE MERGE CONFLICTS · GRAB POWER-UPS</text>

  <!-- Primary Play CTA Button -->
  <g class="play-cta">
    <rect x="854" y="228" width="302" height="46" rx="9" fill="url(#play-btn-grad)" stroke="{TEXT_PRIMARY}" stroke-width="1.2" />
    <text x="1005" y="256" text-anchor="middle" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="13.5" font-weight="800">▶ PLAY NOW // 60FPS ON VERCEL ↗</text>
  </g>

  <text x="1005" y="294" text-anchor="middle" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="10.5">ZERO LOGIN · SPACE / ↑ JUMP · ↓ SLIDE</text>
  <text x="1005" y="308" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10">{safe_host}</text>

  <text x="32" y="340" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5">PLAY IN BROWSER → ENTER @GITHUB HANDLE ON GAME OVER → SCORE SYNCS AUTOMATICALLY TO THIS README</text>
  {_corner_reticles(10, 10, 1180, 340, AMBER, 12)}"""

    return _wrap_svg(
        1200,
        360,
        "Commit Runner Hall of Fame Leaderboard Cabinet",
        css,
        defs,
        body,
    )


def build_footer_pill_svg(kind: str, label: str, sublabel: str, accent: str) -> str:
    """Build a 384x74 Cyber-Arcade footer navigation pill SVG."""
    safe_accent = _safe_hex(accent, CYAN)
    safe_label = _esc(_truncate(label, 28))
    safe_sub = _esc(_truncate(sublabel, 34))

    if kind == "portfolio":
        icon = (
            f'<circle cx="38" cy="37" r="14" fill="{BG_CANVAS}" stroke="{safe_accent}" stroke-width="1.6" />'
            f'<ellipse cx="38" cy="37" rx="6" ry="14" fill="none" stroke="{safe_accent}" stroke-width="1.2" />'
            f'<line x1="24" y1="37" x2="52" y2="37" stroke="{safe_accent}" stroke-width="1.2" />'
        )
    elif kind == "linkedin":
        icon = (
            f'<rect x="24" y="23" width="28" height="28" rx="6" fill="{BG_CANVAS}" stroke="{safe_accent}" stroke-width="1.6" />'
            f'<text x="38" y="42" text-anchor="middle" fill="{safe_accent}" font-family="{FONT_MONO}" font-size="14" font-weight="800">in</text>'
        )
    else:
        icon = (
            f'<rect x="23" y="25" width="30" height="24" rx="4" fill="{BG_CANVAS}" stroke="{safe_accent}" stroke-width="1.6" />'
            f'<polyline points="24,27 38,39 52,27" fill="none" stroke="{safe_accent}" stroke-width="1.6" stroke-linejoin="round" />'
        )

    defs = f"""    <linearGradient id="foot-bg-{_esc(kind)}" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="{BG_SURFACE}" />
      <stop offset="100%" stop-color="{BG_PANEL}" />
    </linearGradient>"""

    css = """    @keyframes footPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .foot-led { animation: footPulse 2.4s ease-in-out infinite; }"""

    body = f"""  <rect x="2" y="2" width="380" height="70" rx="12" fill="url(#foot-bg-{_esc(kind)})" stroke="{BORDER_GRID}" stroke-width="1.8" />
  {icon}
  <text x="68" y="31" fill="{safe_accent}" font-family="{FONT_MONO}" font-size="11" font-weight="700" letter-spacing="1">{safe_label}</text>
  <text x="68" y="51" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700">{safe_sub}</text>
  <circle class="foot-led" cx="358" cy="20" r="3.5" fill="{safe_accent}" />
  {_corner_reticles(8, 8, 368, 58, safe_accent, 8)}"""

    return _wrap_svg(384, 74, f"{label} — {sublabel}", css, defs, body)
