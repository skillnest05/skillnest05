"""Stdlib-only GitHub REST and GraphQL client with clean offline fallback."""

from __future__ import annotations

import http.client
import json
import urllib.error
import urllib.parse
import urllib.request

DEFAULT_TIMEOUT_SECONDS = 8.0
GITHUB_API_BASE = "https://api.github.com"
USER_AGENT = "skillnest05-svg-generator"

_CONTRIBUTION_QUERY = """
query($login: String!) {
  user(login: $login) {
    contributionsCollection {
      contributionCalendar {
        weeks {
          contributionDays {
            contributionCount
          }
        }
      }
    }
  }
}
""".strip()


def _safe_nonneg_int(value: object, default: int = 0) -> int:
    if isinstance(value, bool):
        return default
    try:
        parsed = int(value)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return default
    return max(0, parsed)


def _request_json(
    url: str,
    headers: dict[str, str],
    body: bytes | None = None,
    timeout: float = DEFAULT_TIMEOUT_SECONDS,
) -> dict | None:
    req = urllib.request.Request(
        url,
        data=body,
        headers=headers,
        method="POST" if body is not None else "GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8")
        payload = json.loads(raw)
    except (
        urllib.error.URLError,
        http.client.HTTPException,
        TimeoutError,
        OSError,
        ValueError,
        TypeError,
        UnicodeDecodeError,
    ):
        return None
    return payload if isinstance(payload, dict) else None


def _base_headers(token: str | None) -> dict[str, str]:
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": USER_AGENT,
        "X-GitHub-Api-Version": "2022-11-28",
    }
    if token and token.strip():
        headers["Authorization"] = f"Bearer {token.strip()}"
    return headers


def fetch_project_stats(owner: str, repo: str, token: str | None) -> dict | None:
    """Fetch public repository metadata via GitHub REST API, returning None on error."""
    if not owner or not repo:
        return None
    safe_owner = urllib.parse.quote(owner.strip(), safe="")
    safe_repo = urllib.parse.quote(repo.strip(), safe="")
    url = f"{GITHUB_API_BASE}/repos/{safe_owner}/{safe_repo}"
    payload = _request_json(url, _base_headers(token))
    if not payload:
        return None
    if "message" in payload and "stargazers_count" not in payload:
        return None
    return {
        "stargazers_count": _safe_nonneg_int(payload.get("stargazers_count"), 0),
        "forks_count": _safe_nonneg_int(payload.get("forks_count"), 0),
        "language": str(payload["language"]).strip() if payload.get("language") else None,
        "pushed_at": str(payload["pushed_at"]).strip() if payload.get("pushed_at") else None,
    }


def fetch_contribution_bars(
    owner: str,
    token: str | None,
    count: int = 32,
) -> list[int] | None:
    """Fetch recent contribution bar counts via GitHub GraphQL API, returning None on error."""
    if not owner or count <= 0 or not token or not token.strip():
        return None
    headers = _base_headers(token)
    headers["Content-Type"] = "application/json"
    body = json.dumps(
        {
            "query": _CONTRIBUTION_QUERY,
            "variables": {"login": owner.strip()},
        }
    ).encode("utf-8")
    payload = _request_json(f"{GITHUB_API_BASE}/graphql", headers, body=body)
    if not payload or payload.get("errors"):
        return None

    data = payload.get("data")
    if not isinstance(data, dict):
        return None
    user = data.get("user")
    if not isinstance(user, dict):
        return None
    collection = user.get("contributionsCollection")
    if not isinstance(collection, dict):
        return None
    calendar = collection.get("contributionCalendar")
    if not isinstance(calendar, dict):
        return None
    weeks = calendar.get("weeks")
    if not isinstance(weeks, list) or not weeks:
        return None

    weekly_totals: list[int] = []
    daily_counts: list[int] = []
    for week in weeks:
        if not isinstance(week, dict):
            continue
        days = week.get("contributionDays")
        if not isinstance(days, list):
            continue
        week_sum = 0
        for day in days:
            if not isinstance(day, dict):
                continue
            day_count = _safe_nonneg_int(day.get("contributionCount"), 0)
            daily_counts.append(day_count)
            week_sum += day_count
        if days:
            weekly_totals.append(week_sum)

    if len(weekly_totals) >= count:
        return weekly_totals[-count:]
    if len(daily_counts) >= count:
        return daily_counts[-count:]
    if daily_counts:
        return [0] * (count - len(daily_counts)) + daily_counts
    return None
