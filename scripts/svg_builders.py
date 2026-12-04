"""Obsidian Telemetry SVG builders (pure Python stdlib, GitHub-safe)."""

from __future__ import annotations

import html
import re
import urllib.parse

BG_CANVAS = "#0a0c0f"
BG_SURFACE = "#111419"
BG_ELEVATED = "#171b22"
BG_WELL = "#07080a"
BORDER_SUBTLE = "#21262d"
BORDER_STRONG = "#30363d"

SIGNAL = "#ff5500"
COMMIT = "#2ea043"
COMMIT_BRIGHT = "#39d353"
COMMIT_DEEP = "#0e4429"
AMBER = "#e5a00d"
ICE = "#58a6ff"
DANGER = "#f85149"

TEXT_PRIMARY = "#f0f3f6"
TEXT_SECONDARY = "#8b949e"
TEXT_MUTED = "#656d76"

FONT_SANS = (
    "'Instrument Sans', 'Bricolage Grotesque', system-ui, -apple-system, "
    "'Segoe UI', Helvetica, Arial, sans-serif"
)
FONT_MONO = (
    "'IBM Plex Mono', ui-monospace, SFMono-Regular, Menlo, Monaco, "
    "Consolas, 'Liberation Mono', monospace"
)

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


def _safe_hex(color: object, fallback: str = SIGNAL) -> str:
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


def _wrap_svg(
    width: int, height: int, title: str, css: str, defs: str, body: str
) -> str:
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


def _commit_matrix_emblem(x: int, y: int) -> str:
    """2x2 hardware emblem matching Commit Runner's UI header."""
    return (
        f'<g transform="translate({x}, {y})">'
        f'<rect x="0" y="0" width="24" height="24" rx="4" fill="{BG_SURFACE}" stroke="{BORDER_STRONG}" stroke-width="1" />'
        f'<rect x="4" y="4" width="7" height="7" rx="1" fill="{COMMIT}" />'
        f'<rect x="13" y="4" width="7" height="7" rx="1" fill="{COMMIT_BRIGHT}" />'
        f'<rect x="4" y="13" width="7" height="7" rx="1" fill="{BORDER_STRONG}" />'
        f'<rect x="13" y="13" width="7" height="7" rx="1" fill="{SIGNAL}" />'
        f"</g>"
    )


def _obsidian_runner_group(x: int, y: int, cls: str = "") -> str:
    """High-contrast white + signal-orange developer courier matching the web canvas."""
    inner_open = f'<g class="{cls}">' if cls else "<g>"
    return (
        f'<g transform="translate({x}, {y})">{inner_open}'
        f'<rect x="-15" y="10" width="11" height="2.5" fill="{SIGNAL}" opacity="0.78" />'
        f'<rect x="-22" y="15" width="14" height="2" fill="{TEXT_PRIMARY}" opacity="0.38" />'
        f'<rect x="3" y="0" width="14" height="11" rx="2.5" fill="{TEXT_PRIMARY}" />'
        f'<rect x="10" y="3" width="7" height="3.5" rx="1" fill="{SIGNAL}" />'
        f'<rect x="1" y="11.5" width="16" height="12.5" rx="2" fill="{TEXT_PRIMARY}" />'
        f'<rect x="4.5" y="14" width="9" height="6" rx="1" fill="{SIGNAL}" />'
        f'<rect x="3" y="24" width="4.5" height="7.5" rx="1" fill="{TEXT_PRIMARY}" />'
        f'<rect x="10.5" y="24" width="4.5" height="7.5" rx="1" fill="{TEXT_SECONDARY}" />'
        f"</g></g>"
    )


def build_hero_banner_svg(
    owner: str,
    project_count: int = 4,
    arcade_url: str = "https://skillnest-arcade.vercel.app",
) -> str:
    """Build the 1200x300 Obsidian Telemetry hero banner SVG."""
    safe_owner = _esc(_truncate(owner, 24))
    safe_arcade_host = _esc(_truncate(_extract_host(arcade_url), 32))
    safe_count = max(0, _safe_int(project_count, 4))

    defs = f"""    <pattern id="hero-dot-grid" width="24" height="24" patternUnits="userSpaceOnUse">
      <circle cx="12" cy="12" r="1" fill="{TEXT_SECONDARY}" fill-opacity="0.14" />
    </pattern>
    <linearGradient id="hero-fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{BG_CANVAS}" stop-opacity="0" />
      <stop offset="100%" stop-color="{BG_CANVAS}" stop-opacity="0.92" />
    </linearGradient>"""

    css = """    @keyframes statusPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    @keyframes telemetryBar {
      0%, 100% { transform: scaleY(0.65); }
      50% { transform: scaleY(1); }
    }
    .status-dot { animation: statusPulse 2.4s ease-in-out infinite; }
    .tbar { transform-box: fill-box; transform-origin: bottom; }
    .tb1 { animation: telemetryBar 1.4s ease-in-out infinite; }
    .tb2 { animation: telemetryBar 1.8s ease-in-out 0.2s infinite; }
    .tb3 { animation: telemetryBar 1.2s ease-in-out 0.4s infinite; }
    .tb4 { animation: telemetryBar 1.6s ease-in-out 0.1s infinite; }"""

    stack_items = ["PYTHON", "TYPESCRIPT", "NEXT.JS", "FASTAPI", "PHP / MYSQL"]
    stack_line = "  ·  ".join(stack_items)

    # Restrained miniature skyline bars inside right telemetry instrument card
    mini_bars = "".join(
        f'<rect class="tbar tb{(idx % 4) + 1}" x="{856 + idx * 24}" y="{218 - h}" '
        f'width="14" height="{h}" rx="1.5" fill="{col}" />'
        for idx, (h, col) in enumerate(
            [
                (18, COMMIT_DEEP),
                (30, COMMIT),
                (22, COMMIT_DEEP),
                (38, COMMIT_BRIGHT),
                (26, COMMIT),
                (44, SIGNAL),
                (32, COMMIT),
                (20, COMMIT_DEEP),
                (34, COMMIT_BRIGHT),
                (24, COMMIT),
                (28, BORDER_STRONG),
            ]
        )
    )

    body = f"""  <rect x="1" y="1" width="1198" height="298" rx="10" fill="{BG_CANVAS}" stroke="{BORDER_SUBTLE}" stroke-width="1.5" />
  <rect x="2" y="2" width="1196" height="296" rx="9" fill="url(#hero-dot-grid)" />
  <rect x="2" y="120" width="1196" height="178" rx="9" fill="url(#hero-fade)" />

  <!-- Top Instrument Header Bar -->
  <line x1="1" y1="54" x2="1199" y2="54" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  {_commit_matrix_emblem(28, 15)}
  <text x="64" y="32" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="13" font-weight="700">@{safe_owner}</text>
  <text x="172" y="32" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="12">JAIPUR, IN · SYSTEMS &amp; AI ENGINEERING</text>

  <rect x="944" y="14" width="228" height="28" rx="5" fill="{BG_SURFACE}" stroke="{BORDER_STRONG}" stroke-width="1" />
  <circle class="status-dot" cx="960" cy="28" r="3.5" fill="{COMMIT_BRIGHT}" />
  <text x="973" y="32" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">OPEN TO COLLAB · EMAIL ↗</text>

  <!-- Left Editorial Identity -->
  <text x="44" y="96" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="12.5" font-weight="600" letter-spacing="1.4">FULL-STACK ENGINEER · AI &amp; SYSTEMS ARCHITECT</text>
  <text x="44" y="156" fill="{TEXT_PRIMARY}" font-family="{FONT_SANS}" font-size="54" font-weight="800" letter-spacing="-0.8">Dheeraj Tolani</text>

  <!-- Crisp minimal precision marker bar -->
  <rect x="44" y="172" width="38" height="3" rx="1" fill="{SIGNAL}" />
  <rect x="88" y="172" width="18" height="3" rx="1" fill="{COMMIT_BRIGHT}" />

  <text x="44" y="210" fill="{TEXT_SECONDARY}" font-family="{FONT_SANS}" font-size="18" font-weight="500">Building real-time data indices, semantic AI evaluators &amp; gov-grade middleware.</text>

  <!-- Subtle Hairline Stack Strip -->
  <rect x="44" y="236" width="590" height="34" rx="5" fill="{BG_SURFACE}" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  <text x="60" y="257" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="12" font-weight="600" letter-spacing="0.8">{stack_line}</text>

  <!-- Right Telemetry Instrument Module -->
  <rect x="832" y="76" width="340" height="196" rx="8" fill="{BG_SURFACE}" stroke="{BORDER_SUBTLE}" stroke-width="1.2" />
  <text x="852" y="100" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="11" font-weight="600" letter-spacing="1">PORTFOLIO TELEMETRY</text>
  <text x="852" y="124" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="17" font-weight="700">{safe_count} PRODUCTION SYSTEMS</text>
  <text x="852" y="143" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11.5">GITHUB · VERCEL · RENDER · RAILWAY</text>
  <line x1="852" y1="156" x2="1152" y2="156" stroke="{BORDER_SUBTLE}" stroke-width="1" />

  {mini_bars}

  <rect x="852" y="228" width="300" height="32" rx="5" fill="{BG_WELL}" stroke="{BORDER_STRONG}" stroke-width="1" />
  <text x="866" y="248" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">BENCHMARK</text>
  <text x="1138" y="248" text-anchor="end" fill="{SIGNAL}" font-family="{FONT_MONO}" font-size="10.5" font-weight="700">{safe_arcade_host} ↓</text>"""

    return _wrap_svg(
        1200,
        300,
        f"Dheeraj Tolani (@{owner}) — Obsidian Telemetry Profile Banner",
        css,
        defs,
        body,
    )


def build_stage_card_svg(project: dict, stats: dict | None, owner: str) -> str:
    """Build a 580x216 Obsidian Telemetry project spec card SVG."""
    accent = _safe_hex(project.get("accent"), SIGNAL)
    stage = _esc(_truncate(project.get("stage", "01"), 6))
    repo = _esc(_truncate(project.get("repo", "repo"), 28))
    title = _esc(_truncate(project.get("title", "Project"), 28))
    subtitle = _esc(_truncate(project.get("subtitle", ""), 46))
    stack_label = _esc(_truncate(project.get("stackLabel", "FULL STACK"), 28))
    safe_owner = _esc(_truncate(owner, 24))

    stage_seed = sum(ord(c) for c in str(project.get("stage", "01"))) % 4
    wave_presets = [
        [(0, 40), (20, 31), (40, 35), (60, 17), (80, 22), (100, 9), (120, 14)],
        [(0, 36), (20, 20), (40, 28), (60, 13), (80, 24), (100, 8), (120, 11)],
        [(0, 42), (20, 33), (40, 18), (60, 22), (80, 11), (100, 17), (120, 8)],
        [(0, 38), (20, 26), (40, 31), (60, 15), (80, 19), (100, 11), (120, 13)],
    ]
    pts = wave_presets[stage_seed]
    polyline_pts = " ".join(f"{424 + px},{86 + py}" for px, py in pts)
    area_pts = f"424,136 {polyline_pts} 544,136"
    end_x = 424 + pts[-1][0]
    end_y = 86 + pts[-1][1]

    if stats is not None:
        stars = max(0, _safe_int(stats.get("stargazers_count"), 0))
        lang_raw = stats.get("language")
        pushed_raw = stats.get("pushed_at")
        lang_part = _esc(_truncate(lang_raw, 12)) if lang_raw else "REPO"
        date_part = _esc(str(pushed_raw)[:10]) if pushed_raw else "SYNCED"
        meta_pill = f"★ {stars}  ·  {lang_part}  ·  {date_part}"
    else:
        meta_pill = "SOURCE  ·  VERIFIED BUILD"

    defs = f"""    <linearGradient id="spark-fill-{stage}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{accent}" stop-opacity="0.28" />
      <stop offset="100%" stop-color="{accent}" stop-opacity="0.02" />
    </linearGradient>"""

    css = """    @keyframes tipPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .tip { animation: tipPulse 2.2s ease-in-out infinite; }"""

    body = f"""  <rect x="1" y="1" width="578" height="214" rx="8" fill="{BG_SURFACE}" stroke="{BORDER_SUBTLE}" stroke-width="1.4" />
  <rect x="1" y="14" width="3" height="188" rx="1.5" fill="{accent}" />

  <!-- Top Index + Telemetry Readout Strip -->
  <text x="24" y="34" fill="{accent}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700">{stage}</text>
  <text x="46" y="34" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="12.5">/  {repo}</text>

  <rect x="312" y="16" width="246" height="24" rx="4" fill="{BG_WELL}" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  <text x="435" y="32" text-anchor="middle" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="11" font-weight="600">{meta_pill}</text>

  <!-- Main Title & Concise Descriptor -->
  <text x="24" y="88" fill="{TEXT_PRIMARY}" font-family="{FONT_SANS}" font-size="32" font-weight="800" letter-spacing="-0.4">{title}</text>
  <text x="24" y="116" fill="{TEXT_SECONDARY}" font-family="{FONT_SANS}" font-size="14.5" font-weight="500">{subtitle}</text>
  <text x="24" y="142" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11.5">github.com/{safe_owner}/{repo}</text>

  <!-- Recessed Sparkline Well -->
  <rect x="412" y="64" width="146" height="82" rx="6" fill="{BG_WELL}" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  <line x1="420" y1="105" x2="550" y2="105" stroke="{BORDER_SUBTLE}" stroke-width="1" stroke-dasharray="3 4" />
  <text x="422" y="79" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="9.5" letter-spacing="0.8">ACTIVITY</text>
  <polygon points="{area_pts}" fill="url(#spark-fill-{stage})" />
  <polyline points="{polyline_pts}" fill="none" stroke="{accent}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" />
  <circle class="tip" cx="{end_x}" cy="{end_y}" r="3.8" fill="{accent}" />

  <!-- Bottom Action Strip -->
  <line x1="22" y1="164" x2="558" y2="164" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  <circle cx="30" cy="189" r="3.5" fill="{accent}" />
  <text x="44" y="193" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="11.5" font-weight="600">{stack_label}</text>

  <text x="556" y="193" text-anchor="end" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="12" font-weight="700">VIEW SOURCE ↗</text>"""

    return _wrap_svg(
        580,
        216,
        f"{project.get('stage', '01')} — {project.get('title', 'Project')}",
        css,
        defs,
        body,
    )


def build_stage_live_svg(project: dict) -> str:
    """Build a 580x50 clean hardware deployment bar SVG."""
    accent = _safe_hex(project.get("accent"), SIGNAL)
    host = _esc(_truncate(_extract_host(project.get("liveUrl", "")), 46))

    defs = ""
    css = """    @keyframes liveDot {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .live-dot { animation: liveDot 2.1s ease-in-out infinite; }"""

    body = f"""  <rect x="1" y="1" width="578" height="48" rx="6" fill="{BG_WELL}" stroke="{BORDER_SUBTLE}" stroke-width="1.2" />
  <circle class="live-dot" cx="22" cy="25" r="4" fill="{COMMIT_BRIGHT}" />
  <text x="35" y="29" fill="{COMMIT_BRIGHT}" font-family="{FONT_MONO}" font-size="11" font-weight="700">LIVE</text>
  <text x="74" y="29" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="12.5">{host}</text>

  <rect x="434" y="9" width="132" height="32" rx="5" fill="{BG_ELEVATED}" stroke="{BORDER_STRONG}" stroke-width="1" />
  <circle cx="450" cy="25" r="3" fill="{accent}" />
  <text x="506" y="29" text-anchor="middle" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="11.5" font-weight="700">LAUNCH ↗</text>"""

    return _wrap_svg(
        580,
        50,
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
    """Build the 1200x220 Commit Horizon contribution skyline SVG matching CommitRunnerCanvas."""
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

    defs = f"""    <linearGradient id="horizon-sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{BG_WELL}" />
      <stop offset="100%" stop-color="#10141c" />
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
    .runner-track { animation: runnerGlide 11s ease-in-out infinite; }
    .cube { animation: cubeBob 2.2s ease-in-out infinite; }"""

    # Contribution monoliths in authentic GitHub Dark + Commit green accents
    pillar_svgs = []
    baseline_y = 176
    max_height = 94
    for idx, val in enumerate(normalized):
        px = 42 + idx * 35
        ratio = val / scale_max
        bar_h = 8 if val == 0 else max(14, int(round(14 + ratio * (max_height - 14))))
        py = baseline_y - bar_h
        if val == 0:
            body_col = "#121720"
            cap_col = "#212834"
        elif peak > 0 and val == peak:
            body_col = "#171d27"
            cap_col = SIGNAL
        elif ratio >= 0.45:
            body_col = "#141d24"
            cap_col = COMMIT_BRIGHT
        else:
            body_col = "#131922"
            cap_col = COMMIT

        tile_dots = ""
        if val > 0 and bar_h >= 24:
            tile_dots = (
                f'<rect x="{px + 6}" y="{py + 10}" width="5" height="5" fill="{COMMIT_DEEP}" />'
                f'<rect x="{px + 13}" y="{py + 18}" width="5" height="5" fill="{COMMIT}" opacity="0.55" />'
            )

        pillar_svgs.append(
            f'<g>'
            f'<rect x="{px}" y="{py}" width="24" height="{bar_h}" rx="2" fill="{body_col}" />'
            f'<rect x="{px}" y="{py}" width="24" height="2.5" fill="{cap_col}" />'
            f"{tile_dots}"
            f"</g>"
        )

    cubes = "".join(
        f'<g transform="translate({cx}, {cy})"><g class="cube">'
        f'<polygon points="0,-8 8,0 0,8 -8,0" fill="{COMMIT}" stroke="{COMMIT_BRIGHT}" stroke-width="1.5" />'
        f'<rect x="-2.5" y="-2.5" width="5" height="5" fill="#d2fedb" />'
        f"</g></g>"
        for cx, cy in ((265, 118), (580, 106), (895, 120))
    )

    # Subtle merge conflict hazard on the baseline
    conflict_x = 468
    conflict_svg = (
        f'<polygon points="{conflict_x},176 {conflict_x + 7},152 {conflict_x + 12},164 '
        f'{conflict_x + 17},146 {conflict_x + 23},164 {conflict_x + 28},154 {conflict_x + 34},176" '
        f'fill="{DANGER}" stroke="#ff7b72" stroke-width="1" />'
    )

    # Vernier ticks under commit rail
    ticks = "".join(
        f'<rect x="{42 + idx * 140}" y="178" width="1.5" height="8" fill="{BORDER_STRONG}" />'
        f'<text x="{50 + idx * 140}" y="187" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="9.5">{h}</text>'
        for idx, h in enumerate(["a4f9c", "3e81d", "7b02f", "c94a1", "5d17e", "f06b8", "91d4b", "2a6c0"])
    )

    body = f"""  <rect x="1" y="1" width="1198" height="218" rx="8" fill="url(#horizon-sky)" stroke="{BORDER_SUBTLE}" stroke-width="1.4" />

  <!-- Top Telemetry Header -->
  <text x="36" y="34" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700" letter-spacing="0.8">COMMIT HORIZON · CONTRIBUTION SKYLINE</text>
  <text x="36" y="54" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="12">@{safe_owner} · WINDOW TOTAL: {total:,} CONTRIBUTIONS · PEAK BAR: {peak}</text>

  <!-- Primary Signal-Orange CTA Button -->
  <rect x="938" y="18" width="226" height="34" rx="5" fill="{SIGNAL}" />
  <text x="1051" y="39" text-anchor="middle" fill="{BG_CANVAS}" font-family="{FONT_MONO}" font-size="12" font-weight="700">▶ PLAY BENCHMARK ↗</text>

  <!-- Hairline Sky Grid -->
  <line x1="36" y1="98" x2="1164" y2="98" stroke="{BORDER_SUBTLE}" stroke-width="1" stroke-dasharray="4 6" />
  <line x1="36" y1="138" x2="1164" y2="138" stroke="{BORDER_SUBTLE}" stroke-width="1" stroke-dasharray="4 6" />

  <!-- 32 GitHub Contribution Monoliths -->
  {"".join(pillar_svgs)}

  <!-- Commit Timeline Ruler Rail -->
  <rect x="34" y="176" width="1132" height="2" fill="#d0d7de" />
  {ticks}

  <!-- Conflict + Commits + Courier Runner -->
  {conflict_svg}
  {cubes}
  {_obsidian_runner_group(100, 144, cls="runner-track")}

  <text x="36" y="205" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5">60FPS CANVAS BENCHMARK · JUMP CONFLICTS · SLIDE FIREWALLS · {safe_host}</text>"""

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
    """Build the 1200x360 Obsidian Telemetry Verified Standings & Runner Preview SVG."""
    entries = list((leaderboard or {}).get("entries", []))[:5]
    updated_raw = str((leaderboard or {}).get("updatedAt", "")).strip()
    updated_date = _esc(updated_raw[:10]) if updated_raw else "LIVE"
    safe_host = _esc(_truncate(_extract_host(arcade_url), 34))

    if entries:
        top_handle = _esc(_truncate(entries[0].get("handle", "skillnest05"), 22))
        top_score = max(0, _safe_int(entries[0].get("score"), 0))
        target_text = f"#1 TARGET: @{top_handle} ({top_score:,} PTS)"
    else:
        target_text = "OPEN STANDINGS — CLAIM #01"

    defs = ""

    css = """    @keyframes ctaPulse {
      0%, 100% { opacity: 0.94; }
      50% { opacity: 1; }
    }
    @keyframes miniHop {
      0%, 100% { transform: translate(0px, 0px); }
      50% { transform: translate(26px, -16px); }
    }
    .play-cta { animation: ctaPulse 2.4s ease-in-out infinite; }
    .mini-runner { animation: miniHop 2.8s ease-in-out infinite; }"""

    rows_svg = []
    for idx in range(5):
        row_y = 104 + idx * 44
        rank_label = f"{idx + 1:02d}"
        is_leader = idx == 0

        if idx < len(entries):
            entry = entries[idx]
            handle = _esc(_truncate(entry.get("handle", "player"), 26))
            score = max(0, _safe_int(entry.get("score"), 0))
            combo = max(1, _safe_int(entry.get("maxCombo"), 1))
            is_benchmark = bool(entry.get("isCreatorBenchmark"))

            row_bg = "#16110d" if is_leader else BG_WELL
            row_stroke = SIGNAL if is_leader else BORDER_SUBTLE
            rank_col = SIGNAL if is_leader else (TEXT_PRIMARY if idx < 3 else TEXT_MUTED)
            score_col = SIGNAL if is_leader else TEXT_PRIMARY

            badge_svg = ""
            if is_benchmark:
                badge_svg = (
                    f'<rect x="380" y="{row_y + 8}" width="146" height="20" rx="3" '
                    f'fill="{BG_ELEVATED}" stroke="{BORDER_STRONG}" stroke-width="1" />'
                    f'<text x="453" y="{row_y + 22}" text-anchor="middle" fill="{TEXT_SECONDARY}" '
                    f'font-family="{FONT_MONO}" font-size="9.5" font-weight="600">CREATOR BENCHMARK</text>'
                )

            rows_svg.append(
                f'<g>'
                f'<rect x="28" y="{row_y}" width="784" height="36" rx="5" fill="{row_bg}" stroke="{row_stroke}" stroke-width="1" />'
                f'<text x="48" y="{row_y + 23}" fill="{rank_col}" font-family="{FONT_MONO}" font-size="13" font-weight="700">{rank_label}</text>'
                f'<text x="92" y="{row_y + 23}" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="14" font-weight="600">@{handle}</text>'
                f"{badge_svg}"
                f'<text x="618" y="{row_y + 23}" text-anchor="end" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="12" font-weight="600">×{combo}</text>'
                f'<text x="794" y="{row_y + 23}" text-anchor="end" fill="{score_col}" font-family="{FONT_MONO}" font-size="14.5" font-weight="700">{score:,}</text>'
                f"</g>"
            )
        else:
            rows_svg.append(
                f'<g>'
                f'<rect x="28" y="{row_y}" width="784" height="36" rx="5" fill="{BG_CANVAS}" stroke="{BORDER_SUBTLE}" stroke-width="1" stroke-dasharray="5 4" />'
                f'<text x="48" y="{row_y + 23}" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="13" font-weight="600">{rank_label}</text>'
                f'<text x="92" y="{row_y + 23}" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="12.5">OPEN CHALLENGER SLOT — CLAIM THIS ↗</text>'
                f'<text x="794" y="{row_y + 23}" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="13">---</text>'
                f"</g>"
            )

    body = f"""  <rect x="1" y="1" width="1198" height="358" rx="8" fill="{BG_SURFACE}" stroke="{BORDER_SUBTLE}" stroke-width="1.4" />

  <!-- Top Telemetry Header -->
  <line x1="1" y1="64" x2="1199" y2="64" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  {_commit_matrix_emblem(28, 20)}
  <text x="64" y="33" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="14" font-weight="700" letter-spacing="0.8">COMMIT RUNNER · VERIFIED STANDINGS</text>
  <text x="64" y="51" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11">TOP 5 PERSONAL BESTS · SYNCED AUTOMATICALLY VIA GITHUB ACTIONS</text>

  <text x="1168" y="33" text-anchor="end" fill="{SIGNAL}" font-family="{FONT_MONO}" font-size="12.5" font-weight="700">{target_text}</text>
  <text x="1168" y="51" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="11">UPDATED {updated_date}</text>

  <!-- Table Column Headings -->
  <text x="48" y="90" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">RANK</text>
  <text x="92" y="90" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">HANDLE</text>
  <text x="618" y="90" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">COMBO</text>
  <text x="794" y="90" text-anchor="end" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">SCORE</text>

  <!-- Left Standings Rows -->
  {"".join(rows_svg)}

  <!-- Right Playfield Stage Preview Card -->
  <rect x="836" y="80" width="336" height="244" rx="6" fill="{BG_WELL}" stroke="{BORDER_SUBTLE}" stroke-width="1.2" />

  <!-- Preview Viewport -->
  <rect x="852" y="94" width="304" height="122" rx="4" fill="{BG_CANVAS}" stroke="{BORDER_SUBTLE}" stroke-width="1" />
  <text x="866" y="114" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600">60FPS RUNNER · MOBILE &amp; DESKTOP</text>

  <!-- Overhead Firewall Shutter Mini Cue -->
  <rect x="1084" y="118" width="44" height="32" rx="3" fill="{BG_SURFACE}" stroke="{AMBER}" stroke-width="1.2" />
  <rect x="1085" y="119" width="42" height="9" fill="{AMBER}" />
  <line x1="1090" y1="136" x2="1122" y2="136" stroke="{DANGER}" stroke-width="2" />
  <text x="1106" y="147" text-anchor="middle" fill="{ICE}" font-family="{FONT_MONO}" font-size="7.5" font-weight="700">▼ SLIDE</text>

  <!-- Floor Rail, Merge Conflict Spike & Commit Node -->
  <line x1="862" y1="190" x2="1146" y2="190" stroke="#d0d7de" stroke-width="2" />
  <polygon points="1014,190 1024,168 1034,190" fill="{DANGER}" stroke="#ff7b72" stroke-width="1" />
  <polygon points="1058,154 1065,161 1058,168 1051,161" fill="{COMMIT}" stroke="{COMMIT_BRIGHT}" stroke-width="1.2" />
  {_obsidian_runner_group(904, 158, cls="mini-runner")}
  <text x="866" y="207" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="9.5">JUMP CONFLICTS · SLIDE UNDER FIREWALLS</text>

  <!-- Primary Play CTA -->
  <g class="play-cta">
    <rect x="852" y="228" width="304" height="44" rx="5" fill="{SIGNAL}" />
    <text x="1004" y="255" text-anchor="middle" fill="{BG_CANVAS}" font-family="{FONT_MONO}" font-size="13.5" font-weight="800">▶ PLAY NOW · 60FPS ON VERCEL ↗</text>
  </g>

  <text x="1004" y="292" text-anchor="middle" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="10.5">DESKTOP: SPACE / ↓ · MOBILE: SPLIT THUMB PADS</text>
  <text x="1004" y="309" text-anchor="middle" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10">{safe_host}</text>

  <text x="28" y="342" fill="{TEXT_MUTED}" font-family="{FONT_MONO}" font-size="10.5">RUN IN BROWSER → ENTER @GITHUB HANDLE ON GAME OVER → SCORE SYNCS TO README</text>"""

    return _wrap_svg(
        1200,
        360,
        "Commit Runner Verified Standings & Play Cabinet",
        css,
        defs,
        body,
    )


def build_footer_pill_svg(
    kind: str, label: str, sublabel: str, accent: str
) -> str:
    """Build a 384x68 Obsidian Telemetry footer link module SVG."""
    safe_accent = _safe_hex(accent, COMMIT_BRIGHT)
    safe_label = _esc(_truncate(label, 28))
    safe_sub = _esc(_truncate(sublabel, 34))

    if kind == "portfolio":
        icon = (
            f'<circle cx="36" cy="34" r="13" fill="{BG_WELL}" stroke="{safe_accent}" stroke-width="1.5" />'
            f'<ellipse cx="36" cy="34" rx="5.5" ry="13" fill="none" stroke="{safe_accent}" stroke-width="1.1" />'
            f'<line x1="23" y1="34" x2="49" y2="34" stroke="{safe_accent}" stroke-width="1.1" />'
        )
    elif kind == "linkedin":
        icon = (
            f'<rect x="23" y="21" width="26" height="26" rx="5" fill="{BG_WELL}" stroke="{safe_accent}" stroke-width="1.5" />'
            f'<text x="36" y="39" text-anchor="middle" fill="{safe_accent}" font-family="{FONT_MONO}" font-size="13" font-weight="700">in</text>'
        )
    else:
        icon = (
            f'<rect x="22" y="23" width="28" height="22" rx="4" fill="{BG_WELL}" stroke="{safe_accent}" stroke-width="1.5" />'
            f'<polyline points="23,25 36,36 49,25" fill="none" stroke="{safe_accent}" stroke-width="1.5" stroke-linejoin="round" />'
        )

    defs = ""
    css = """    @keyframes footPulse {
      0%, 100% { opacity: 1; }
      50% { opacity: 0.45; }
    }
    .foot-led { animation: footPulse 2.4s ease-in-out infinite; }"""

    body = f"""  <rect x="1" y="1" width="382" height="66" rx="7" fill="{BG_SURFACE}" stroke="{BORDER_SUBTLE}" stroke-width="1.4" />
  {icon}
  <text x="64" y="29" fill="{TEXT_SECONDARY}" font-family="{FONT_MONO}" font-size="10.5" font-weight="600" letter-spacing="1">{safe_label}</text>
  <text x="64" y="48" fill="{TEXT_PRIMARY}" font-family="{FONT_MONO}" font-size="13.5" font-weight="700">{safe_sub}</text>
  <circle class="foot-led" cx="360" cy="20" r="3" fill="{safe_accent}" />"""

    return _wrap_svg(384, 68, f"{label} — {sublabel}", css, defs, body)
